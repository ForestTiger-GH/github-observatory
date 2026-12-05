"""Acquire and measure ephemeral pinned objects under a bounded Git transport."""
from __future__ import annotations

import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager

MIB = 1024 * 1024
GIB = 1024 * MIB
NATIVE_DISK_BYTES = 4 * GIB
DISK_RESERVE_BYTES = 2 * GIB
FETCH_SECONDS = 600
OID = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})\Z")


def isolated_env(source: dict | None = None) -> dict:
    env = {key: value for key, value in (os.environ if source is None else source).items()
           if not key.startswith("GIT_") and key not in {"GH_TOKEN", "GITHUB_TOKEN"}}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ATTR_NOSYSTEM="1",
               GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0",
               GIT_LFS_SKIP_SMUDGE="1", LC_ALL="C")
    return env


def check_disk(directory: pathlib.Path, *, incoming: int = 0) -> None:
    ancestor = directory
    while not ancestor.exists():
        ancestor = ancestor.parent
    if shutil.disk_usage(ancestor).free < DISK_RESERVE_BYTES + incoming:
        raise RuntimeError("disk_budget")
    if directory.exists():
        used, linked = 0, set()
        for root, _, files in os.walk(directory, followlinks=False):
            for name in files:
                try:
                    info = pathlib.Path(root, name).stat(follow_symlinks=False)
                except FileNotFoundError:
                    continue
                if info.st_nlink > 1:
                    identity = (info.st_dev, info.st_ino)
                    if identity in linked:
                        continue
                    linked.add(identity)
                used += info.st_size
                if used + incoming > NATIVE_DISK_BYTES:
                    raise RuntimeError("disk_budget")


def _stop(process: subprocess.Popen) -> None:
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        elif process.poll() is None:
            process.kill()
    except ProcessLookupError:
        pass


@contextmanager
def git_process(command: list[str], *, env: dict, deadline: float, cwd: pathlib.Path | None = None,
                input_data: bytes | None = None, disk: pathlib.Path | None = None,
                timeout_code: str = "run_budget", memory: int | None = None):
    """Provide bounded stdout streaming and kill the entire subprocess group on limits."""
    if deadline <= time.monotonic():
        raise RuntimeError(timeout_code)
    if disk is not None:
        check_disk(disk)
    if memory is not None and os.name == "posix":
        limit = (
            "import os,resource,sys; limit=int(sys.argv[1]); "
            "hard=resource.getrlimit(resource.RLIMIT_AS)[1]; "
            "limit=min(limit,hard) if hard != resource.RLIM_INFINITY else limit; "
            "resource.setrlimit(resource.RLIMIT_AS,(limit,limit)); os.execvp(sys.argv[2],sys.argv[2:])"
        )
        command = [sys.executable, "-c", limit, str(memory), *command]
    with tempfile.TemporaryFile(dir=disk) as source, tempfile.TemporaryFile(dir=disk) as errors:
        if input_data is not None:
            source.write(input_data)
            source.seek(0)
        try:
            process = subprocess.Popen(command, cwd=cwd, env=env, stdin=source, stdout=subprocess.PIPE,
                                       stderr=errors, start_new_session=os.name == "posix")
        except OSError:
            raise RuntimeError("native_unavailable") from None
        stopped = threading.Event()
        cause = []

        def watch() -> None:
            while not stopped.wait(max(0, min(deadline - time.monotonic(), 0.5))):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    cause.append(timeout_code)
                    _stop(process)
                    break
                if disk is not None:
                    try:
                        check_disk(disk)
                    except (OSError, RuntimeError):
                        cause.append("disk_budget")
                        _stop(process)
                        break

        watchdog = threading.Thread(target=watch, daemon=True)
        watchdog.start()
        try:
            yield process, errors
            process.wait()
        finally:
            if process.poll() is None:
                _stop(process)
            process.wait()
            process.stdout.close()
            stopped.set()
            watchdog.join()
            if cause:
                raise RuntimeError(cause[0])


