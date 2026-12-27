# vcpkg-registry

<!-- The build badge shows the required check "Build" on main, not the
     workflow: a macOS job that gets no runner fails the workflow, but
     "Build" does not depend on it (build.yml, job "macos"). -->
[![Build](https://img.shields.io/github/check-runs/dirkjink/vcpkg-registry/main?nameFilter=Build&label=Build)](https://github.com/dirkjink/vcpkg-registry/actions/workflows/build.yml?query=branch%3Amain)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/dirkjink/vcpkg-registry/badge)](https://scorecard.dev/viewer/?uri=github.com/dirkjink/vcpkg-registry)

The central [vcpkg registry](https://learn.microsoft.com/vcpkg/concepts/registries) for the C and C++ libraries of
[github.com/dirkjink](https://github.com/dirkjink). A project adds it once and can then install every port below.

## Ports

| Port | Project | Contents | Systems |
| --- | --- | --- | --- |
| `libstacktrail` | [stacktrail](https://github.com/dirkjink/stacktrail) | C library that prints the backtrace of a program with function names, files and lines | Linux, macOS, Windows with MinGW |
| `libstacktrail-cpp` | [stacktrail](https://github.com/dirkjink/stacktrail) | the same for C++17, with the interface of `std::stacktrace`; installs `libstacktrail`, too | Linux, macOS, Windows with MinGW |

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

   `packages` lists the ports that vcpkg takes from this registry; all others come from vcpkg itself. The baselines are
   full commit hashes. This prints the newest one of this registry:

   ```sh
   git ls-remote https://github.com/dirkjink/vcpkg-registry.git refs/heads/main
   ```

2. Add the port to the `dependencies` in `vcpkg.json`, for example:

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

   For C++, it is the package `libstacktrail-cpp` and the target `stacktrail::stacktrail-cpp`. The
   [usage guide of stacktrail](https://dirkjink.github.io/stacktrail/usage/) shows how to print backtraces.

A port for Windows with MinGW needs a triplet for it, because the default is the one for MSVC. With the compiler of MSYS2 in the
`PATH`:

```sh
cmake -B build -G Ninja -DCMAKE_TOOLCHAIN_FILE=<vcpkg>/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-mingw-dynamic -DVCPKG_HOST_TRIPLET=x64-mingw-dynamic
```

## Add a port

1. Create `ports/<port>/` with `vcpkg.json` and `portfile.cmake`.
2. Use the port in `test/`: add it to `vcpkg.json` and `CMakeLists.txt`, with a program that calls the library.
   `.github/scripts/test-ports.sh` names the programs that it runs, and what they have to print.
3. Add the port to the table above, and to `packages` in the example.
4. Go on with step 2 of the next section.

## Update a port

After a release of the library:

1. Set the new version in `ports/<port>/vcpkg.json`, and `SHA512` in `portfile.cmake`. In `libstacktrail-cpp`, set `REF`
   to the new tag, too. This prints the checksum, here for stacktrail:

   ```sh
   curl -sL https://github.com/dirkjink/stacktrail/archive/v1.0.0.tar.gz | sha512sum
   ```

   If only the port changes and not the library, raise `"port-version"` instead.
2. Commit the ports. The version files name the Git tree of a port, so it has to be committed first.
3. Run `.github/scripts/update-versions.sh` and commit `versions/`.
4. Test with `.github/scripts/test-ports.sh x64-linux`.

Both scripts need `VCPKG_ROOT`. Never change an entry in `versions/` that is on `main`: programs refer to it.

## License

BSD-3-Clause, see [LICENSE](LICENSE). It applies to this repository; each library has a license of its own, which
its port names.
