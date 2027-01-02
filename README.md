<p align="center">
  <img src="docs/rukkit/banner.svg" width="100%" alt="Rukkit-MOT · Bedrock server with optional Rust acceleration">
</p>

<p align="center">
  <a href="https://github.com/w1zardz/Rukkit-MOT/actions/workflows/maven.yml"><img alt="Java and Rust CI" src="https://github.com/w1zardz/Rukkit-MOT/actions/workflows/maven.yml/badge.svg?branch=master"></a>
  <a href="https://github.com/MemoriesOfTime/Nukkit-MOT"><img alt="Upstream Nukkit-MOT" src="https://img.shields.io/badge/Upstream-Nukkit--MOT-247a77?style=flat-square"></a>
  <a href="#quick-start"><img alt="JDK 26" src="https://img.shields.io/badge/Build-JDK%2026-344560?style=flat-square"></a>
  <a href="docs/native-rust-acceleration.md"><img alt="Rust FFM ABI 16" src="https://img.shields.io/badge/Rust%20FFM-ABI%2016-c75431?style=flat-square"></a>
  <a href="LICENSE"><img alt="LGPL 3.0" src="https://img.shields.io/badge/License-LGPL%203.0-526682?style=flat-square"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a>　·　<a href="#performance">Performance</a>　·　<a href="docs/native-rust-acceleration.md">Native modules</a>　·　<a href="#ru">По-русски</a>
</p>

