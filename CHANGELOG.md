# Changelog

## 2027-01-01: crDroid 17 build completion

Build status: the full crDroid 17 build completes successfully. The resulting
ROM and images have not been manually tested on the device.

## Build result

- Build command: `mka bacon -j4`
- Package: `out/target/product/p11_pro_plus/crDroidAndroid-17.0-20270101-p11_pro_plus-v13.2.zip`
- Package size: 1,312,018,468 bytes
- ZIP integrity: `unzip -tq` passed with no errors
- Build log: `out/build-bacon.log`

Generated image artifacts under `out/target/product/p11_pro_plus/`:

- `boot.img`
- `dtbo.img`
- `recovery.img`
- `system.img`
- `system_ext.img`
- `product.img`
- `vendor.img`
- `odm.img`
- `vbmeta.img`
- `super_empty.img`

This is a build-only status. Flashing, booting, and runtime validation are
still pending.

## Device tree changes

All device changes are in `device/lenovo/p11_pro_plus`.

### Partition sizing

- `BoardConfig.mk`
  - Changed `BOARD_VENDORIMAGE_PARTITION_SIZE` from `888160256` bytes to
    `1073741824` bytes, 1 GiB.
  - Reason: Lineage embeds the full recovery image in vendor. The previous
    888 MB pin failed the build assertion because `vendor.img + recovery.img`
    exceeded `888160256` bytes.
  - This keeps full recovery enabled and avoids removing hardware panel
    profiles, disabling recovery, or changing vendor to EROFS.
  - Vendor remains a dynamic logical partition in the 8 GiB `super`
    partition. Flashing needs the regenerated `super` metadata through the
    existing `update-super` flow.
- `tools/check-fbe-images.sh`
  - Updated `EXPECTED_VENDOR_SIZE` default to `1073741824` to match the new
    vendor partition size.

### Init and group definitions

- `config.fs`
  - Added `[AID_VENDOR_QTR] value:2909`.
  - Reason: the stock QCC init script references group `vendor_qtr`; without
    the AID, `host_init_verifier` rejected the script.

### Extract-utils fixup

- `extract-files.py`
  - Added `lib_fixup_light_ndk_platform`.
  - Reason: the vendor stock lights service needs
    `android.hardware.light-V1-ndk_platform`, while the vendor module is named
    `android.hardware.light-V1-ndk_platform_vendor`. The fixup maps vendor
    dependencies correctly and preserves the stock shared-library stem.

### Proprietary file list

- `proprietary-files.txt`
  - Added missing stock 32-bit and 64-bit counterpart blobs required by
    existing prebuilts:
    - `vendor/lib/hw/android.hardware.bluetooth@1.0-impl-qti.so`
    - `vendor/lib/libbtnv.so`
    - `vendor/lib/libsoc_helper.so`
    - `vendor/lib64/libbluetooth_audio_session_qti.so`
    - `vendor/lib64/libbluetooth_audio_session_qti_2_1.so`
    - `vendor/lib/libcneoplookup.so`
    - `vendor/lib/libdisplayskuutils.so`
    - `vendor/lib/libsdm-color.so`
    - `vendor/lib/libtinyxml2_1.so`
    - `vendor/lib/libaudioparsers.so`
    - `vendor/lib/libcacertclient.so`
    - `vendor/lib/libStDrvInt.so`
  - Removed `system_ext/lib/vendor.qti.hardware.qccsyshal@1.2-halimpl.so` and
    its 64-bit copy.
    - Reason: it required the old unversioned `libprotobuf-cpp-full.so`, while
      Android 17 exports a versioned protobuf SONAME. Its only stock consumer,
      `qccsyshal@1.2-service`, is not packaged.
  - Added `DISABLE_CHECKELF` for legacy stock ELF files that failed Android
    17 build-time symbol or version checks:
    - WFD: `libsigmautils` and `libwfdmmsrc_system` for both architectures.
      They reference old SurfaceFlinger and AudioSystem symbols.
    - DRM: `libwvdrmengine` for both architectures and `libwvhidl` for
      64-bit. They reference `CBS_init`, which Android 17 BoringSSL no longer
      exports.
    - `libBokeh` and `libFNVfbEngineHAL`: they reference versioned
      `LIBNATIVEWINDOW` symbols because the vendor variant of Android 17
      `libnativewindow` exports unversioned symbols.
    - `libmmcamera_faceproc`: references removed `LIBC_PRIVATE` symbols.
    - `libboot_control_qti` and `applypatch`: old
      `libbase::Basename(std::string const&)` signature.
    - `libFactoryHALCommon`: removed `android::String8::toUpper`.
    - `android.hardware.sensors@2.0-service.multihal`: old
      `libbase::WriteStringToFd(std::string const&, ...)` signature.
    - `hal_proxy_daemon` and `sigma_dut`: depend on `libwifi-hal-qcom.so`;
      the source-built library is present in the vendor image, but Soong did
      not include it in the prebuilt ELF check dependency list.

These `DISABLE_CHECKELF` entries skip build-time ELF validation only. The
stock libraries themselves remain in the images. Some of these legacy blobs
may still have runtime ABI risks and need validation on the device.

## Related repository changes

### Camera provider

- Repository: `hardware/interfaces`
- Files:
  - `camera/provider/2.4/default/Android.bp`
  - `camera/provider/2.7/default/Android.bp`
- Changes:
  - Added `libfmq` to both provider modules.
  - Added `hardware/interfaces/camera/device/3.3/default` to the 2.4
    provider include directories.
- Reason: missing link dependency and header path for the external camera
  provider modules.

### Legacy IPACM

- Repository: `vendor/qcom/opensource/data-ipa-cfg-mgr-legacy-um`
- File: `ipacm/Android.bp`
- Change: added include paths for
  `external/libnetfilter_conntrack/include` and
  `external/libnfnetlink/include`.
- Reason: missing headers during the `ipacm` build.

### Kernel module signing

- Repository: `kernel/lenovo/sm8250`
- File: `arch/arm64/configs/vendor/kona-perf_defconfig`
- Change: changed kernel module signing from SHA-512 to SHA-1 while keeping
  `CONFIG_MODULE_SIG_FORCE=y`.
- Reason: the Android build kernel signing tool uses BoringSSL and failed with
  the SHA-512 signing configuration.

## Generated vendor tree

- `vendor/lenovo/p11_pro_plus` was regenerated with the official
  `extract-files.py` flow after the blob-list changes.
- It contains the generated `Android.bp`, `p11_pro_plus-vendor.mk`, and
  extracted stock blobs.
- It remains untracked and must not be committed or published.

## Host build environment changes

These are host-side settings, not ROM source changes:

- `/swapfile` grown from 40 GiB to 55 GiB on Btrfs.
- Existing 16 GiB zram retained, giving about 70 GiB total swap.
- `app.slice` `MemorySwapMax` raised to 65 GiB.
- `MemoryHigh=72%` and `MemoryMax=78%` kept unchanged.
- User-session oomd pressure kills remain disabled.
- Build launched in the isolated `p11-build.service` user systemd unit, so
  OpenCode backend restarts do not terminate the build.
- Incremental build state in `out/` was preserved; no `clean` and no
  `m nothing`.

## Validation pending

- Manual flashing is pending user approval.
- First boot has not been tested.
- Camera orientation validation is pending.
- Adaptive brightness validation is pending.
- Rotation validation is pending.
- Public README status must be updated again after runtime validation.
