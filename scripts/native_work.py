"""Acquire pinned objects under a bounded Git transport."""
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
           if not key.startswith("GIT_") and key not in {
               "GH_TOKEN", "GITHUB_TOKEN", "OBSERVATORY_TOKEN", "OBSERVATORY_MEMBERSHIP_KEY",
               "OBSERVATORY_PUBLISH_TOKEN",
           }}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ATTR_NOSYSTEM="1",
               GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0",
               GIT_LFS_SKIP_SMUDGE="1", LC_ALL="C")
    return env


def check_disk(directory: pathlib.Path, *, incoming: int = 0,
               limits: tuple[pathlib.Path, int, int] | None = None) -> None:
    directory, maximum, reserve = limits or (directory, NATIVE_DISK_BYTES, DISK_RESERVE_BYTES)
    ancestor = directory
    while not ancestor.exists():
        ancestor = ancestor.parent
    if shutil.disk_usage(ancestor).free < reserve + incoming:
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
                if used + incoming > maximum:
                    raise RuntimeError("disk_budget")


def _stop(process: subprocess.Popen) -> None:
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        elif process.poll() is None:
            root = os.environ.get("SystemRoot")
            if root:
                try:
                    subprocess.run(
                        [str(pathlib.Path(root) / "System32" / "taskkill.exe"),
                         "/PID", str(process.pid), "/T", "/F"],
                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        check=False, timeout=5,
                    )
                except (OSError, subprocess.TimeoutExpired):
                    pass
            if process.poll() is None:
                process.kill()
    except ProcessLookupError:
        pass