class NativeWork:
    """Isolate temporary pinned objects and transport credentials."""

    def __init__(self, token: str, deadline: float):
        self.deadline = deadline
        self.temp = tempfile.TemporaryDirectory(prefix="observatory-git-")
        self.root = pathlib.Path(self.temp.name)
        self.paths: dict[tuple[str, str], pathlib.Path] = {}
        self.extra_pins: set[tuple[str, str, str]] = set()
        self.env = isolated_env()
        helper = self.root / "askpass.py"
        helper.write_text(
            "#!/usr/bin/env python3\nimport os,sys\n"
            "print('x-access-token' if 'username' in sys.argv[1].lower() else "
            "os.environ.get('OBSERVATORY_NATIVE_TOKEN',''))\n", encoding="utf-8",
        )
        helper.chmod(0o700)
        self.env.update(GIT_ASKPASS=str(helper), OBSERVATORY_NATIVE_TOKEN=token)

    def __call__(self, repo: dict, head_oid: str | None) -> pathlib.Path:
        full_name = repo["full_name"]
        repoid = str(repo["id"])
        if not head_oid or not OID.fullmatch(head_oid) or not re.fullmatch(r"[1-9][0-9]*", repoid):
            raise RuntimeError("native_input_unavailable")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", full_name):
            raise RuntimeError("native_input_unavailable")
        key = repoid, head_oid
        if key in self.paths:
            return self.paths[key]
        target = self.root / ("r" + repoid + "-" + head_oid[:12])
        self.release(repo)
        try:
            target.mkdir()
            self._run(["init", "--bare", "--template=", str(target)], target)
            for name, value in (
                ("remote.origin.url", "https://github.com/" + full_name + ".git"),
                ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"),
                ("credential.helper", ""), ("core.hooksPath", os.devnull), ("http.followRedirects", "false"),
                ("protocol.allow", "never"), ("protocol.https.allow", "always"), ("fetch.recurseSubmodules", "false"),
            ):
                self._run(["-C", str(target), "config", name, value], target)
            self._fetch(target, head_oid)
        except (RuntimeError, OSError) as exc:
            shutil.rmtree(target, ignore_errors=True)
            if isinstance(exc, OSError):
                raise RuntimeError("disk_budget") from None
            raise
        self.paths[key] = target
        return target

    def acquire_pair(self, repo: dict, head_oid: str, previous_oid: str) -> pathlib.Path:
        """Make two source pins available to the same temporary Git graph."""
        target = self(repo, head_oid)
        if previous_oid == head_oid:
            return target
        if not OID.fullmatch(previous_oid):
            raise RuntimeError("native_input_unavailable")
        key = str(repo["id"]), head_oid, previous_oid
        if key not in self.extra_pins:
            try:
                self._run(["-C", str(target), "cat-file", "-e", previous_oid + "^{commit}"], target)
            except RuntimeError as error:
                if str(error) != "native_acquisition_failed":
                    raise
                self._fetch(target, previous_oid)
            self.extra_pins.add(key)
        return target

    def _fetch(self, target: pathlib.Path, oid: str) -> None:
        self._run(["-C", str(target), "fetch", "--no-tags", "--no-write-fetch-head",
                   "--filter=blob:none", "origin", oid], target, seconds=FETCH_SECONDS)

    def _run(self, command: list[str], target: pathlib.Path, *, seconds: int = 60) -> None:
        deadline = min(self.deadline, time.monotonic() + seconds)
        with git_process(["git", *command], env=self.env, deadline=deadline, disk=target) as (process, _):
            process.stdout.read(MIB)
            if process.wait():
                raise RuntimeError("native_acquisition_failed")

    def release(self, repo: dict) -> None:
        repoid = str(repo["id"])
        for key in tuple(self.paths):
            if key[0] == repoid:
                shutil.rmtree(self.paths.pop(key), ignore_errors=True)
        self.extra_pins = {key for key in self.extra_pins if key[0] != repoid}

    def close(self) -> None:
        self.temp.cleanup()
