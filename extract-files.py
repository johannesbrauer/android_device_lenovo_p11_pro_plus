#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2026 johannesbrauer
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_lib import (
    lib_fixup_remove,
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)


def lib_fixup_light_ndk_platform(lib: str, partition: str) -> str:
    if partition == 'vendor':
        return f'{lib}_vendor'
    return lib


lib_fixups_user: lib_fixups_user_type = {
    **lib_fixups,
    'android.hardware.light-V1-ndk_platform': lib_fixup_light_ndk_platform,
    'android.media.audio.common.types-V1-cpp': lib_fixup_remove,
    'libmdnssd': lib_fixup_remove,
}

namespace_imports = [
    'hardware/qcom-caf/sm8250',
    'hardware/qcom-caf/wlan',
    'hardware/qcom-caf/wlan/qcwcn',
    'vendor/qcom/opensource/commonsys/display',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/display',
    'vendor/qcom/opensource/data-ipa-cfg-mgr-legacy-um',
    'vendor/qcom/opensource/dataservices',
]

module = ExtractUtilsModule(
    'p11_pro_plus',
    'lenovo',
    lib_fixups=lib_fixups_user,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
