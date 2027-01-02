# Reproduce the compression workload

Use a disposable directory with TCP and UDP port 31987 free, JDK 26, Maven, Cargo, a C compiler, Python 3.10+ and /usr/bin/time. The script creates fresh worlds, runs the same probe on both JARs and stops each process. No player client is involved. Use a fixed power mode and idle hardware.

```sh
git clone https://github.com/w1zardz/Rukkit-MOT.git rukkit
mkdir base candidate
git -C rukkit archive c1c5fd6852283aa1ad990daed873eb9bc5369dbc | tar xf - -C base
git -C rukkit archive 4819996743cd817da83d3769215d9ecf93d4543d | tar xf - -C candidate
(cd base && mvn -B -DskipTests package)
(cd candidate && NUKKIT_REQUIRE_NATIVE_BUILD=1 mvn -B -DskipTests package)
python3 rukkit/benchmarks/rukkit/run.py base/target/Nukkit-MOT-SNAPSHOT.jar candidate/target/Nukkit-MOT-SNAPSHOT.jar results
```

A is upstream. B enables the Rust backend. Verify the ABI and active zlib module in each B log. Native zlib uses libdeflate. The test checks round-trip equality, not compressed byte identity. Input is deliberately repetitive and does not represent ordinary gameplay. Other native modules may load as part of B.

Each CSV starts with elapsed nanoseconds, process CPU nanoseconds, GC milliseconds and total compressed bytes. The remaining rows are work nanoseconds for individual ticks. Use median and nearest ranks ceil(0.95N), ceil(0.99N) across all ticks per mode. TPS approximates 239 intervals using elapsed time less the final tick. The M5 run used macOS time -l. The Linux variant uses GNU time -v. Runs vary with concurrent activity, JIT and power management.
