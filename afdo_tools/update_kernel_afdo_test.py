# Copyright 2024 The ChromiumOS Authors
# Use of this source code is governed by a BSD-style license that can be
# found in the LICENSE file.

"""Tests for update_kernel_afdo."""

import datetime
import logging
from pathlib import Path
import shutil
import tempfile
import textwrap
import unittest
from unittest import mock

from afdo_tools import update_kernel_afdo
from cros_utils import git_utils
from cros_utils import gs


class Test(unittest.TestCase):
    """Tests for update_kernel_afdo."""

    def make_tempdir(self) -> Path:
        x = Path(tempfile.mkdtemp(prefix="update_kernel_afdo_test_"))
        self.addCleanup(shutil.rmtree, x)
        return x

    def test_kernel_version_parsing(self) -> None:
        self.assertEqual(
            update_kernel_afdo.KernelVersion.parse("5.10"),
            update_kernel_afdo.KernelVersion(major=5, minor=10),
        )

        with self.assertRaisesRegex(ValueError, ".*invalid kernel version.*"):
            update_kernel_afdo.KernelVersion.parse("5")

    def test_kernel_version_formatting(self) -> None:
        self.assertEqual(
            str(update_kernel_afdo.KernelVersion(major=5, minor=10)), "5.10"
        )

    def test_read_update_cfg_file(self) -> None:
        valid_contents = textwrap.dedent(
            """
            # some comment
            # wow
            AMD_KVERS="1.0 1.1"
            ARM_KVERS="1.2"
            AMD_METADATA_FILE="amd/file/path.json" # comment
            ARM_METADATA_FILE="arm/file/path.json"
            """
        )
        tmpdir = self.make_tempdir()
        cfg_path = tmpdir / "test.cfg"
        cfg_path.write_text(valid_contents, encoding="utf-8")
        cfg = update_kernel_afdo.read_update_cfg_file(tmpdir, cfg_path)
        expected_amd64 = update_kernel_afdo.ArchUpdateConfig(
            versions_to_track=[
                update_kernel_afdo.KernelVersion(1, 0),
                update_kernel_afdo.KernelVersion(1, 1),
            ],
            metadata_file=tmpdir / "amd/file/path.json",
        )
        expected_arm = update_kernel_afdo.ArchUpdateConfig(
            versions_to_track=[
                update_kernel_afdo.KernelVersion(1, 2),
            ],
            metadata_file=tmpdir / "arm/file/path.json",
        )

        self.assertEqual(
            cfg,
            {
                update_kernel_afdo.Arch.AMD64: expected_amd64,
                update_kernel_afdo.Arch.ARM: expected_arm,
            },
        )

    def test_parse_kernel_gs_profile(self) -> None:
        timestamp = datetime.datetime.fromtimestamp(1234, datetime.timezone.utc)
        profile = update_kernel_afdo.KernelGsProfile.from_file_name(
            timestamp,
            "R124-15808.0-1710149961.afdo.xz",
        )
        self.assertEqual(
            profile,
            update_kernel_afdo.KernelGsProfile(
                release_number=124,
                chrome_build="15808.0",
                cwp_timestamp=1710149961,
                suffix=".afdo.xz",
                gs_timestamp=timestamp,
            ),
        )

    def test_kernel_gs_profile_file_name(self) -> None:
        timestamp = datetime.datetime.fromtimestamp(1234, datetime.timezone.utc)
        profile = update_kernel_afdo.KernelGsProfile.from_file_name(
            timestamp,
            "R124-15808.0-1710149961.afdo.xz",
        )
        self.assertEqual(profile.file_name_no_suffix, "R124-15808.0-1710149961")
        self.assertEqual(profile.file_name, "R124-15808.0-1710149961.afdo.xz")

    def test_untracked_version_removal(self) -> None:
        kernel_5_10 = update_kernel_afdo.KernelVersion(5, 10)
        kernel_5_15 = update_kernel_afdo.KernelVersion(5, 15)
        kernel_6_1 = update_kernel_afdo.KernelVersion(6, 1)

        self.assertEqual(
            update_kernel_afdo.remove_untracked_mappings(
                descriptors={kernel_5_10: "foo", kernel_5_15: "bar"},
                versions_to_track=(kernel_5_15, kernel_6_1),
            ),
            {kernel_5_15: "bar"},
        )

    @mock.patch.object(gs, "ls", autospec=True)
    def test_kernel_profile_fetcher_caches_urls(
        self, gs_ls_mock: mock.MagicMock
    ) -> None:
        gs_ls_mock.return_value = [
            gs.GsEntry(
                last_modified=datetime.datetime(
                    2024, 3, 4, 10, 38, 50, tzinfo=datetime.timezone.utc
                ),
                gs_path="gs://here/5.4/R124-15786.10-1709548729.afdo.xz",
            )
        ]

        fetcher = update_kernel_afdo.KernelProfileFetcher()
        # Fetch these twice, and assert both that:
        # - Only one fetch is performed.
        # - Mutating the first list won't impact the later fetch.
        result = fetcher.fetch("gs://here/5.4")
        self.assertEqual(len(result), 1)
        del result[:]
        result = fetcher.fetch("gs://here/5.4")
        self.assertEqual(len(result), 1)
        gs_ls_mock.assert_called_once_with("gs://here/5.4")

    @mock.patch.object(update_kernel_afdo.KernelProfileFetcher, "fetch")
    def test_newest_afdo_artifact_finding_works(
        self, fetch: mock.MagicMock
    ) -> None:
        late = update_kernel_afdo.KernelGsProfile.from_file_name(
            datetime.datetime.fromtimestamp(1236, datetime.timezone.utc),
            "R124-15786.10-1709548729.afdo.xz",
        )
        early = update_kernel_afdo.KernelGsProfile.from_file_name(
            datetime.datetime.fromtimestamp(1234, datetime.timezone.utc),
            "R124-99999.99-9999999999.afdo.xz",
        )
        fetch.return_value = [early, late]

        self.assertEqual(
            update_kernel_afdo.find_newest_afdo_artifact(
                update_kernel_afdo.KernelProfileFetcher(),
                update_kernel_afdo.Arch.AMD64,
                update_kernel_afdo.KernelVersion(5, 4),
                release_number=124,
            ),
            late,
        )

    def test_afdo_descriptor_file_round_trips(self) -> None:
        tmpdir = self.make_tempdir()
        file_path = tmpdir / "desc-file.json"

        contents = {
            update_kernel_afdo.KernelVersion(5, 10): "file1",
            update_kernel_afdo.KernelVersion(5, 15): "file2",
        }
        self.assertTrue(
            update_kernel_afdo.write_afdo_descriptor_file(file_path, contents)
        )
        self.assertEqual(
            update_kernel_afdo.read_afdo_descriptor_file(file_path),
            contents,
        )

    def test_afdo_descriptor_file_refuses_to_rewrite_identical_contents(
        self,
    ) -> None:
        tmpdir = self.make_tempdir()
        file_path = tmpdir / "desc-file.json"

        contents = {
            update_kernel_afdo.KernelVersion(5, 10): "file1",
            update_kernel_afdo.KernelVersion(5, 15): "file2",
        }
        self.assertTrue(
            update_kernel_afdo.write_afdo_descriptor_file(file_path, contents)
        )
        self.assertFalse(
            update_kernel_afdo.write_afdo_descriptor_file(file_path, contents)
        )

    @staticmethod
    def _make_branches(
        *, canary: int, beta: int, stable: int
    ) -> dict[git_utils.Channel, git_utils.ChannelBranch]:
        return {
            git_utils.Channel.CANARY: git_utils.ChannelBranch(
                "cros", canary, "main"
            ),
            git_utils.Channel.BETA: git_utils.ChannelBranch(
                "cros", beta, f"release-R{beta}-16868.B"
            ),
            git_utils.Channel.STABLE: git_utils.ChannelBranch(
                "cros", stable, f"release-R{stable}-16836.B"
            ),
        }

    def _setup_update_dir(
        self,
        initial_amd_mappings: dict[update_kernel_afdo.KernelVersion, str],
    ) -> tuple[Path, Path]:
        tmpdir = self.make_tempdir()
        cfg_file = tmpdir / "afdo_tools" / "update_kernel_afdo.cfg"
        cfg_file.parent.mkdir()
        amd_kvers = " ".join(str(k) for k in initial_amd_mappings)
        cfg_file.write_text(
            textwrap.dedent(
                f"""
                AMD_KVERS="{amd_kvers}"
                ARM_KVERS=""
                AMD_METADATA_FILE="amd.json"
                ARM_METADATA_FILE="arm.json"
                """
            ),
            encoding="utf-8",
        )
        (tmpdir / "arm.json").write_text("{}\n", encoding="utf-8")
        amd_metadata = tmpdir / "amd.json"
        update_kernel_afdo.write_afdo_descriptor_file(
            amd_metadata, initial_amd_mappings
        )
        return tmpdir, amd_metadata

    @mock.patch.object(update_kernel_afdo, "git_checkout", autospec=True)
    def test_update_afdo_for_channel_respects_skip_lists(
        self,
        git_checkout: mock.MagicMock,
    ) -> None:
        kver_5_4 = update_kernel_afdo.KernelVersion(5, 4)
        kver_5_10 = update_kernel_afdo.KernelVersion(5, 10)
        kver_6_1 = update_kernel_afdo.KernelVersion(6, 1)
        kver_6_6 = update_kernel_afdo.KernelVersion(6, 6)
        tmpdir, amd_metadata = self._setup_update_dir(
            {
                kver_5_4: "old-5_4",
                kver_5_10: "old-5_10",
                kver_6_1: "old-6_1",
                kver_6_6: "old-6_6",
            },
        )

        now = datetime.datetime(2026, 11, 2, tzinfo=datetime.timezone.utc)
        fresh = update_kernel_afdo.KernelGsProfile.from_file_name(
            now - datetime.timedelta(days=1),
            "R156-16836.19-1792976627.afdo.xz",
        )

        def fake_fetch(gs_url: str) -> list[update_kernel_afdo.KernelGsProfile]:
            if gs_url.endswith("/amd64/6.6"):
                return [fresh]
            self.fail(f"Unexpected fetch for skipped URL: {gs_url}")

        fetcher = mock.create_autospec(
            update_kernel_afdo.KernelProfileFetcher, instance=True
        )
        fetcher.fetch.side_effect = fake_fetch
        amd64_6_6 = (update_kernel_afdo.Arch.AMD64, kver_6_6)
        result = update_kernel_afdo.update_afdo_for_channel(
            fetcher,
            tmpdir,
            update_kernel_afdo.ProfileSelectionInfo(
                now=now,
                max_profile_age=datetime.timedelta(days=10),
            ),
            git_utils.Channel.STABLE,
            self._make_branches(canary=159, beta=158, stable=156),
            skipped_versions={
                156: ((update_kernel_afdo.Arch.AMD64, kver_6_1),),
                154: (amd64_6_6,),
            },
            skipped_channel_versions=(
                update_kernel_afdo.SKIPPED_CHANNEL_VERSIONS
                | {git_utils.Channel.BETA: (amd64_6_6,)}
            ),
        )
        git_checkout.assert_called_once()
        self.assertEqual(
            result,
            update_kernel_afdo.UpdateResult(
                made_changes=True,
                had_failures=False,
            ),
        )
        self.assertEqual(
            update_kernel_afdo.read_afdo_descriptor_file(amd_metadata),
            {
                kver_5_4: "old-5_4",
                kver_5_10: "old-5_10",
                kver_6_1: "old-6_1",
                kver_6_6: fresh.file_name_no_suffix,
            },
        )

    @mock.patch.object(update_kernel_afdo, "git_checkout", autospec=True)
    def test_update_afdo_for_channel_late_beta_staleness(
        self,
        _git_checkout: mock.MagicMock,
    ) -> None:
        kver_5_4 = update_kernel_afdo.KernelVersion(5, 4)
        kver_5_10 = update_kernel_afdo.KernelVersion(5, 10)
        kver_6_6 = update_kernel_afdo.KernelVersion(6, 6)
        now = datetime.datetime(2026, 11, 27, tzinfo=datetime.timezone.utc)
        selection_info = update_kernel_afdo.ProfileSelectionInfo(
            now=now,
            max_profile_age=datetime.timedelta(days=10),
        )
        stale_157 = update_kernel_afdo.KernelGsProfile.from_file_name(
            now - datetime.timedelta(days=18),
            "R157-16852.10-1793585428.afdo.xz",
        )
        stale_158 = update_kernel_afdo.KernelGsProfile.from_file_name(
            now - datetime.timedelta(days=11),
            "R158-16868.13-1794795092.afdo.xz",
        )
        fresh_158 = update_kernel_afdo.KernelGsProfile.from_file_name(
            now - datetime.timedelta(days=2),
            "R158-16868.20-1795500000.afdo.xz",
        )
        stale_160 = update_kernel_afdo.KernelGsProfile.from_file_name(
            now - datetime.timedelta(days=11),
            "R160-16900.0-1794795092.afdo.xz",
        )
        no_profiles: list[update_kernel_afdo.KernelGsProfile] = []
        early_beta = self._make_branches(canary=159, beta=158, stable=156)
        late_beta = self._make_branches(canary=160, beta=158, stable=156)

        cases = (
            (
                "late_beta_exempt_stale_and_fresh",
                git_utils.Channel.BETA,
                late_beta,
                {kver_5_4: [stale_158], kver_5_10: [fresh_158]},
                False,
                logging.WARNING,
            ),
            (
                "early_beta_exempt_kernel_stale",
                git_utils.Channel.BETA,
                early_beta,
                {kver_5_4: [stale_158]},
                True,
                logging.ERROR,
            ),
            (
                "late_beta_non_exempt_kernel_stale",
                git_utils.Channel.BETA,
                late_beta,
                {kver_6_6: [stale_158]},
                True,
                logging.ERROR,
            ),
            (
                "late_beta_exempt_kernel_missing",
                git_utils.Channel.BETA,
                late_beta,
                {kver_5_4: no_profiles},
                True,
                logging.ERROR,
            ),
            (
                "late_beta_exempt_kernel_stale_fallback",
                git_utils.Channel.BETA,
                late_beta,
                {kver_5_4: [stale_157]},
                True,
                logging.ERROR,
            ),
            (
                "canary_exempt_kernel_stale",
                git_utils.Channel.CANARY,
                late_beta,
                {kver_5_4: [stale_160]},
                True,
                logging.ERROR,
            ),
        )
        gs_base = update_kernel_afdo.Arch.AMD64.cwp_gs_location
        for (
            name,
            channel,
            branches,
            profiles_by_kver,
            expect_failure,
            expected_level,
        ) in cases:
            with self.subTest(name=name):
                initial = {k: f"old-{k}" for k in profiles_by_kver}
                tmpdir, amd_metadata = self._setup_update_dir(initial)
                fetcher = mock.create_autospec(
                    update_kernel_afdo.KernelProfileFetcher, instance=True
                )
                fetcher.fetch.side_effect = {
                    f"{gs_base}/{k}": v for k, v in profiles_by_kver.items()
                }.__getitem__
                with self.assertLogs(level=expected_level) as logs:
                    result = update_kernel_afdo.update_afdo_for_channel(
                        fetcher,
                        tmpdir,
                        selection_info,
                        channel,
                        branches,
                        skipped_versions={},
                        skipped_channel_versions=(
                            update_kernel_afdo.SKIPPED_CHANNEL_VERSIONS
                        ),
                    )
                self.assertEqual(
                    result,
                    update_kernel_afdo.UpdateResult(
                        made_changes=any(profiles_by_kver.values()),
                        had_failures=expect_failure,
                    ),
                )
                self.assertEqual(
                    {r.levelno for r in logs.records},
                    {expected_level},
                )
                self.assertEqual(
                    update_kernel_afdo.read_afdo_descriptor_file(amd_metadata),
                    {
                        k: v[0].file_name_no_suffix if v else initial[k]
                        for k, v in profiles_by_kver.items()
                    },
                )
