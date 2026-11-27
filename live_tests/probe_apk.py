import os, subprocess, sys

LIVE = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port\work\live_test"
APKTOOL = r"C:\Users\HP Omnibook X Flip\AppData\Roaming\npm\apktool.jar"
APK = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port\raw_apks\Samsung_Modes_and_Routines\base.apk"

JAVA = r"""import com.android.tools.smali.dexlib2.dexbacked.DexBackedDexFile;
import com.android.tools.smali.dexlib2.iface.*;
import com.android.tools.smali.dexlib2.iface.instruction.*;
import com.android.tools.smali.dexlib2.iface.reference.*;
import java.io.*;
import java.util.*;
import java.util.zip.*;

public class DexProbe {
    public static void main(String[] args) throws Exception {
        try (ZipFile zf = new ZipFile(args[0])) {
            Enumeration<? extends ZipEntry> en = zf.entries();
            List<ZipEntry> dexes = new ArrayList<>();
            while (en.hasMoreElements()) {
                ZipEntry ze = en.nextElement();
                String n = ze.getName();
                if (n.startsWith("classes") && n.endsWith(".dex") && !n.contains("/")) dexes.add(ze);
            }
            dexes.sort(Comparator.comparing(ZipEntry::getName));
            for (ZipEntry ze : dexes) {
                String n = ze.getName();
                byte[] bytes;
                try (InputStream is = zf.getInputStream(ze)) { bytes = is.readAllBytes(); }
                DexBackedDexFile dex = new DexBackedDexFile(bytes, 0);
                for (Object obj : (Iterable<?>) dex.classSection) {
                    ClassDef cd = (ClassDef) obj;
                    List<Method> ms = new ArrayList<>();
                    for (Object mo : cd.getDirectMethods()) ms.add((Method) mo);
                    for (Object mo : cd.getVirtualMethods()) ms.add((Method) mo);
                    for (Method m : ms) {
                        MethodImplementation impl = m.getImplementation();
                        if (impl == null) continue;
                        for (Object io : impl.getInstructions()) {
                            Instruction ins = (Instruction) io;
                            if (ins instanceof ReferenceInstruction) {
                                Reference ref = ((ReferenceInstruction) ins).getReference();
                                if (ref instanceof MethodReference) {
                                    MethodReference mr = (MethodReference) ref;
                                    if (mr.getName().equals("startForeground")) {
                                        System.out.println("SF | " + n + " | " + cd.getType() + "->" + m.getName() + " | calls " + mr.getDefiningClass() + "->" + mr.getName() + mr.getParameterTypes());
                                    }
                                } else if (ref.getClass().getSimpleName().contains("String")) {
                                    String s = ref.toString();
                                    if (s.contains("IUsageStatsWatcher") || s.contains("SEM_TYPE_LID") || s.contains("SemOnSwitchEvent") || s.contains("AbstractProxyReflection") || s.contains("registerUsageStatsWatcher") || s.contains("com.samsung.android.") || s.contains("android.hardware.")) {
                                        if (s.length() < 140) System.out.println("STR | " + n + " | " + cd.getType() + "->" + m.getName() + " | " + s);
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
"""

jp = os.path.join(LIVE, "DexProbe.java")
with open(jp, "wb") as f:
    f.write(JAVA.encode("ascii"))

subprocess.check_call(["javac", "-cp", APKTOOL, jp])
r = subprocess.run(["java", "-Xmx1024M", "-cp", f"{LIVE};{APKTOOL}", "DexProbe", APK], capture_output=True, text=True)
with open(os.path.join(LIVE, "dex_probe_out.txt"), "w", encoding="utf-8") as f:
    f.write(r.stdout + r.stderr)
for line in r.stdout.splitlines():
    if line.startswith("SF"):
        print(line)
print("Total lines written:", len(r.stdout.splitlines()), "rc=", r.returncode)
if r.returncode != 0:
    print(r.stderr)
