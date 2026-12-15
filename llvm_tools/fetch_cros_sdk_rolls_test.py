# Copyright 2026 The ChromiumOS Authors
# Use of this source code is governed by a BSD-style license that can be
# found in the LICENSE file.

"""Tests for fetch_cros_sdk_rolls."""

import unittest
from unittest import mock

from cros_utils import gs
from llvm_tools import fetch_cros_sdk_rolls


class Test(unittest.TestCase):
    """Tests for fetch_cros_sdk_rolls."""

    @mock.patch.object(gs, "ls", autospec=True)
    def test_fetch_all_sdk_manifest_paths_filters_to_direct_children(
        self, ls_mock: mock.MagicMock
    ) -> None:
        prefix = "gs://chromiumos-sdk"
        gs_paths = [
            f"{prefix}/cros-sdk-2026.04.02.120000.Manifest",
            f"{prefix}/cros-sdk-2026.04.01.120000.Manifest/nested.Manifest",
            f"{prefix}/cros-sdk-2026.04.01.120000.Manifest/other.txt",
            f"{prefix}/cros-sdk-2026.04.01.120000.Manifest/",
            f"{prefix}/cros-sdk-2025.12.31.235959.Manifest",
        ]
        ls_mock.return_value = [
            gs.GsEntry(last_modified=None, gs_path=p) for p in gs_paths
        ]

        self.assertEqual(
            fetch_cros_sdk_rolls.fetch_all_sdk_manifest_paths(),
            [
                f"{prefix}/cros-sdk-2025.12.31.235959.Manifest",
                f"{prefix}/cros-sdk-2026.04.02.120000.Manifest",
            ],
        )
