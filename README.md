# Android device tree for Lenovo Xiaoxin Pad Pro 2021 (TB-J716F)

```
#
# Copyright (C) 2024 The LineageOS Project
#
# SPDX-License-Identifier: Apache-2.0
#
```

## Origin and attribution

This device tree descends from the Lenovo TB-J716F (`p11_pro_plus`) LineageOS device tree created by David Wronek (`ungeskriptet`) and other contributors:

- Original device tree: `https://github.com/ungeskriptet/android_device_lenovo_p11_pro_plus` (LineageOS 21 baseline)

The Android 16/17 and crDroid 17 port, hardware enablement, HAL and SELinux fixes, prebuilt updates, and diagnostic tools were developed by `wanfanggreat`:

- Android 17 port: `https://github.com/wanfanggreat/android_device_lenovo_p11_pro_plus`

This fork is maintained by `johannesbrauer`. The extract-utils migration, VNDK and RFSA extraction fixes, and documentation changes are in its history:

- Current fork: `https://github.com/johannesbrauer/android_device_lenovo_p11_pro_plus`

The tree also incorporates or derives from work by the LineageOS project, crDroid, Qualcomm CodeAurora, and Android Open Source Project contributors, as recorded in file headers and commit history. The `17.0` branch begins with an imported lineage-21 snapshot; the earlier upstream history is preserved in tag `archive/lineage-21` and in the upstream repositories listed above. Individual commit authors should be preserved in git history.

## Licensing

Source files retain their SPDX license identifiers and copyright headers. Most device configuration files are Apache-2.0 as declared in their headers. Prebuilt binaries and stock files under `prebuilts/` remain under their original vendor or upstream licenses and are not relicensed by this repository. Do not remove existing copyright, license, or attribution notices when modifying a file.

Device configuration for the Lenovo Xiaoxin Pad Pro 2021, model TB-J716F, codename `p11_pro_plus`.

- Platform: Qualcomm SM8250 (kona)
- Target: crDroid 17 / Android 17, target-level 7
- Variant: `lineage_p11_pro_plus-userdebug`
- Stock base: ZUI 15.0.485 (Android 13, build `TKQ1.221013.002`)
- Status: full crDroid 17 build completes; not manually tested on device. Camera orientation, adaptive brightness, and rotation validation are still pending. See [CHANGELOG.md](CHANGELOG.md).

This repository contains public source configuration only. Proprietary vendor blobs are not tracked here; they are extracted locally from stock firmware.

## Companion repositories

| Component | Repository | Branch |
|---|---|---|
| Device | `https://github.com/johannesbrauer/android_device_lenovo_p11_pro_plus` | `17.0` |
| Kernel | `https://github.com/johannesbrauer/android_kernel_lenovo_sm8250` | `17.0` |
| Display HAL | `https://github.com/johannesbrauer/android_hardware_qcom_display` | `17.0` |
| Boot control | `https://github.com/johannesbrauer/android_hardware_qcom_bootctrl` | `17.0` |
| Hardware interfaces | `https://github.com/johannesbrauer/android_hardware_interfaces` | `17.0` |
| Legacy IPACM | `https://github.com/johannesbrauer/android_vendor_qcom_opensource_data-ipa-cfg-mgr` | `17.0` |

## Quick start

Assumes a synced crDroid 17 source tree with this device tree and the companion projects in place.

### 1. Prepare the stock dump

Extract the ZUI 15.0.485 firmware archive so that the dump directory contains the stock partitions, or at least `super.img` for the extractor to unpack.

### 2. Extract proprietary blobs

Run from the Android source tree root:

```bash
PYTHONPATH=tools/extract-utils python3 \
  device/lenovo/p11_pro_plus/extract-files.py \
  /path/to/zui-15.0.485-dump
```

This writes generated makefiles and blobs into `vendor/lenovo/p11_pro_plus`. Do not add that directory to Git and do not publish its contents.

### 3. Build

```bash
source build/envsetup.sh
brunch p11_pro_plus
```

`brunch` selects `lineage_p11_pro_plus-userdebug` and runs `mka bacon`. A successful build writes images and the flashable package to `out/target/product/p11_pro_plus/`.

The first clean build on a 4-core host can take several hours. Incremental builds reuse `out/`.

## Architecture

