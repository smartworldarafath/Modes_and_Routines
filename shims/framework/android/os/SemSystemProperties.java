package android.os;

import java.lang.reflect.Method;
import java.util.HashMap;

public class SemSystemProperties {
    private static final HashMap<String, String> OVERRIDES = new HashMap<String, String>();
    private static Method sGetMethod;

    static {
        OVERRIDES.put("ro.build.version.oneui", "80500");
        OVERRIDES.put("ro.build.version.sep", "170500");
        OVERRIDES.put("ro.build.version.sem", "3602");
        OVERRIDES.put("ro.product.manufacturer", "samsung");
        OVERRIDES.put("ro.product.brand", "samsung");
        OVERRIDES.put("ro.product.model", "SM-S911B");
        OVERRIDES.put("ro.product.device", "dm1q");
        OVERRIDES.put("ro.product.name", "dm1qxxx");
        OVERRIDES.put("ro.build.characteristics", "phone");
        OVERRIDES.put("ro.csc.country_code", "UAE");
        OVERRIDES.put("ro.csc.countryiso_code", "AE");
        OVERRIDES.put("ro.csc.sales_code", "XSG");
        OVERRIDES.put("ro.omc.multi_csc", "OXM");
        OVERRIDES.put("persist.sys.setupwizard.sep_ver", "170500");
        OVERRIDES.put("ro.boot.warranty_bit", "0");
        OVERRIDES.put("ro.warranty_bit", "0");
        try {
            Class<?> sp = Class.forName("android.os.SystemProperties");
            sGetMethod = sp.getMethod("get", String.class, String.class);
        } catch (Throwable ignored) {}
    }

    public SemSystemProperties() {}

    public static String get(String key) {
        return get(key, "");
    }

    public static String get(String key, String def) {
        if (key == null) return def != null ? def : "";
        String ov = OVERRIDES.get(key);
        if (ov != null) return ov;
        if (sGetMethod != null) {
            try {
                Object r = sGetMethod.invoke(null, key, def != null ? def : "");
                if (r instanceof String) return (String) r;
            } catch (Throwable ignored) {}
        }
        return def != null ? def : "";
    }

    public static boolean getBoolean(String key, boolean def) {
        String v = get(key, "");
        if (v.isEmpty()) return def;
        return "1".equals(v) || "true".equalsIgnoreCase(v) || "y".equalsIgnoreCase(v) || "yes".equalsIgnoreCase(v);
    }

    public static int getInt(String key, int def) {
        String v = get(key, "");
        if (v.isEmpty()) return def;
        try {
            return Integer.decode(v.trim());
        } catch (Throwable t) {
            return def;
        }
    }

    public static long getLong(String key, long def) {
        String v = get(key, "");
        if (v.isEmpty()) return def;
        try {
            return Long.decode(v.trim());
        } catch (Throwable t) {
            return def;
        }
    }

    public static String getCountryCode() { return "UAE"; }
    public static String getCountryIso() { return "AE"; }
    public static String getSalesCode() { return "XSG"; }
    public static String getDeviceSerialNumber() { return "00000000000"; }
    public static void set(String key, String val) {
        if (key != null && val != null) OVERRIDES.put(key, val);
    }
}
