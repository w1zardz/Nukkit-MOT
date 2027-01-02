package bench;

import cn.nukkit.event.EventHandler;
import cn.nukkit.event.Listener;
import cn.nukkit.event.server.ServerTickEndEvent;
import cn.nukkit.event.server.ServerTickStartEvent;
import cn.nukkit.plugin.PluginBase;
import cn.nukkit.utils.ZlibThreadLocal;
import java.lang.management.ManagementFactory;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

public final class TickProbe extends PluginBase implements Listener {
    private final byte[][] inputs = new byte[32][32768];
    private final ZlibThreadLocal codec = new ZlibThreadLocal();
    private final int warm = Integer.getInteger("probe.warm", 120);
    private final int count = Integer.getInteger("probe.count", 240);
    private final long[] durations = new long[count];
    private int tick;
    private long cpu, start, pauses, compressed;
    private final com.sun.management.OperatingSystemMXBean os =
            (com.sun.management.OperatingSystemMXBean) ManagementFactory.getOperatingSystemMXBean();
    private long gc() {
        long time = 0;
        for (var bean : ManagementFactory.getGarbageCollectorMXBeans()) time += Math.max(0, bean.getCollectionTime());
        return time;
    }
    @Override public void onEnable() {
        if (!Boolean.getBoolean("probe.local") || !"127.0.0.1".equals(getServer().getIp()))
            throw new IllegalStateException("Disposable loopback benchmark only");
        Random r = new Random(20270102);
        for (byte[] a : inputs) for (int j = 0; j < a.length; j += 32)
            Arrays.fill(a, j, j + 32, (byte) r.nextInt(64));
        getServer().getPluginManager().registerEvents(this, this);
    }
    @EventHandler public void before(ServerTickStartEvent e) throws Exception {
        if (tick == warm) {
            if (Boolean.getBoolean("nukkit.native") && !Boolean.TRUE.equals(Class.forName(
                    "cn.nukkit.utils.nativeaccel.NukkitNative").getMethod("isZlibEnabled").invoke(null)))
                throw new IllegalStateException("Rust zlib unavailable");
            cpu = os.getProcessCpuTime();
            pauses = gc();
            start = System.nanoTime();
        }
        for (byte[] a : inputs) {
            byte[] z = codec.deflate(a, 6);
            if (!Arrays.equals(a, codec.inflate(z, 65536))) throw new AssertionError("round trip");
            if (tick >= warm) compressed += z.length;
        }
    }
    @EventHandler public void after(ServerTickEndEvent e) throws Exception {
        if (tick >= warm && tick < warm + count) durations[tick - warm] = e.getDurationNanos();
        if (++tick != warm + count) return;
        long elapsed = System.nanoTime() - start;
        long used = os.getProcessCpuTime() - cpu;
        StringBuilder b = new StringBuilder();
        b.append(elapsed).append(',').append(used).append(',').append(gc()-pauses).append(',').append(compressed).append('\n');
        for (long ns : durations) b.append(ns).append('\n');
        Files.writeString(Path.of("ticks.csv"), b);
        getServer().shutdown();
    }
}
