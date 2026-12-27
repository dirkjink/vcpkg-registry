# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: BSD-3-Clause

# The release of stacktrail that contains this version of libstacktrail-cpp.
vcpkg_from_github(
    OUT_SOURCE_PATH SOURCE_PATH
    REPO dirkjink/stacktrail
    REF "v1.0.0"
    SHA512 c38a144774683a6376aa65e7f4a2312449ddf284b54780b550969ad58b91a4bd7af2791ce8d40d643aa80b1a9e3b4aa30d8958303495d895687bc863d7b82f53
    HEAD_REF master
)

vcpkg_cmake_configure(
    SOURCE_PATH "${SOURCE_PATH}/libstacktrail-cpp"
    OPTIONS
        -DLIBSTACKTRAIL_CPP_BUILD_TESTS=OFF
)
vcpkg_cmake_install()
vcpkg_cmake_config_fixup(CONFIG_PATH "lib/cmake/libstacktrail-cpp")

file(REMOVE_RECURSE
    "${CURRENT_PACKAGES_DIR}/debug/include"
    "${CURRENT_PACKAGES_DIR}/debug/share"
    "${CURRENT_PACKAGES_DIR}/share/licenses"
)
vcpkg_install_copyright(FILE_LIST "${SOURCE_PATH}/libstacktrail-cpp/LICENSE")