**Rukkit-MOT** is a Minecraft Bedrock server built on [Nukkit-MOT](https://github.com/MemoriesOfTime/Nukkit-MOT). Java still runs the server, loads your plugins and owns the world. An optional Rust library handles selected operations through the Java Foreign Function & Memory API.

| Java server | Native library | Control |
| :--- | :--- | :--- |
| Upstream Bedrock protocols, plugin API and gameplay | Compression, chunk data, NBT and selected simulation kernels | One JVM flag to enable Rust. Restart without it for Java |

## Quick start

Build on the same OS and CPU architecture as the server. Use **JDK 26**, Maven, stable Rust with edition 2024 support and a C compiler. On macOS, install the Xcode Command Line Tools first.

```sh
git clone https://github.com/w1zardz/Rukkit-MOT.git
cd Rukkit-MOT
NUKKIT_REQUIRE_NATIVE_BUILD=1 mvn -B clean package -DskipTests
mkdir -p run
cp target/Nukkit-MOT-SNAPSHOT.jar run/server.jar
cd run
java --enable-native-access=ALL-UNNAMED -Dnukkit.native=true -jar server.jar
```

Look for **`NukkitNative (Rust FFM) loaded: ABI=16`** and the active modules in the startup log. For a Java-only launch, use `java -jar server.jar` in the same directory. The artifact keeps the upstream filename.

> [!NOTE]
> Native acceleration is experimental and off by default. If the library cannot load, the server can fall back to Java. Verify the banner before comparing runs. Keep encryption enabled in both modes.

## Performance

### 2.21× faster median tick in the compression test

**54.7% less time per tick** while compressing and decoding 1 MiB of synthetic data. Both servers held 20 TPS. The Rust path produced **1.7% more compressed bytes**. No player capacity or whole-server speedup was measured.

| Apple M5 · 24 GB | Nukkit-MOT | Rukkit-MOT |
| :--- | ---: | ---: |
| Tick p50 · ms | 12.10 | **5.48** |
| Tick p95 · ms | 14.46 | **8.96** |
| Tick p99 · ms | 16.47 | **11.27** |
| TPS · capped at 20 | 20.00 | **20.00** |
| Process CPU · % of one core | 26.10 | **13.62** |
| Peak RSS · MiB | 838.39 | **675.45** |
| GC time · ms per run | 2.00 | **2.00** |
| Compressed bytes per tick | 61,884.00 | **62,911.00** |

<details>
<summary><strong>Method, revisions and raw results</strong></summary>

[Upstream c1c5fd685](https://github.com/MemoriesOfTime/Nukkit-MOT/commit/c1c5fd6852283aa1ad990daed873eb9bc5369dbc) vs [Rukkit 481999674](https://github.com/w1zardz/Rukkit-MOT/commit/4819996743cd817da83d3769215d9ecf93d4543d). macOS 27.3 arm64, OpenJDK 26.0.2, G1, 512–1536 MiB heap. Six fresh JVMs in A–B–B–A–A–B order. Each ran 120 warm-up ticks and 240 measured ticks in a fresh flat world with seed 1, no players and one identical plugin.

TickProbe calls the server’s ZlibThreadLocal with 32 deterministic 32 KiB buffers at level 6 every tick and checks every decoded byte. ServerTickEndEvent measures work before sleep. Tick percentiles pool 720 observations per version. Other rows use the median of three runs. RSS covers the entire process. CPU and GC cover the timed window. Timing jitter can put observed TPS slightly above 20. This is a small sample on a shared laptop.

[Per-run results](benchmarks/rukkit/m5/runs.txt) · [Raw ticks](benchmarks/rukkit/m5) · [Reproduce](benchmarks/rukkit/README.md)

</details>

### Intel Core Ultra 9 185H · WSL2

The same plugin workload on Linux x86-64 under Windows, OpenJDK 25.0.5.1. Native ABI 16 loaded with AVX2. Same upstream JAR and engine revisions as the M5 test. Rukkit was rebuilt for Linux. Each machine has its own baseline.

| Compression workload | Nukkit-MOT | Rukkit-MOT |
| :--- | ---: | ---: |
| Tick p50 · ms | 9.88 | **6.75** |
| Tick p95 · ms | 12.11 | **7.88** |
| Tick p99 · ms | 13.54 | **9.54** |
| TPS · capped at 20 | 20.01 | **20.00** |
| Process CPU · % of one core | 20.58 | **13.55** |
| Peak RSS · MiB | 656.41 | **662.57** |
| GC time · ms per run | 2.00 | **3.00** |
| Compressed bytes per tick | 61,884.00 | **62,911.00** |

[Six runs](benchmarks/rukkit/ultra9/runs.txt) · [Raw ticks](benchmarks/rukkit/ultra9)

One upstream run recorded 18.14 TPS and one native run recorded 18.12 TPS. Both are included. Lower work time per tick does not guarantee a stable wall-clock tick rate. The cause of the delay is unknown.

## Compatibility

The latest supported Bedrock version is 1.26.70 (see [GameVersion](src/main/java/cn/nukkit/GameVersion.java)). A supported protocol does not imply a live client test.

- **Plugins** · The upstream class loader and Java API remain in place. Test your plugin set before switching a live world.
- **Platforms** · Native packaging targets macOS and Linux on arm64 and x86-64. Measured on macOS arm64 and Linux x86-64 under WSL2.
- **World generation** · Current upstream terrain, biome selection, Nether and cave generation take precedence over older native integrations.
- **Networking** · Native inbound parsing and crypto require separate opt-ins. Java encryption remains available. No claims about network throughput or player capacity follow from the codec test.

<a id="ru"></a>

## По-русски

**Rukkit-MOT** поддерживает Bedrock до версии 1.26.70 включительно. Это форк Nukkit-MOT с дополнительными вычислениями на Rust. Мир, плагины и игровой цикл остаются на Java. Встроенная библиотека ускоряет отдельные операции, включая сжатие и обработку данных чанков.

1. Соберите сервер по [инструкции выше](#quick-start) на той же платформе, где будете его запускать.
2. Добавьте перед `-jar` параметры `--enable-native-access=ALL-UNNAMED -Dnukkit.native=true`.
3. Проверьте строку `NukkitNative (Rust FFM) loaded` и список активных модулей. Для возврата к Java запустите тот же JAR без этих параметров.

На Apple M5 при сжатии и распаковке 1 МиБ за тик медиана времени тика снизилась с **12.10 до 5.48 мс**. Обе версии удерживали 20 TPS. В тесте нет игроков, поэтому прирост допустимого онлайна неизвестен.

На Core Ultra 9 под WSL2 медиана изменилась с **9.88 до 6.75 мс**. В одном запуске Nukkit-MOT зафиксировали 18,14 TPS, в одном запуске Rukkit-MOT — 18,12 TPS. Все прогоны вошли в отчёт.

## Upstream sync

[Sync Nukkit-MOT](https://github.com/w1zardz/Rukkit-MOT/actions/workflows/upstream-sync.yml) checks upstream master every six hours. Conflicts, workflow changes or failed tests stop publication. A separate runner verifies the tested tree before pushing. Measurements above stay pinned to the tested revisions.

## Lineage

Rukkit-MOT is maintained independently by [w1zardz](https://github.com/w1zardz). The server is based on [MemoriesOfTime/Nukkit-MOT](https://github.com/MemoriesOfTime/Nukkit-MOT) and the original [Nukkit](https://github.com/Nukkit/Nukkit) project. The Rust integration builds on [proposal #1406](https://github.com/MemoriesOfTime/Nukkit-MOT/pull/1406).

[LGPL-3.0](LICENSE) · [Contributors](https://github.com/w1zardz/Rukkit-MOT/graphs/contributors) · [Native source](native/nukkit-native) · [Benchmark source](benchmarks/rukkit)
