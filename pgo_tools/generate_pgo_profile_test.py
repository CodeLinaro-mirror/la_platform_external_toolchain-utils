# Copyright 2023 The ChromiumOS Authors
# Use of this source code is governed by a BSD-style license that can be
# found in the LICENSE file.

"""Tests for generate_pgo_profile."""

from unittest import mock

from llvm_tools import test_helpers
from pgo_tools import generate_pgo_profile
from pgo_tools import pgo_utils


class Test(test_helpers.TempDirTestCase):
    """Tests for generate_pgo_profile."""

    def test_read_exactly_one_dirent_works(self) -> None:
        tempdir = self.make_tempdir()
        ent = tempdir / "one-ent"
        ent.touch()

        self.assertEqual(
            generate_pgo_profile.read_exactly_one_dirent(tempdir), ent
        )

    def test_read_exactly_one_dirent_fails_when_no_ents(self) -> None:
        tempdir = self.make_tempdir()
        with self.assertRaisesRegex(ValueError, "^Expected exactly one"):
            generate_pgo_profile.read_exactly_one_dirent(tempdir)

    def test_read_exactly_one_dirent_fails_when_multiple_ents(self) -> None:
        tempdir = self.make_tempdir()
        (tempdir / "a").touch()
        (tempdir / "b").touch()
        with self.assertRaisesRegex(ValueError, "^Expected exactly one"):
            generate_pgo_profile.read_exactly_one_dirent(tempdir)

    @mock.patch.object(pgo_utils, "run")
    def test_profraw_conversion_works(self, mock_run: mock.MagicMock) -> None:
        tempdir = self.make_tempdir()
        profiles = [
            tempdir / "profile-foo.profraw",
            tempdir / "profile-bar.profraw",
        ]
        not_a_profile = tempdir / "not-a-profile.profraw"
        for f in profiles + [not_a_profile]:
            f.touch()

        result = generate_pgo_profile.convert_profraw_to_pgo_profile(tempdir)
        self.assertNotEqual(result.stem, ".profraw")
        try:
            # is_relative_to was added in Py3.9; until the chroot has that,
            # this code needs to use `relative_to` & check for exceptions.
            result.relative_to(tempdir)
        except ValueError:
            self.fail(f"{result} should be relative to {tempdir}")

        mock_run.assert_called_once()
        run_cmd = mock_run.call_args[0][0]
        for p in profiles:
            self.assertIn(p, run_cmd)
        self.assertNotIn(not_a_profile, run_cmd)
        self.assertIn(f"--output={result}", run_cmd)

    @mock.patch.object(pgo_utils, "run", autospec=True)
    def test_workload_runner_cmake_cross_flags(
        self, mock_run: mock.MagicMock
    ) -> None:
        tempdir = self.make_tempdir()
        runner = generate_pgo_profile.WorkloadRunner(
            profraw_dir=tempdir / "profiles",
            target_dir=tempdir / "workloads",
            out_dir=tempdir / "out",
        )

        for triple, expected_arch in (
            (generate_pgo_profile.HOST_TRIPLE, None),
            ("x86_64-cros-linux-gnu", "x86_64"),
            ("armv7a-cros-linux-gnueabihf", "armv7a"),
            ("aarch64-cros-linux-gnu", "aarch64"),
        ):
            with self.subTest(triple=triple):
                mock_run.reset_mock()
                runner.run(triple)

                cmake_cmd = mock_run.call_args_list[0].args[0]
                actual_flags = [
                    arg
                    for arg in cmake_cmd
                    if str(arg).startswith(
                        ("-DCMAKE_SYSTEM_NAME=", "-DCMAKE_SYSTEM_PROCESSOR=")
                    )
                ]
                expected_flags = (
                    [
                        "-DCMAKE_SYSTEM_NAME=Linux",
                        f"-DCMAKE_SYSTEM_PROCESSOR={expected_arch}",
                    ]
                    if expected_arch
                    else []
                )
                self.assertEqual(actual_flags, expected_flags)
