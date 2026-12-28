# vcpkg-registry

<!-- The build badge shows the required check "Build" on main, not the
     workflow: a macOS job that gets no runner fails the workflow, but
     "Build" does not depend on it (build.yml, job "macos"). -->
[![Build](https://img.shields.io/github/check-runs/dirkjink/vcpkg-registry/main?nameFilter=Build&label=Build)](https://github.com/dirkjink/vcpkg-registry/actions/workflows/build.yml?query=branch%3Amain)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/dirkjink/vcpkg-registry/badge)](https://scorecard.dev/viewer/?uri=github.com/dirkjink/vcpkg-registry)

The central [vcpkg registry](https://learn.microsoft.com/vcpkg/concepts/registries) for the C and C++ libraries of
[github.com/dirkjink](https://github.com/dirkjink). A project adds it once and can then install every port below.

## Ports

<!-- ports:begin, written by .github/scripts/generate-docs.py --readme -->

| Port | Version | Contents | Systems |
| --- | --- | --- | --- |
| [`libstacktrail`](https://dirkjink.github.io/vcpkg-registry/ports/libstacktrail/) | 1.1.0 | C library that produces symbolic backtraces, a modernized fork of libbacktrace | Linux, macOS, Windows with MinGW |
| [`libstacktrail-cpp`](https://dirkjink.github.io/vcpkg-registry/ports/libstacktrail-cpp/) | 0.2.0 | C++17 library with the interface of std::stacktrace, built on libstacktrail | Linux, macOS, Windows with MinGW |

<!-- ports:end -->

## Use the ports

The [documentation](https://dirkjink.github.io/vcpkg-registry/) has the `vcpkg-configuration.json` to copy, with the
newest commits as baselines, and a page for each port with an example. In short:

1. Copy [the configuration](https://dirkjink.github.io/vcpkg-registry/#set-up-the-registry) into your project.
2. Add the port to the `dependencies` in `vcpkg.json`, for example `"libstacktrail"`.
3. Link the library in `CMakeLists.txt`, as the page of the port shows.

### Windows with MinGW

A port for Windows with MinGW needs a triplet for it, because the default is the one for MSVC. With the compiler of
MSYS2 in the `PATH`:

```sh
cmake -B build -G Ninja -DCMAKE_TOOLCHAIN_FILE=<vcpkg>/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-mingw-dynamic -DVCPKG_HOST_TRIPLET=x64-mingw-dynamic
```

## Add a port

1. Create `ports/<port>/` with `vcpkg.json` and `portfile.cmake`. The documentation shows the fields `description`,
   `homepage`, `documentation`, `license` and `supports`.
2. Create `test/<port>/` with a small project that uses the port: `CMakeLists.txt`, `main.c` or `main.cpp` with the
   program `app`, and `expected.txt` with what it prints. It is also the example in the documentation.
3. Go on with step 2 of the next section.

## Update a port

After a release of the library:

1. Set the new version in `ports/<port>/vcpkg.json`, and `SHA512` in `portfile.cmake`. In the ports of
   stacktrail, set `REF` to the new tag, too: a release has a number of its own, which is not that of the libraries.
   This prints the checksum, here for stacktrail:

   ```sh
   curl -sL https://github.com/dirkjink/stacktrail/archive/v1.2.0.tar.gz | sha512sum
   ```

   If only the port changes and not the library, raise `"port-version"` instead.
2. Commit the ports. The version files name the Git tree of a port, so it has to be committed first.
3. Run `.github/scripts/update-versions.sh` and commit `versions/`.
4. Run `.github/scripts/generate-docs.py --readme`, which updates the table above, and commit `README.md`.
5. Test with `.github/scripts/test-ports.sh x64-linux`.

The scripts in steps 3 and 5 need `VCPKG_ROOT`. To see the documentation, run `.github/scripts/generate-docs.py` and
`zensical serve`. Never change an entry in `versions/` that is on `main`: programs refer to it.

## License

BSD-3-Clause, see [LICENSE](LICENSE). It applies to this repository; each library has a license of its own, which
its port names.
