"""macOS or Linux, JDK 25+. python3 run.py upstream.jar fork.jar output-directory"""
import hashlib, json, math, os, pathlib, re, statistics, subprocess, sys, tempfile
P = pathlib.Path
root = P(__file__).resolve().parent
a, b, out = (P(x).resolve() for x in sys.argv[1:])
out.mkdir(exist_ok=False)
classes = out / "classes"
classes.mkdir()
subprocess.run(["javac","-proc:none","-cp",a,"-d",classes,root/"TickProbe.java"],check=True)
(classes/"plugin.yml").write_text("name: TickProbe\nversion: 1.0.0\nmain: bench.TickProbe\napi: ['1.0.0']\n")
plugin = out/"probe.jar"
subprocess.run(["jar","cf",plugin,"-C",classes,"."],check=True)
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
print("JAR sha256",digest(a),digest(b),digest(plugin),flush=True)
for i, mode in enumerate(os.getenv("PROBE_SEQUENCE","ABBAAB")):
    dest = out / (str(i)+mode)
    dest.mkdir()
    (dest/"plugins").mkdir()
    (dest/"plugins/TickProbe.jar").write_bytes(plugin.read_bytes())
    (dest/"server.properties").write_text("""server-ip=127.0.0.1
server-port=31987
server-ipv6-port=-1
server-ipv6=::1
encryption=on
language=eng
enable-query=off
enable-rcon=off
level-name=bench
level-type=flat
level-seed=1
view-distance=4
auto-save=off
spawn-mobs=off
spawn-animals=off
auto-report=off
""")
    (dest/"nukkit-mot.yml").write_text("""network-settings:
  nethernet:
    enabled: false
debug-settings:
  ansi-title: false
  bstats-metrics: false
  automatic-bug-report: false
  update-notifications: false
performance-settings:
  enable-spark: false
custom-block-settings:
  auto-download-vanilla-palette: false
world-settings:
  nether: false
  end: false
""")
    cmd = ["/usr/bin/time","-l" if sys.platform=="darwin" else "-v","java","-Xms512m","-Xmx1536m","-XX:+UseG1GC",
           "--enable-native-access=ALL-UNNAMED","-Dprobe.local=true","-Duser.home="+str(dest),
           "-Dnukkit.native="+str(mode=="B").lower(),"-jar",str(a if mode=="A" else b)]
    with (dest/"log").open("w") as log:
        subprocess.run(cmd,cwd=dest,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
                       timeout=65,check=True,env={k:os.environ[k] for k in ("JAVA_HOME","PATH") if k in os.environ}|{"HOME":str(dest),"LANG":"en_US.UTF-8"})
    log = (dest/"log").read_text()
    assert not re.search(r'ERROR|FATAL|AssertionError',log), dest
    rss = int(re.search(r'(\d+)\s+maximum resident set size',log)[1]) if sys.platform=='darwin' else 1024*int(re.search(r'Maximum resident set size \(kbytes\):\s+(\d+)',log)[1])
    meta,*lines = (dest/"ticks.csv").read_text().splitlines()
    elapsed,cpu,gc,z = map(int,meta.split(","))
    xs = sorted(int(t)/1e6 for t in lines)
    assert len(xs)==240 and xs[0]>0 and z>0
    print(dest.name, *[round(x,3) for x in (statistics.median(xs),xs[227],xs[237],
          239e9/(elapsed-int(lines[-1])),100*cpu/elapsed,rss/1048576,gc,z/240)],flush=True)
