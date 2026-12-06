# NumPy Android wheels

Cane Studios builds Android NumPy wheels for applications embedding CPython. Releases include wheels, SHA-256 checksums, and build provenance. Each wheel retains NumPy's license and third-party notices under its `.dist-info/licenses/` directory.

[Download the wheels and checksums from GitHub Releases](https://github.com/canestudios/numpy-android-wheels/releases).

| CPython | NumPy | Android ABIs | Minimum Android API |
| --- | --- | --- | --- |
| 3.14.10 | 2.4.6 | `arm64-v8a`, `x86_64` | 26 |
| 3.14.10 | 2.5.5 | `arm64-v8a`, `x86_64` | 26 |
| 3.15.2 | 2.5.5 | `arm64-v8a`, `x86_64` | 26 |

`android-wheels-r1` contains the exact four wheels qualified for the UnrealPy 1.1 Android preview. They were built on Ubuntu 24.04 under WSL using the settings below. Later builds receive their own checksums and require qualification before consumers update their pins.

## Build

On Linux x86_64, install `uv`, Java, and Android NDK r27d (`27.3.13750724`) in an Android SDK selected through `ANDROID_HOME`. Use an SDK containing that NDK version only for the build.

```bash
bash build.sh 3.14 arm64_v8a
bash build.sh 3.14 arm64_v8a 2.5.5
bash build.sh 3.15 x86_64
```

The script verifies the NumPy source distribution against [sources.sha256](sources.sha256). It runs cibuildwheel 4.3.5 at Android API 26 with NumPy's fallback BLAS and LAPACK and the Android long-double cross property.

GitHub Actions can build every listed combination on demand. It checks the generated filenames, ELF architecture and 16 KiB load alignment, NumPy headers, and license notices. Consumer qualification covers loading and running the wheel in the target application. GitHub Releases publish the qualified artifacts and checksums. The build jobs produce candidates for review.

## License

The build scripts use the [MIT License](LICENSE). NumPy and its bundled components retain their own [licenses](https://numpy.org/doc/stable/license.html) in the wheels.
