// Copyright 2026 The ChromiumOS Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

package main

func warningSuppressionsForLLVM_r614150(packageNameAndCategory string) []string {
	switch packageNameAndCategory {
	// Observed and suppressed on 41 builders during testing.
	// e.g., asurada-cq: https://ci.chromium.org/b/8667721613519970945.
	case "chromeos-base/arc-keymint":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 2 builders during testing.
	// e.g., brask-cq: https://ci.chromium.org/b/8667721614111425601.
	case "chromeos-base/chromeos-ec":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 30 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "chromeos-base/chromeos-fpmcu-dartmonkey-unittests":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 30 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "chromeos-base/chromeos-fpmcu-helipilot-unittests":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 65 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "chromeos-base/drm-tests":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 6 builders during testing.
	// e.g., geralt-cq: https://ci.chromium.org/b/8667721616083721937.
	case "chromeos-base/ec-devutils":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 13 builders during testing.
	// e.g., brya-cq: https://ci.chromium.org/b/8667721614583425393.
	case "chromeos-base/fibocom-firmware":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 15 builders during testing.
	// e.g., brox-cq: https://ci.chromium.org/b/8667721614547102113.
	case "chromeos-base/gemalto-firmware":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 72 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "chromeos-base/libchrome":
		return []string{"-Wno-array-bounds", "-Wno-unused-but-set-global"}
	// Observed and suppressed on 64 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "chromeos-base/vboot_reference":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 65 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "chromeos-base/vboot_reference-tests":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 49 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "media-libs/opencl-cts":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 61 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "media-sound/adhd":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 47 builders during testing.
	// e.g., asurada-cq: https://ci.chromium.org/b/8667721613519970945.
	case "net-misc/fibocom-tools":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 64 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "net-wireless/floss":
		return []string{"-Wno-unused-but-set-global"}
	// Observed on *-flossnext-release-main after the r614150 roll (b/592037111).
	// e.g., cherry-flossnext-release-main: https://ci.chromium.org/b/8663655201757142289.
	case "net-wireless/floss-upstream":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 65 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "sys-apps/frecon":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., guybrush-cq: https://ci.chromium.org/b/8667721616198430113.
	case "sys-boot/amd-cezanne-fsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., skyrim-cq: https://ci.chromium.org/b/8667721618836957169.
	case "sys-boot/amd-mendocino-fsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 2 builders during testing.
	// e.g., brask-cq: https://ci.chromium.org/b/8667721614111425601.
	case "sys-boot/intel-adlfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., nissa-cq: https://ci.chromium.org/b/8667721617298759761.
	case "sys-boot/intel-adlnfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., dedede-cq: https://ci.chromium.org/b/8667721615201738177.
	case "sys-boot/intel-jslfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., rex-cq: https://ci.chromium.org/b/8667721618608304081.
	case "sys-boot/intel-mtlfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., atria-cq: https://ci.chromium.org/b/8667721613607156881.
	case "sys-boot/intel-nvlfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., fatcat-cq: https://ci.chromium.org/b/8667356768724445729.
	case "sys-boot/intel-ptlfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 3 builders during testing.
	// e.g., brask-cq: https://ci.chromium.org/b/8667721614111425601.
	case "sys-boot/intel-rplfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., volteer-cq: https://ci.chromium.org/b/8667721620247118961.
	case "sys-boot/intel-tglfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., nissa-cq: https://ci.chromium.org/b/8667721617298759761.
	case "sys-boot/intel-twlfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., ocelot-cq: https://ci.chromium.org/b/8667721617731767569.
	case "sys-boot/intel-wclfsp":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 7 builders during testing.
	// e.g., brox-cq: https://ci.chromium.org/b/8667721614547102113.
	case "sys-firmware/chromeos-fpmcu-release-buccaneer":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 5 builders during testing.
	// e.g., brask-cq: https://ci.chromium.org/b/8667721614111425601.
	case "sys-firmware/chromeos-fpmcu-release-dartmonkey":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 4 builders during testing.
	// e.g., brya-cq: https://ci.chromium.org/b/8667721614583425393.
	case "sys-firmware/chromeos-fpmcu-release-helipilot":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., nami-cq: https://ci.chromium.org/b/8667721617156578705.
	case "sys-firmware/chromeos-fpmcu-release-nami":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 1 builder during testing.
	// e.g., nocturne-cq: https://ci.chromium.org/b/8667721617546907537.
	case "sys-firmware/chromeos-fpmcu-release-nocturne":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 2 builders during testing.
	// e.g., brya-cq: https://ci.chromium.org/b/8667721614583425393.
	case "sys-firmware/chromeos-fpmcu-release-rosalia":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 36 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "sys-firmware/edk2-ovmf-crosvm":
		return []string{"-Wno-unused-but-set-global"}
	// Observed and suppressed on 69 builders during testing.
	// e.g., amd64-generic-cq: https://ci.chromium.org/b/8667721620709718129.
	case "x11-libs/pango":
		return []string{"-Wno-unused-but-set-global"}
	default:
		return nil
	}
}