@contextmanager
def git_process(command: list[str], *, env: dict, deadline: float, cwd: pathlib.Path | None = None,
                input_data: bytes | None = None, disk: pathlib.Path | None = None,
                timeout_code: str = "run_budget", memory: int | None = None,
                disk_limits: tuple[pathlib.Path, int, int] | None = None,
                stop: threading.Event | None = None):
    """Provide bounded stdout streaming and kill the entire subprocess group on limits."""
    if deadline <= time.monotonic() or stop is not None and stop.is_set():
        raise RuntimeError(timeout_code)
    if disk is not None:
        check_disk(disk, limits=disk_limits)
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
                if remaining <= 0 or stop is not None and stop.is_set():
                    cause.append(timeout_code)
                    _stop(process)
                    break
                if disk is not None:
                    try:
                        check_disk(disk, limits=disk_limits)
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
    """Keep transport credentials ephemeral and optionally retain Git objects locally."""

    def __init__(self, token: str, deadline: float, *, workspace: pathlib.Path | None = None,
                 max_disk_bytes: int = 50 * GIB, reserve_bytes: int = 10 * GIB):
        self.deadline = deadline
        self.stop = threading.Event()
        self.temp = tempfile.TemporaryDirectory(prefix="observatory-git-")
        temporary = pathlib.Path(self.temp.name)
        self.root = temporary if workspace is None else workspace / "git"
        self.persistent = workspace is not None
        self.disk_limits = None if workspace is None else (workspace, max_disk_bytes, reserve_bytes)
        if self.root.is_symlink():
            raise ValueError("Git object storage must not be a symbolic link")
        self.root.mkdir(mode=0o700, exist_ok=True)
        self.paths: dict[tuple[str, str], pathlib.Path] = {}
        self.extra_pins: set[tuple[str, str, str]] = set()
        self.env = isolated_env()
        helper = temporary / "askpass"
        helper.write_bytes(
            b"#!/bin/sh\ncase \"$1\" in\n"
            b"  *Username*) printf '%s\\n' x-access-token ;;" b"\n"
            b"  *) printf '%s\\n' \"$OBSERVATORY_NATIVE_TOKEN\" ;;" b"\n"
            b"esac\n"
        )
        helper.chmod(0o700)
        self.env.update(GIT_ASKPASS=str(helper), OBSERVATORY_NATIVE_TOKEN=token)

    def _identity(self, repo: dict) -> tuple[str, str]:
        full_name = repo["full_name"]
        repoid = str(repo["id"])
        if not re.fullmatch(r"[1-9][0-9]*", repoid):
            raise RuntimeError("native_input_unavailable")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", full_name):
            raise RuntimeError("native_input_unavailable")
        return repoid, "https://github.com/" + full_name + ".git"

    def remote_head(self, repo: dict) -> str | None:
        """Resolve public HEAD over HTTPS and distinguish an empty ref advertisement."""
        _, url = self._identity(repo)
        command = ["-c", "protocol.allow=never", "-c", "protocol.https.allow=always",
                   "-c", "http.followRedirects=false", "ls-remote", url]
        result = self._run([*command, "HEAD"], self.root, seconds=FETCH_SECONDS)
        for line in result.splitlines():
            oid, _, ref = line.partition(b"\t")
            if ref == b"HEAD":
                head = oid.decode("ascii")
                if not OID.fullmatch(head):
                    raise RuntimeError("native_acquisition_failed")
                return head
        if result.strip() or self._run(command, self.root, seconds=FETCH_SECONDS).strip():
            raise RuntimeError("native_acquisition_failed")
        return None

    def __call__(self, repo: dict, head_oid: str | None) -> pathlib.Path:
        repoid, url = self._identity(repo)
        if not head_oid or not OID.fullmatch(head_oid):
            raise RuntimeError("native_input_unavailable")
        key = repoid, head_oid
        if key in self.paths:
            return self.paths[key]
        target = self.root / (repoid if self.persistent else "r" + repoid + "-" + head_oid[:12])
        self.release(repo)
        if target.is_symlink():
            raise ValueError("Git object storage must not be a symbolic link")
        initialized = target.is_dir()
        try:
            if not initialized:
                target.mkdir(mode=0o700)
                object_format = "sha256" if len(head_oid) == 64 else "sha1"
                self._run(["init", "--bare", "--template=", f"--object-format={object_format}", str(target)], target)
            for name, value in (
                ("remote.origin.url", url),
                ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"),
                ("credential.helper", ""), ("core.hooksPath", os.devnull), ("http.followRedirects", "false"),
                ("protocol.allow", "never"), ("protocol.https.allow", "always"), ("fetch.recurseSubmodules", "false"),
            ):
                self._run(["-C", str(target), "config", name, value], target)
            if self.persistent:
                self._pin(target, head_oid)
            else:
                self._fetch(target, head_oid)
        except (RuntimeError, OSError) as exc:
            if not initialized and not (target / "config").exists():
                shutil.rmtree(target, ignore_errors=True)
            elif not self.persistent:
                shutil.rmtree(target, ignore_errors=True)
            if isinstance(exc, OSError):
                raise RuntimeError("disk_budget") from None
            raise
        self.paths[key] = target
        return target

    def _pin(self, target: pathlib.Path, oid: str) -> None:
        try:
            self._run(["-C", str(target), "cat-file", "-e", oid + "^{commit}"], target)
        except RuntimeError as error:
            if str(error) != "native_acquisition_failed":
                raise
            self._fetch(target, oid)
        self._run(["-C", str(target), "update-ref", "refs/observatory/pins/" + oid, oid], target)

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

    def _run(self, command: list[str], target: pathlib.Path, *, seconds: int = 60) -> bytes:
        deadline = min(self.deadline, time.monotonic() + seconds)
        with git_process(["git", *command], env=self.env, deadline=deadline, disk=target,
                         disk_limits=self.disk_limits, stop=self.stop) as (process, _):
            result = process.stdout.read(MIB + 1)
            if len(result) > MIB:
                raise RuntimeError("native_acquisition_failed")
            if process.wait():
                raise RuntimeError("native_acquisition_failed")
            return result

    def release(self, repo: dict) -> None:
        repoid = str(repo["id"])
        for key in tuple(self.paths):
            if key[0] == repoid:
                target = self.paths.pop(key)
                if not self.persistent:
                    shutil.rmtree(target, ignore_errors=True)
        self.extra_pins = {key for key in self.extra_pins if key[0] != repoid}

    def close(self) -> None:
        self.temp.cleanup()
