"""Acquire ephemeral pinned Git objects over a restricted GitHub transport."""
from __future__ import annotations

import os
import pathlib
import re
import subprocess
import tempfile
import time

class NativeWork:
    """Isolate temporary pinned objects and transport credentials."""

    def __init__(self, token: str, deadline: float):
        self.deadline = deadline
        self.temp = tempfile.TemporaryDirectory(prefix="observatory-git-")
        self.root = pathlib.Path(self.temp.name)
        self.paths: dict[tuple[str, str], pathlib.Path] = {}
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ATTR_NOSYSTEM="1",
                        GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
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
        if not head_oid or not re.fullmatch(r"(?:[a-fA-F0-9]{40}|[a-fA-F0-9]{64})", head_oid):
            raise RuntimeError("native_input_unavailable")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", full_name):
            raise RuntimeError("native_input_unavailable")
        key = repo["id"], head_oid
        if key in self.paths:
            return self.paths[key]
        target = self.root / ("r" + repo["id"] + "-" + head_oid[:12])
        self._run(["init", "--bare", "--template=", str(target)])
        for name, value in (
            ("remote.origin.url", "https://github.com/" + full_name + ".git"),
            ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"),
            ("credential.helper", ""), ("core.hooksPath", os.devnull), ("http.followRedirects", "false"),
            ("protocol.allow", "never"), ("protocol.https.allow", "always"), ("fetch.recurseSubmodules", "false"),
        ):
            self._run(["-C", str(target), "config", name, value])
        self._run(["-C", str(target), "fetch", "--no-tags", "--filter=blob:none", "origin", head_oid])
        self.paths[key] = target
        return target

    def _run(self, command: list[str]) -> None:
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise RuntimeError("native_deadline_exhausted")
        result = subprocess.run(["git", *command], env=self.env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=min(remaining, 120), check=False)
        if result.returncode:
            raise RuntimeError("native_acquisition_failed")

    def close(self) -> None:
        self.temp.cleanup()
