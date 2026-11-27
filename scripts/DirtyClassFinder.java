import com.android.tools.smali.dexlib2.dexbacked.DexBackedDexFile;
import com.android.tools.smali.dexlib2.iface.ClassDef;
import com.android.tools.smali.dexlib2.iface.Method;
import com.android.tools.smali.dexlib2.iface.MethodImplementation;
import com.android.tools.smali.dexlib2.iface.instruction.Instruction;
import com.android.tools.smali.dexlib2.iface.instruction.ReferenceInstruction;
import com.android.tools.smali.dexlib2.iface.reference.FieldReference;
import com.android.tools.smali.dexlib2.iface.reference.MethodReference;
import com.android.tools.smali.dexlib2.iface.reference.Reference;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;

public class DirtyClassFinder {
    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("Usage: DirtyClassFinder <apkPath> <targetsFile>");
            System.exit(1);
        }
        String apkPath = args[0];
        Set<String> targetMethods = new HashSet<>();
        Set<String> condMethods = new HashSet<>();
        Set<String> targetFields = new HashSet<>();
        for (String line : Files.readAllLines(Paths.get(args[1]))) {
            line = line.trim();
            if (line.startsWith("M:")) targetMethods.add(line.substring(2));
            else if (line.startsWith("C:")) condMethods.add(line.substring(2));
            else if (line.startsWith("F:")) targetFields.add(line.substring(2));
        }

        try (ZipFile zf = new ZipFile(apkPath)) {
            Enumeration<? extends ZipEntry> en = zf.entries();
            List<ZipEntry> dexEntries = new ArrayList<>();
            while (en.hasMoreElements()) {
                ZipEntry ze = en.nextElement();
                String n = ze.getName();
                if (n.startsWith("classes") && n.endsWith(".dex") && !n.contains("/")) {
                    dexEntries.add(ze);
                }
            }
            dexEntries.sort(Comparator.comparing(ZipEntry::getName));

            StringBuilder sb = new StringBuilder();
            for (ZipEntry ze : dexEntries) {
                byte[] bytes;
                try (InputStream is = zf.getInputStream(ze)) {
                    bytes = is.readAllBytes();
                }
                DexBackedDexFile dex = new DexBackedDexFile(bytes, 0);
                for (Object obj : (Iterable<?>) dex.classSection) {
                    ClassDef cd = (ClassDef) obj;
                    if (isClassDirty(cd, targetMethods, condMethods, targetFields)) {
                        sb.append(ze.getName()).append('|').append(cd.getType()).append('\n');
                    }
                }
            }
            System.out.print(sb.toString());
        }
    }

    private static boolean hasSamRefOrConst(ClassDef cd) {
        List<Method> ms = new ArrayList<>();
        for (Object mo : cd.getDirectMethods()) ms.add((Method) mo);
        for (Object mo : cd.getVirtualMethods()) ms.add((Method) mo);
        for (Method m : ms) {
            MethodImplementation impl = m.getImplementation();
            if (impl == null) continue;
            for (Object io : impl.getInstructions()) {
                Instruction ins = (Instruction) io;
                if (ins instanceof ReferenceInstruction) {
                    String s = ((ReferenceInstruction) ins).getReference().toString();
                    if (s.contains("Sem") || s.contains("Lcom/samsung/") || s.contains("Lcom/sec/")
                            || s.contains("launcher.settings") || s.contains("sec_location")
                            || s.contains("semcustomdump") || s.contains("semeventdelegator")
                            || s.contains("sem_statusbar") || s.contains("desktopmode")
                            || s.contains("sem_wifi") || s.contains("refresh_rate_mode")
                            || s.contains("SEC_BATTERY_EVENT") || s.contains("ZenRule")
                            || s.contains("getUserBadgedIcon")
                            || s.contains("provider.routines.v3")
                            || s.contains("p_preload.condition.provider")) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    private static boolean isClassDirty(ClassDef cd, Set<String> targetMethods, Set<String> condMethods, Set<String> targetFields) {
        boolean hasCondHit = false;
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
                        StringBuilder p = new StringBuilder();
                        p.append(mr.getDefiningClass()).append("->").append(mr.getName()).append('(');
                        for (Object pt : mr.getParameterTypes()) p.append(pt.toString());
                        p.append(')').append(mr.getReturnType());
                        String msig = p.toString();
                        if (targetMethods.contains(msig)) return true;
                        if (condMethods.contains(msig)) hasCondHit = true;
                    } else if (ref instanceof FieldReference) {
                        FieldReference fr = (FieldReference) ref;
                        String sig = fr.getDefiningClass() + "->" + fr.getName() + ":" + fr.getType();
                        if (targetFields.contains(sig)) return true;
                    }
                }
            }
        }
        return hasCondHit && hasSamRefOrConst(cd);
    }
}
