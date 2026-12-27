# vcpkg-registry

<!-- The build badge shows the required check "Build" on main, not the
     workflow: a macOS job that gets no runner fails the workflow, but
     "Build" does not depend on it (build.yml, job "macos"). -->
[![Build](https://img.shields.io/github/check-runs/dirkjink/vcpkg-registry/main?nameFilter=Build&label=Build)](https://github.com/dirkjink/vcpkg-registry/actions/workflows/build.yml?query=branch%3Amain)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/dirkjink/vcpkg-registry/badge)](https://scorecard.dev/viewer/?uri=github.com/dirkjink/vcpkg-registry)

A [vcpkg registry](https://learn.microsoft.com/vcpkg/concepts/registries) with the ports of
[stacktrail](https://github.com/dirkjink/stacktrail), a library that prints the backtrace of a program with function
names, files and lines.

| Port | Contents |
| --- | --- |
| `libstacktrail` | the C library |
| `libstacktrail-cpp` | the library for C++17 with the interface of `std::stacktrace`; installs `libstacktrail`, too |

They support Linux, macOS, and Windows with MinGW. MSVC is not supported.

## Use the ports

1. Add the registry to `vcpkg-configuration.json`, beside the `vcpkg.json` of your project:

   ```json
   {
     "default-registry": {
       "kind": "git",
       "repository": "https://github.com/microsoft/vcpkg",
       "baseline": "<commit of vcpkg>"
     },
     "registries": [
       {
         "kind": "git",
         "repository": "https://github.com/dirkjink/vcpkg-registry",
         "baseline": "<commit of this registry>",
         "packages": ["libstacktrail", "libstacktrail-cpp"]
       }
     ]
   }
   ```

   The baselines are full commit hashes. This prints the newest one of this registry:

   ```sh
   git ls-remote https://github.com/dirkjink/vcpkg-registry.git refs/heads/main
   ```

2. Add the port to the `dependencies` in `vcpkg.json`:

   ```json
   {
     "dependencies": ["libstacktrail"]
   }
   ```

3. Link the library in `CMakeLists.txt`:

   ```cmake
   find_package(libstacktrail CONFIG REQUIRED)
   target_link_libraries(app PRIVATE stacktrail::stacktrail)
   ```

   For C++, it is the package `libstacktrail-cpp` and the target `stacktrail::stacktrail-cpp`.

On Windows, choose a triplet for MinGW, because the default is the one for MSVC. With the compiler of MSYS2 in the
`PATH`:

```sh
cmake -B build -G Ninja -DCMAKE_TOOLCHAIN_FILE=<vcpkg>/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-mingw-dynamic -DVCPKG_HOST_TRIPLET=x64-mingw-dynamic
```

The [usage guide of stacktrail](https://dirkjink.github.io/stacktrail/usage/) shows how to print backtraces.

## Update a port

After a release of stacktrail:

1. Set the new version in `ports/<port>/vcpkg.json`, and `SHA512` in `portfile.cmake`. In `libstacktrail-cpp`, set `REF`
   to the new tag, too. This prints the checksum:

   ```sh
   curl -sL https://github.com/dirkjink/stacktrail/archive/v1.0.0.tar.gz | sha512sum
   ```

   If only the port changes and not the library, raise `"port-version"` instead.
2. Commit the ports. The version files name the Git tree of a port, so it has to be committed first.
3. Run `.github/scripts/update-versions.sh` and commit `versions/`.
4. Test with `.github/scripts/test-ports.sh x64-linux`.

Both scripts need `VCPKG_ROOT`. Never change an entry in `versions/` that is on `main`: programs refer to it.

## License

BSD-3-Clause, see [LICENSE](LICENSE). The libraries have [their own license](https://github.com/dirkjink/stacktrail/blob/master/LICENSE).