| Path | Responsibility |
|---|---|
| `AndroidProducts.mk`, `lineage_p11_pro_plus.mk` | Product registration, inheritance, and product identity |
| `BoardConfig.mk` | Partitions, dynamic `super`, boot image, kernel source/config, recovery, SELinux |
| `device.mk` | Packages, permissions, HALs, overlays, prebuilt stock files, Goodix shim |
| `manifest.xml` | Device VINTF HAL declarations for target-level 7 |
| `compatibility_matrix.xml`, `framework_compatibility_matrix.xml` | Framework/device compatibility matrices |
| `sepolicy/` | Vendor, private, and public SELinux policy |
| `rootdir/` | Init scripts, fstab, ueventd, service definitions |
| `overlay/`, `rro_overlays/` | Framework and resource configuration overlays |
| `audio/`, `wifi/`, `usr/idc/`, `default-permissions/` | Device configuration and permissions |
| `extract-files.py`, `setup-makefiles.py`, `proprietary-files.txt` | Stock blob extraction and vendor makefile generation |

Kernel source and configuration are in the companion kernel repository:

- Source path: `kernel/lenovo/sm8250`
- Defconfig: `vendor/kona-perf_defconfig`

Current kernel/boot technical debt:

- DTB and DTBO are temporarily supplied by `prebuilts/dtb*.img`.
- Some kernel modules are still supplied from `prebuilts/modules`.
- OTA VINTF kernel enforcement and UFFD GC are disabled because the 4.19.312 kernel is below the target FCM requirement.

## Proprietary files

Blob entries live in `proprietary-files.txt` and are consumed by the official extract-utils wrappers.

Conventions specific to this device:

- Destination paths use partition prefixes such as `vendor/lib64/...`.
- `source:destination` entries copy VNDK v30 libraries from their stock location to a vendor path.
- The stock `light-V1-ndk.so` non-platform library is absent; only `light-V1-ndk_platform.so` is installed.
- Two 64-bit RFSA skel libraries use `;MAKE_COPY_RULE_ONLY` to avoid an extract-utils common-tree assertion when both `lib/rfsa` and `lib64/rfsa` are present.
- Goodix fingerprint files are handled by `prebuilts/stock` and `libhidlbase_shim`, not by a custom extractor fixup.
- `already a package, no need for -` messages from extract-utils are non-fatal.

## Contributing

1. Make changes in the narrowest repository that owns the behavior.
2. Keep device changes on branch `17.0`; use `17.0-p11_pro_plus` for the display fork.
3. Build and test the change.
4. Commit with a `p11_pro_plus:` prefix for device tree changes or the matching component prefix.
5. Push source changes only. Do not commit generated vendor files or proprietary blobs.

For official crDroid submission, device and kernel repositories are expected to be public and tracked from the crDroid organization, with dependency metadata in `crdroid.dependencies`. Vendor blobs must not be published as a repository; document the extraction procedure instead.

- crDroid rules and guidelines: `https://github.com/crdroidandroid/rules-and-guidelines`
- crDroid build targets and dependencies: `https://github.com/crdroidandroid/build_targets`
- LineageOS extract-utils: `https://github.com/LineageOS/android_tools_extract-utils`

## Troubleshooting

- Missing vendor makefiles: rerun `extract-files.py`.
- Missing blob in extraction: verify the file exists in the stock dump and add a correct source mapping.
- Extract-utils common-tree assertion: check whether a 64-bit RFSA entry needs `;MAKE_COPY_RULE_ONLY`.
- Wrong product target: run `source build/envsetup.sh`, then `brunch p11_pro_plus`.

## Safety

Never relock the bootloader and never flash the stock QPST package. Do not overwrite `persist`, `modemst*`, `fpinfo`, `frp`, `devinfo`, or bootloader partitions. If an A/B bootloop occurs, switch slots manually with `fastboot --set-active=a`.

## References

- Android build overview: `https://source.android.com/docs/setup/build`
- Building Android: `https://source.android.com/docs/setup/build/building`
- Android architecture: `https://source.android.com/docs/core/architecture`
- SELinux: `https://source.android.com/docs/security/features/selinux`
- VINTF: `https://source.android.com/docs/core/architecture/vintf`
- repo tool: `https://gerrit.googlesource.com/git-repo/+/HEAD/README.md`
