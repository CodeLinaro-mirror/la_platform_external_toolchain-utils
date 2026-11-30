# Copyright 2024 The ChromiumOS Authors
# Use of this source code is governed by a BSD-style license that can be
# found in the LICENSE file.

"""Attributes/utilities for the LLVM repo that's bundled with ChromeOS."""

import dataclasses
import logging
from pathlib import Path
import re
from typing import Self

from cros_utils import git_utils


# Git remote to query/fetch for upstream.
UPSTREAM_REMOTE = "cros"
# Git branch that contains upstream commits.
UPSTREAM_MAIN = "upstream/main"

# Naming prefix for ChromeOS LLVM branches (without remote or `refs/` prefix).
_LLVM_BRANCH_PREFIX = "chromeos/llvm-r"
_LLVM_BRANCH_NAME_RE = re.compile(
    rf"^{re.escape(_LLVM_BRANCH_PREFIX)}(\d+)-(\d+)$"
)


@dataclasses.dataclass(frozen=True, order=True)
class LLVMBranch:
    """Represents a ChromeOS LLVM branch (`chromeos/llvm-r<rev>-<num>`)."""

    rev: int
    branch_number: int

    @property
    def name(self) -> str:
        """Returns the branch name without remote (`chromeos/llvm-r<N>-<M>`)."""
        return f"{_LLVM_BRANCH_PREFIX}{self.rev}-{self.branch_number}"

    def remote_branch(self, remote: str = UPSTREAM_REMOTE) -> str:
        """Returns the remote-tracking shorthand (`<remote>/chromeos/...`)."""
        return f"{remote}/{self.name}"

    @classmethod
    def try_parse(cls, branch_name: str) -> Self | None:
        """Parses a bare branch name (`chromeos/llvm-r<rev>-<num>`)."""
        m = _LLVM_BRANCH_NAME_RE.match(branch_name)
        if not m:
            return None
        return cls(rev=int(m.group(1)), branch_number=int(m.group(2)))


def list_remote_branches(
    llvm_dir: Path,
    *,
    remote: str = UPSTREAM_REMOTE,
    rev: int | None = None,
) -> list[LLVMBranch]:
    """Lists local remote-tracking ChromeOS LLVM branches on `remote`, sorted.

    Callers that need up-to-date remote refs should run `git_utils.fetch` first.

    Args:
        llvm_dir: Path to the ChromeOS `llvm-project` git checkout.
        remote: Remote name to list branches from (defaults to
            `UPSTREAM_REMOTE`).
        rev: If set, restrict to branches for this specific LLVM revision.
    """
    glob_prefix = f"{remote}/{_LLVM_BRANCH_PREFIX}"
    glob = f"{glob_prefix}*" if rev is None else f"{glob_prefix}{rev}-*"
    ref_prefix = f"refs/remotes/{remote}/"
    branches: list[LLVMBranch] = []
    for ref in git_utils.branch_list(llvm_dir, glob=glob):
        branch = (
            LLVMBranch.try_parse(ref.removeprefix(ref_prefix))
            if ref.startswith(ref_prefix)
            else None
        )
        if not branch:
            logging.warning(
                "Ignoring LLVM branch %s, which doesn't match %s%s<rev>-<num>",
                ref,
                ref_prefix,
                _LLVM_BRANCH_PREFIX,
            )
            continue
        branches.append(branch)
    return sorted(branches)


def detect_latest_branch(
    llvm_dir: Path,
    rev: int,
    *,
    remote: str = UPSTREAM_REMOTE,
) -> LLVMBranch | None:
    """Fetches `remote` and returns the latest LLVM branch for `rev`, if any."""
    git_utils.fetch(llvm_dir, remote=remote)
    branches = list_remote_branches(llvm_dir, remote=remote, rev=rev)
    return branches[-1] if branches else None


def try_get_path() -> Path | None:
    """Returns the path to the CrOS LLVM Repository, if it exists."""
    llvm_project = (
        Path(__file__).resolve().parent.parent.parent / "llvm-project"
    )
    return llvm_project if llvm_project.is_dir() else None


def fetch_upstream(repo_path: Path) -> None:
    """Runs `git fetch` for the upstream branch in the given repo."""
    git_utils.fetch(repo_path, remote=UPSTREAM_REMOTE, branch=UPSTREAM_MAIN)
