# Copyright 2026 The ChromiumOS Authors
# Use of this source code is governed by a BSD-style license that can be
# found in the LICENSE file.

"""Tests for cros_llvm_repo."""

from pathlib import Path
import unittest
from unittest import mock

from cros_utils import git_utils
from llvm_tools import cros_llvm_repo


class LLVMBranchTest(unittest.TestCase):
    """Tests for LLVMBranch parsing and formatting."""

    def test_formatting(self) -> None:
        branch = cros_llvm_repo.LLVMBranch(rev=530567, branch_number=2)
        self.assertEqual(branch.name, "chromeos/llvm-r530567-2")
        self.assertEqual(branch.remote_branch(), "cros/chromeos/llvm-r530567-2")
        self.assertEqual(
            branch.remote_branch("origin"), "origin/chromeos/llvm-r530567-2"
        )

    def test_try_parse(self) -> None:
        self.assertEqual(
            cros_llvm_repo.LLVMBranch.try_parse("chromeos/llvm-r1234567-42"),
            cros_llvm_repo.LLVMBranch(rev=1234567, branch_number=42),
        )
        for bad in (
            "",
            "main",
            "cros/chromeos/llvm-r614150-1",
            "refs/remotes/cros/chromeos/llvm-r614150-1",
            "chromeos/llvm-r614150",
            "chromeos/llvm-r614150-wip",
            "chromeos/llvm-r614150-1-extra",
        ):
            with self.subTest(bad=bad):
                self.assertIsNone(cros_llvm_repo.LLVMBranch.try_parse(bad))


@mock.patch.object(git_utils, "branch_list", autospec=True)
class ListRemoteBranchesTest(unittest.TestCase):
    """Tests for list_remote_branches."""

    def test_list_all_filters_and_sorts(
        self, mock_branch_list: mock.Mock
    ) -> None:
        llvm_dir = Path("/cros/src/third_party/llvm-project")
        mock_branch_list.return_value = [
            "refs/remotes/cros/chromeos/llvm-r639965-1",
            "refs/remotes/cros/chromeos/llvm-r614150-10",
            "refs/remotes/cros/chromeos/llvm-r614150-2",
            "refs/remotes/cros/chromeos/llvm-r614150-1",
            "refs/remotes/cros/chromeos/llvm-r615000-wip",
            "refs/heads/cros/chromeos/llvm-r615000-1",
            "refs/remotes/other/chromeos/llvm-r615000-1",
        ]
        result = cros_llvm_repo.list_remote_branches(llvm_dir)
        self.assertEqual(
            result,
            [
                cros_llvm_repo.LLVMBranch(rev=614150, branch_number=1),
                cros_llvm_repo.LLVMBranch(rev=614150, branch_number=2),
                cros_llvm_repo.LLVMBranch(rev=614150, branch_number=10),
                cros_llvm_repo.LLVMBranch(rev=639965, branch_number=1),
            ],
        )
        mock_branch_list.assert_called_once_with(
            llvm_dir, glob="cros/chromeos/llvm-r*"
        )

    def test_list_single_rev_custom_remote(
        self, mock_branch_list: mock.Mock
    ) -> None:
        llvm_dir = Path("/cros/src/third_party/llvm-project")
        mock_branch_list.return_value = [
            "refs/remotes/other/chromeos/llvm-r614150-2",
            "refs/remotes/other/chromeos/llvm-r614150-1",
        ]
        result = cros_llvm_repo.list_remote_branches(
            llvm_dir, remote="other", rev=614150
        )
        self.assertEqual(
            result,
            [
                cros_llvm_repo.LLVMBranch(rev=614150, branch_number=1),
                cros_llvm_repo.LLVMBranch(rev=614150, branch_number=2),
            ],
        )
        mock_branch_list.assert_called_once_with(
            llvm_dir, glob="other/chromeos/llvm-r614150-*"
        )


@mock.patch.object(cros_llvm_repo, "list_remote_branches", autospec=True)
@mock.patch.object(git_utils, "fetch", autospec=True)
class DetectLatestBranchTest(unittest.TestCase):
    """Tests for detect_latest_branch."""

    def test_returns_latest_branch(
        self, mock_fetch: mock.Mock, mock_list: mock.Mock
    ) -> None:
        llvm_dir = Path("/cros/src/third_party/llvm-project")
        mock_list.return_value = [
            cros_llvm_repo.LLVMBranch(rev=614150, branch_number=1),
            cros_llvm_repo.LLVMBranch(rev=614150, branch_number=2),
        ]
        self.assertEqual(
            cros_llvm_repo.detect_latest_branch(llvm_dir, rev=614150),
            cros_llvm_repo.LLVMBranch(rev=614150, branch_number=2),
        )
        mock_fetch.assert_called_once_with(llvm_dir, remote="cros")
        mock_list.assert_called_once_with(llvm_dir, remote="cros", rev=614150)

    def test_returns_none_when_missing(
        self, mock_fetch: mock.Mock, mock_list: mock.Mock
    ) -> None:
        llvm_dir = Path("/cros/src/third_party/llvm-project")
        mock_list.return_value = []
        self.assertIsNone(
            cros_llvm_repo.detect_latest_branch(
                llvm_dir, rev=614150, remote="other"
            )
        )
        mock_fetch.assert_called_once_with(llvm_dir, remote="other")
        mock_list.assert_called_once_with(llvm_dir, remote="other", rev=614150)
