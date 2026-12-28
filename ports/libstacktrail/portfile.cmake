# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: BSD-3-Clause

# The release of stacktrail that contains this version of libstacktrail. Its number
# is another one.
vcpkg_from_github(
    OUT_SOURCE_PATH SOURCE_PATH
    REPO dirkjink/stacktrail
    REF "v1.2.0"
    SHA512 49e5d55881fac820378c3127cd64e9bdd9d9e339b9ad7dafc379ed4cab637562c5f4f7a4052ef0f2b360cf224b952ac2be266b1f616893ecbfcf2a8ba9ca22d7
    HEAD_REF master
)

vcpkg_cmake_configure(
    SOURCE_PATH "${SOURCE_PATH}/libstacktrail"
    OPTIONS
        -DLIBSTACKTRAIL_BUILD_TESTS=OFF
)
vcpkg_cmake_install()
vcpkg_cmake_config_fixup(CONFIG_PATH "lib/cmake/libstacktrail")

file(REMOVE_RECURSE
    "${CURRENT_PACKAGES_DIR}/debug/include"
    "${CURRENT_PACKAGES_DIR}/debug/share"
    "${CURRENT_PACKAGES_DIR}/share/licenses"
)
vcpkg_install_copyright(FILE_LIST "${SOURCE_PATH}/libstacktrail/LICENSE")
