# Native backend · ABI 16

[Back to Rukkit-MOT](../README.md) · [Feature selection](../src/main/java/cn/nukkit/utils/nativeaccel/NukkitNative.java) · [FFM bindings](../src/main/java22/cn/nukkit/utils/nativeaccel/NukkitNativeFfm.java) · [Rust crate](../native/nukkit-native)

The JDK 22+ Maven profile compiles the library for the build host. Use JDK 26, Maven, a C toolchain and stable Rust with edition 2024 support. Set `NUKKIT_REQUIRE_NATIVE_BUILD=1` to fail the build if the native artifact is missing. The JAR includes the library for that OS and architecture. Build again on the target platform when moving between macOS and Linux.

## Check startup

Run with `--enable-native-access=ALL-UNNAMED -Dnukkit.native=true` before `-jar`. Look for `NukkitNative (Rust FFM) loaded: ABI=16` followed by the active modules. An inactive backend uses Java. Restart without the master flag for the Java path. Keep transport encryption enabled in either mode.

| System property | Behavior with native mode enabled |
|---|---|
| `nukkit.native.zlib` | Compression and decompression, with Java fallback outside supported bounds |
| `nukkit.native.chunk` | Selected storage and palette operations |
| `nukkit.native.sim` | Supported simulation and collision queries |
| `nukkit.native.nbt`, `nukkit.native.voxel` | Selected binary tag and shape operations |
| `nukkit.native.inbound`, `nukkit.native.network` | Off by default. Experimental packet paths require protocol-specific testing |
| `nukkit.native.crypto` | Off by default. Requires explicit opt-in and both x86 AES-NI and SHA-NI. Java handles encryption otherwise |
| `nukkit.native.astar`, `nukkit.native.worldgen` | Off by default. The updated upstream biome, terrain, Nether and cave generators retain their Java entry points |

A reported capability means the library exposes a kernel. Individual calls can still fall back. Check both the startup banner and the workload before drawing performance conclusions.

## Local verification

```sh
cargo test --release --locked --manifest-path native/nukkit-native/Cargo.toml --target-dir target/nukkit-native-build
NUKKIT_REQUIRE_NATIVE_BUILD=1 mvn -B test \
  -Dtest='NukkitNativeAccelTest,PacketBatcherTest,PlayerAuthInput*Test,*BaseInventory*Test,*Hopper*Test,*BlockStateSnapshot*Test' \
  -Dnukkit.native.testArgs='--enable-native-access=ALL-UNNAMED -Dnukkit.native=true'
```

Derived from [the public FFM proposal](https://github.com/MemoriesOfTime/Nukkit-MOT/pull/1406). Its historical measurements and generator coverage do not describe this revision.
