import hashlib
import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict

BASE = r"C:\Users\HP Omnibook X Flip\.gemini\antigravity\scratch\samsung-apps-port"
WORK = os.path.join(BASE, "work")
SHIM_SRC = os.path.join(WORK, "shim_src")
SHIM_CLS = os.path.join(WORK, "shim_classes")
SHIM_INNER_SRC = os.path.join(WORK, "shim_inner_src")
SHIM_INNER_CLS = os.path.join(WORK, "shim_inner_classes")
SHIM_SMALI = os.path.join(WORK, "shim_smali")

ANDROID_JAR = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platforms\android-36\android.jar")
D8_BAT = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\d8.bat")
FLOATING_XML = os.path.join(BASE, "framework", "floating_feature.xml")

PRIM_TO_JAVA = {
    "V": "void",
    "Z": "boolean",
    "B": "byte",
    "S": "short",
    "C": "char",
    "I": "int",
    "J": "long",
    "F": "float",
    "D": "double",
}

JAVA_KEYWORDS = {
    "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class",
    "const", "continue", "default", "do", "double", "else", "enum", "extends", "final",
    "finally", "float", "for", "goto", "if", "implements", "import", "instanceof", "int",
    "interface", "long", "native", "new", "package", "private", "protected", "public",
    "return", "short", "static", "strictfp", "super", "switch", "synchronized", "this",
    "throw", "throws", "transient", "try", "void", "volatile", "while", "true", "false", "null",
}


def load_aosp_classes():
    classes = set()
    with zipfile.ZipFile(ANDROID_JAR, "r") as zf:
        for n in zf.namelist():
            if n.endswith(".class"):
                classes.add("L" + n[:-6] + ";")
    return classes


def parse_proto(proto):
    """Parse DEX proto '(ILjava/lang/String;)Z' -> ([param_descs], ret_desc)."""
    assert proto.startswith("(")
    idx = 1
    params = []
    while proto[idx] != ")":
        start = idx
        while proto[idx] == "[":
            idx += 1
        if proto[idx] == "L":
            end = proto.index(";", idx) + 1
            params.append(proto[start:end])
            idx = end
        else:
            params.append(proto[start:idx + 1])
            idx += 1
    ret = proto[idx + 1:]
    return params, ret


def desc_to_java(desc, valid_types):
    """Convert DEX type descriptor to Java source type name. Falls back to Object for unknown hidden types."""
    arr = 0
    while desc.startswith("["):
        arr += 1
        desc = desc[1:]
    if desc in PRIM_TO_JAVA:
        base = PRIM_TO_JAVA[desc]
    elif desc.startswith("L") and desc.endswith(";"):
        if desc in valid_types:
            base = desc[1:-1].replace("/", ".").replace("$", ".")
        else:
            base = "java.lang.Object"
    else:
        base = "java.lang.Object"
    return base + ("[]" * arr)


def default_return_expr(desc, valid_types):
    if desc == "V":
        return ""
    if desc == "Z":
        return "return false;"
    if desc in ("B", "S", "C", "I", "J", "F", "D"):
        return "return 0;"
    if desc == "Ljava/lang/String;":
        return 'return "";'
    if desc == "Ljava/lang/CharSequence;":
        return 'return "";'
    if desc == "Ljava/util/List;":
        return "return new java.util.ArrayList();"
    if desc == "Ljava/util/ArrayList;":
        return "return new java.util.ArrayList();"
    if desc == "Ljava/util/Set;":
        return "return new java.util.HashSet();"
    if desc == "Ljava/util/Map;":
        return "return new java.util.HashMap();"
    if desc.startswith("["):
        inner = desc[1:]
        if inner in PRIM_TO_JAVA:
            return f"return new {PRIM_TO_JAVA[inner]}[0];"
        if inner.startswith("L") and inner in valid_types:
            jt = desc_to_java(inner, valid_types)
            return f"return new {jt}[0];"
        return "return null;"
    return "return null;"


def default_field_expr(desc, valid_types):
    if desc == "Z":
        return "false"
    if desc in ("B", "S", "C", "I", "J", "F", "D"):
        return "0"
    if desc == "Ljava/lang/String;":
        return '""'
    return "null"


def load_floating_features():
    feats = {}
    if os.path.exists(FLOATING_XML):
        tree = ET.parse(FLOATING_XML)
        root = tree.getroot()
        for child in root:
            if child.tag and child.text is not None:
                feats[child.tag.strip()] = child.text.strip()
    return feats


def java_escape(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "")


def write_rich_floating_feature(out_dir, feats):
    pkg_dir = os.path.join(out_dir, "com", "samsung", "android", "feature")
    os.makedirs(pkg_dir, exist_ok=True)
    # Chunk static init into helper methods so javac never hits 64KB method limit
    items = sorted(feats.items())
    chunks = [items[i:i + 80] for i in range(0, len(items), 80)]
    init_calls = "\n".join(f"        init{idx}();" for idx in range(len(chunks)))
    init_methods = []
    for idx, ch in enumerate(chunks):
        lines = [f"    private static void init{idx}() {{"]
        for k, v in ch:
            lines.append(f'        MAP.put("{java_escape(k)}", "{java_escape(v)}");')
        lines.append("    }")
        init_methods.append("\n".join(lines))

    code = f"""package com.samsung.android.feature;

import java.util.HashMap;

public class SemFloatingFeature implements IFloatingFeature {{
    private static final SemFloatingFeature INSTANCE = new SemFloatingFeature();
    private static final HashMap<String, String> MAP = new HashMap<String, String>();

    static {{
{init_calls}
    }}

{chr(10).join(init_methods)}

    public SemFloatingFeature() {{}}

    public static SemFloatingFeature getInstance() {{
        return INSTANCE;
    }}

    public boolean getBoolean(String tag) {{
        return getBoolean(tag, false);
    }}

    public boolean getBoolean(String tag, boolean defaultValue) {{
        String v = MAP.get(tag);
        if (v == null) return defaultValue;
        return "TRUE".equalsIgnoreCase(v) || "1".equals(v);
    }}

    public int getInt(String tag) {{
        return getInt(tag, 0);
    }}

    public int getInt(String tag, int defaultValue) {{
        String v = MAP.get(tag);
        if (v == null || v.isEmpty()) return defaultValue;
        try {{
            return Integer.parseInt(v.trim());
        }} catch (Exception e) {{
            return defaultValue;
        }}
    }}

    public String getString(String tag) {{
        return getString(tag, "");
    }}

    public String getString(String tag, String defaultValue) {{
        String v = MAP.get(tag);
        return v != null ? v : defaultValue;
    }}

    public boolean getEnableStatus(String tag) {{
        return getBoolean(tag, false);
    }}

    public boolean getEnableStatus(String tag, boolean defaultValue) {{
        return getBoolean(tag, defaultValue);
    }}

    public int getInteger(String tag) {{
        return getInt(tag, 0);
    }}

    public int getInteger(String tag, int defaultValue) {{
        return getInt(tag, defaultValue);
    }}
}}
"""
    with open(os.path.join(pkg_dir, "SemFloatingFeature.java"), "w", encoding="utf-8") as f:
        f.write(code)

    # Also write IFloatingFeature interface & legacy FloatingFeature
    with open(os.path.join(pkg_dir, "IFloatingFeature.java"), "w", encoding="utf-8") as f:
        f.write("""package com.samsung.android.feature;

public interface IFloatingFeature {
    boolean getBoolean(String tag);
    boolean getBoolean(String tag, boolean defaultValue);
    int getInt(String tag);
    int getInt(String tag, int defaultValue);
    String getString(String tag);
    String getString(String tag, String defaultValue);
}
""")

    with open(os.path.join(pkg_dir, "FloatingFeature.java"), "w", encoding="utf-8") as f:
        f.write("""package com.samsung.android.feature;

public class FloatingFeature {
    private static final FloatingFeature INSTANCE = new FloatingFeature();
    public FloatingFeature() {}
    public static FloatingFeature getInstance() { return INSTANCE; }
    public boolean getEnableStatus(String tag) { return SemFloatingFeature.getInstance().getBoolean(tag, false); }
    public boolean getEnableStatus(String tag, boolean def) { return SemFloatingFeature.getInstance().getBoolean(tag, def); }
    public boolean getBoolean(String tag) { return SemFloatingFeature.getInstance().getBoolean(tag, false); }
    public boolean getBoolean(String tag, boolean def) { return SemFloatingFeature.getInstance().getBoolean(tag, def); }
    public int getInteger(String tag) { return SemFloatingFeature.getInstance().getInt(tag, 0); }
    public int getInteger(String tag, int def) { return SemFloatingFeature.getInstance().getInt(tag, def); }
    public int getInt(String tag) { return SemFloatingFeature.getInstance().getInt(tag, 0); }
    public int getInt(String tag, int def) { return SemFloatingFeature.getInstance().getInt(tag, def); }
    public String getString(String tag) { return SemFloatingFeature.getInstance().getString(tag, ""); }
    public String getString(String tag, String def) { return SemFloatingFeature.getInstance().getString(tag, def); }
}
""")


def write_rich_system_props(out_dir):
    pkg_dir = os.path.join(out_dir, "android", "os")
    os.makedirs(pkg_dir, exist_ok=True)
    code = """package android.os;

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
"""
    with open(os.path.join(pkg_dir, "SemSystemProperties.java"), "w", encoding="utf-8") as f:
        f.write(code)


def write_rich_semlog(out_dir):
    pkg_dir = os.path.join(out_dir, "com", "samsung", "android", "util")
    os.makedirs(pkg_dir, exist_ok=True)
    code = """package com.samsung.android.util;

import android.util.Log;

public final class SemLog {
    public SemLog() {}
    public static int v(String tag, String msg) { return Log.v(tag, msg != null ? msg : ""); }
    public static int v(String tag, String msg, Throwable tr) { return Log.v(tag, msg != null ? msg : "", tr); }
    public static int d(String tag, String msg) { return Log.d(tag, msg != null ? msg : ""); }
    public static int d(String tag, String msg, Throwable tr) { return Log.d(tag, msg != null ? msg : "", tr); }
    public static int i(String tag, String msg) { return Log.i(tag, msg != null ? msg : ""); }
    public static int i(String tag, String msg, Throwable tr) { return Log.i(tag, msg != null ? msg : "", tr); }
    public static int w(String tag, String msg) { return Log.w(tag, msg != null ? msg : ""); }
    public static int w(String tag, String msg, Throwable tr) { return Log.w(tag, msg != null ? msg : "", tr); }
    public static int w(String tag, Throwable tr) { return Log.w(tag, tr); }
    public static int e(String tag, String msg) { return Log.e(tag, msg != null ? msg : ""); }
    public static int e(String tag, String msg, Throwable tr) { return Log.e(tag, msg != null ? msg : "", tr); }
    public static int wtf(String tag, String msg) { return Log.wtf(tag, msg != null ? msg : ""); }
    public static int wtf(String tag, String msg, Throwable tr) { return Log.wtf(tag, msg != null ? msg : "", tr); }
    public static int wtf(String tag, Throwable tr) { return Log.wtf(tag, tr); }
    public static int secV(String tag, String msg) { return v(tag, msg); }
    public static int secV(String tag, String msg, Throwable tr) { return v(tag, msg, tr); }
    public static int secD(String tag, String msg) { return d(tag, msg); }
    public static int secD(String tag, String msg, Throwable tr) { return d(tag, msg, tr); }
    public static int secI(String tag, String msg) { return i(tag, msg); }
    public static int secI(String tag, String msg, Throwable tr) { return i(tag, msg, tr); }
    public static int secW(String tag, String msg) { return w(tag, msg); }
    public static int secW(String tag, String msg, Throwable tr) { return w(tag, msg, tr); }
    public static int secE(String tag, String msg) { return e(tag, msg); }
    public static int secE(String tag, String msg, Throwable tr) { return e(tag, msg, tr); }
    public static int secWtf(String tag, String msg) { return wtf(tag, msg); }
    public static int secWtf(String tag, String msg, Throwable tr) { return wtf(tag, msg, tr); }
    public static String getStackTraceString(Throwable tr) { return Log.getStackTraceString(tr); }
    public static boolean isLoggable(String tag, int level) { return Log.isLoggable(tag, level); }
    public static boolean isProductDev() { return false; }
}
"""
    with open(os.path.join(pkg_dir, "SemLog.java"), "w", encoding="utf-8") as f:
        f.write(code)


def write_rich_csc_carrier(out_dir):
    pkg_dir = os.path.join(out_dir, "com", "samsung", "android", "feature")
    os.makedirs(pkg_dir, exist_ok=True)
    for cname in ("SemCscFeature", "SemCarrierFeature"):
        code = f"""package com.samsung.android.feature;

public class {cname} {{
    private static final {cname} INSTANCE = new {cname}();
    public {cname}() {{}}
    public static {cname} getInstance() {{ return INSTANCE; }}
    public boolean getBoolean(String tag) {{ return false; }}
    public boolean getBoolean(String tag, boolean def) {{ return def; }}
    public boolean getBoolean(int slot, String tag) {{ return false; }}
    public boolean getBoolean(int slot, String tag, boolean def) {{ return def; }}
    public boolean getBoolean(int slot, String tag, boolean def, boolean check) {{ return def; }}
    public int getInt(String tag) {{ return 0; }}
    public int getInt(String tag, int def) {{ return def; }}
    public int getInt(int slot, String tag) {{ return 0; }}
    public int getInt(int slot, String tag, int def) {{ return def; }}
    public int getInt(int slot, String tag, int def, boolean check) {{ return def; }}
    public int getInteger(String tag) {{ return 0; }}
    public int getInteger(String tag, int def) {{ return def; }}
    public int getInteger(int slot, String tag) {{ return 0; }}
    public int getInteger(int slot, String tag, int def) {{ return def; }}
    public String getString(String tag) {{ return ""; }}
    public String getString(String tag, String def) {{ return def != null ? def : ""; }}
    public String getString(int slot, String tag) {{ return ""; }}
    public String getString(int slot, String tag, String def) {{ return def != null ? def : ""; }}
    public String getString(int slot, String tag, String def, boolean check) {{ return def != null ? def : ""; }}
    public boolean getEnableStatus(String tag) {{ return false; }}
    public boolean getEnableStatus(String tag, boolean def) {{ return def; }}
    public boolean isFeatureEnabled(String tag) {{ return false; }}
}}
"""
        with open(os.path.join(pkg_dir, f"{cname}.java"), "w", encoding="utf-8") as f:
            f.write(code)


def write_rich_blur_info(out_dir):
    pkg_dir = os.path.join(out_dir, "android", "view")
    os.makedirs(pkg_dir, exist_ok=True)
    code = """package android.view;

import android.graphics.Bitmap;
import android.os.Parcel;
import android.os.Parcelable;

public class SemBlurInfo implements Parcelable {
    public static final int BLUR_MODE_WINDOW = 0;
    public static final int BLUR_MODE_CANVAS = 1;
    public static final int BLUR_MODE_WINDOW_CAPTURED = 2;
    public static final int BLUR_UI_LOW_ULTRA_THICK_LIGHT = 100;
    public static final int BLUR_UI_LOW_THICK_LIGHT = 101;
    public static final int BLUR_UI_LOW_REGULAR_LIGHT = 102;
    public static final int BLUR_UI_LOW_THIN_LIGHT = 103;
    public static final int BLUR_UI_LOW_ULTRA_THIN_LIGHT = 104;
    public static final int BLUR_UI_MEDIUM_LIGHT = 105;
    public static final int BLUR_UI_HIGH_LIGHT = 106;
    public static final int BLUR_UI_LOW_ULTRA_THICK_DARK = 115;
    public static final int BLUR_UI_LOW_THICK_DARK = 116;
    public static final int BLUR_UI_LOW_REGULAR_DARK = 117;
    public static final int BLUR_UI_LOW_THIN_DARK = 118;
    public static final int BLUR_UI_LOW_ULTRA_THIN_DARK = 119;
    public static final int BLUR_UI_MEDIUM_DARK = 120;
    public static final int BLUR_UI_HIGH_DARK = 121;
    public static final int COLOR_CURVE_PRESET_DIM_BACKGROUND_LIGHT = 11;
    public static final int COLOR_CURVE_PRESET_DIM_BACKGROUND_DARK = 14;
    public static final int COLOR_CURVE_PRESET_SPATIAL_BACKGROUND_LIGHT = 10;
    public static final int COLOR_CURVE_PRESET_SPATIAL_BACKGROUND_DARK = 13;
    public static final int COLOR_CURVE_PRESET_POPUP_BACKGROUND_LIGHT = 12;
    public static final int COLOR_CURVE_PRESET_POPUP_BACKGROUND_DARK = 15;

    private int mBlurMode;
    private int mBlurRadius;
    private int mBackgroundColor;
    private float mBackgroundCornerRadiusTL;
    private float mBackgroundCornerRadiusTR;
    private float mBackgroundCornerRadiusBL;
    private float mBackgroundCornerRadiusBR;
    private Bitmap mCapturedBitmap;

    public SemBlurInfo() {}
    public SemBlurInfo(int mode, int radius, int color, float tl, float tr, float bl, float br, Bitmap bmp) {
        mBlurMode = mode; mBlurRadius = radius; mBackgroundColor = color;
        mBackgroundCornerRadiusTL = tl; mBackgroundCornerRadiusTR = tr;
        mBackgroundCornerRadiusBL = bl; mBackgroundCornerRadiusBR = br;
        mCapturedBitmap = bmp;
    }

    public int getBlurMode() { return mBlurMode; }
    public int getBlurRadius() { return mBlurRadius; }
    public int getBackgroundBlurColor() { return mBackgroundColor; }
    public float getBackgroundBlurCornerRadiusTL() { return mBackgroundCornerRadiusTL; }
    public float getBackgroundBlurCornerRadiusTR() { return mBackgroundCornerRadiusTR; }
    public float getBackgroundBlurCornerRadiusBL() { return mBackgroundCornerRadiusBL; }
    public float getBackgroundBlurCornerRadiusBR() { return mBackgroundCornerRadiusBR; }
    public Bitmap getCapturedBitmap() { return mCapturedBitmap; }
    public int describeContents() { return 0; }
    public void writeToParcel(Parcel dest, int flags) {}

    public static final Parcelable.Creator<SemBlurInfo> CREATOR = new Parcelable.Creator<SemBlurInfo>() {
        public SemBlurInfo createFromParcel(Parcel in) { return new SemBlurInfo(); }
        public SemBlurInfo[] newArray(int size) { return new SemBlurInfo[size]; }
    };

    public static class Builder {
        private int mMode;
        private int mRadius;
        private int mColor;
        private float mTL, mTR, mBL, mBR;
        private Bitmap mBmp;

        public Builder() {}
        public Builder(int blurMode) { mMode = blurMode; }
        public Builder setRadius(int radius) { mRadius = radius; return this; }
        public Builder setBackgroundColor(int color) { mColor = color; return this; }
        public Builder setBackgroundCornerRadius(float radius) { mTL = mTR = mBL = mBR = radius; return this; }
        public Builder setBackgroundCornerRadius(float tl, float tr, float bl, float br) { mTL = tl; mTR = tr; mBL = bl; mBR = br; return this; }
        public Builder setBitmap(Bitmap bmp) { mBmp = bmp; return this; }
        public Builder setColorCurvePreset(int preset) { return this; }
        public Builder setColorCurve(float a, float b, float c, float d, float e, float f) { return this; }
        public Builder setHidden(boolean hidden) { return this; }
        public SemBlurInfo build() { return new SemBlurInfo(mMode, mRadius, mColor, mTL, mTR, mBL, mBR, mBmp); }
    }
}
"""
    with open(os.path.join(pkg_dir, "SemBlurInfo.java"), "w", encoding="utf-8") as f:
        f.write(code)


def write_sound_volume_handlers(pkg_dir):
    handler_code = r"""package port.samsung;

import android.app.NotificationManager;
import android.content.Context;
import android.media.AudioDeviceInfo;
import android.media.AudioManager;
import android.os.Build;
import android.util.Log;
import com.samsung.android.sdk.routines.v3.data.ActionResult;
import com.samsung.android.sdk.routines.v3.data.ActionValidity;
import com.samsung.android.sdk.routines.v3.data.ParameterValues;
import com.samsung.android.sdk.routines.v3.data.SupportStatus;

public class SoundVolumeActionHandler implements v20.c {
    private static final String TAG = "SoundVolumeActionHandler";
    private final String mDefaultTag;

    public SoundVolumeActionHandler() {
        this.mDefaultTag = "as_volume";
    }

    public SoundVolumeActionHandler(String tag) {
        this.mDefaultTag = tag != null ? tag : "as_volume";
    }

    private String resolveTag(String tag) {
        return (tag != null && !tag.isEmpty()) ? tag : mDefaultTag;
    }

    private static float getStreamPct(AudioManager am, int stream) {
        try {
            int max = Math.max(1, am.getStreamMaxVolume(stream));
            int cur = am.getStreamVolume(stream);
            return (float) Math.round(cur * 100.0f / max);
        } catch (Throwable t) {
            return 50.0f;
        }
    }

    private static void setStreamPct(AudioManager am, int stream, float pct) {
        try {
            int max = Math.max(1, am.getStreamMaxVolume(stream));
            int target = Math.max(0, Math.min(max, Math.round(pct * max / 100.0f)));
            if (pct > 0.0f && target == 0) target = 1;
            am.setStreamVolume(stream, target, 0);
        } catch (Throwable t) {
            Log.w(TAG, "setStreamPct stream=" + stream + " failed: " + t);
        }
    }

    private static String pickActiveMusicKey(AudioManager am, ParameterValues pv) {
        try {
            if (Build.VERSION.SDK_INT >= 23 && am != null) {
                AudioDeviceInfo[] devs = am.getDevices(AudioManager.GET_DEVICES_OUTPUTS);
                boolean hasBt = false;
                boolean hasUsbOrWired = false;
                if (devs != null) {
                    for (AudioDeviceInfo d : devs) {
                        if (d == null) continue;
                        int type = d.getType();
                        if (type == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP
                                || type == 26 /* TYPE_BLE_HEADSET */
                                || type == 27 /* TYPE_BLE_SPEAKER */) {
                            hasBt = true;
                        } else if (type == AudioDeviceInfo.TYPE_USB_DEVICE
                                || type == AudioDeviceInfo.TYPE_USB_HEADSET
                                || type == AudioDeviceInfo.TYPE_WIRED_HEADSET
                                || type == AudioDeviceInfo.TYPE_WIRED_HEADPHONES) {
                            hasUsbOrWired = true;
                        }
                    }
                }
                if (hasBt && pv.getNumber("volume_level_STREAM_MUSIC_BLUETOOTH", null) != null) {
                    return "volume_level_STREAM_MUSIC_BLUETOOTH";
                }
                if (hasUsbOrWired && pv.getNumber("volume_level_STREAM_MUSIC_USB_HEADSET", null) != null) {
                    return "volume_level_STREAM_MUSIC_USB_HEADSET";
                }
            }
        } catch (Throwable ignored) {}
        return "volume_level_STREAM_MUSIC_SPEAKER";
    }

    private static String getStr(Context ctx, String name, String fallback) {
        try {
            int id = ctx.getResources().getIdentifier(name, "string", ctx.getPackageName());
            if (id != 0) return ctx.getString(id);
        } catch (Throwable ignored) {}
        return fallback;
    }

    @Override
    public com.samsung.android.sdk.routines.v3.data.f a(int code, long id, Context ctx, String tag) {
        return null;
    }

    @Override
    public void b(Context ctx, String tag, ParameterValues pv, long id, v20.b cb) {
        if (cb != null) {
            cb.a(new com.samsung.android.sdk.routines.v3.data.c(ActionValidity.Validity.VALID));
        }
    }

    @Override
    public SupportStatus e(Context ctx, String tag) {
        return SupportStatus.SUPPORTED;
    }

    @Override
    public void d(Context ctx, String tag, ParameterValues pv, long id, v20.b cb) {
        ParameterValues cur = ParameterValues.newInstance();
        try {
            Context c = RoutinesCompat.resolveContext(ctx);
            AudioManager am = c != null ? (AudioManager) c.getSystemService(Context.AUDIO_SERVICE) : null;
            if (am != null) {
                String t = resolveTag(tag);
                if ("as_media_volume".equals(t)) {
                    float pct = getStreamPct(am, AudioManager.STREAM_MUSIC);
                    cur.put("volume_level_STREAM_MUSIC_SPEAKER", Float.valueOf(pct));
                    cur.put("volume_level_STREAM_MUSIC_BLUETOOTH", Float.valueOf(pct));
                    cur.put("volume_level_STREAM_MUSIC_USB_HEADSET", Float.valueOf(pct));
                } else {
                    int mode = am.getRingerMode();
                    cur.put("as_sound_mode", Float.valueOf((float) mode));
                    cur.put("volume_level_STREAM_RING", Float.valueOf(getStreamPct(am, AudioManager.STREAM_RING)));
                    cur.put("volume_level_STREAM_NOTIFICATION", Float.valueOf(getStreamPct(am, AudioManager.STREAM_NOTIFICATION)));
                    cur.put("volume_level_STREAM_SYSTEM", Float.valueOf(getStreamPct(am, AudioManager.STREAM_SYSTEM)));
                    if (pv != null) {
                        Boolean dnc = pv.getBoolean("as_do_not_change_volume", Boolean.FALSE);
                        cur.put("as_do_not_change_volume", dnc != null ? dnc : Boolean.FALSE);
                    }
                }
            }
        } catch (Throwable t) {
            Log.w(TAG, "getCurrentParameterValues failed: " + t);
        }
        if (cb != null) cb.a(cur);
    }

    @Override
    public void g(Context ctx, String tag, ParameterValues pv, long id, v20.a cb) {
        apply(ctx, tag, pv, cb);
    }

    @Override
    public void c(Context ctx, String tag, ParameterValues pv, long id, v20.a cb) {
        apply(ctx, tag, pv, cb);
    }

    private void apply(Context ctx, String tag, ParameterValues pv, v20.a cb) {
        ActionResult.ResultCode rc = ActionResult.ResultCode.SUCCESS;
        try {
            Context c = RoutinesCompat.resolveContext(ctx);
            AudioManager am = c != null ? (AudioManager) c.getSystemService(Context.AUDIO_SERVICE) : null;
            if (am == null || pv == null) {
                rc = ActionResult.ResultCode.FAIL_INVALID_PARAMETER;
            } else {
                String t = resolveTag(tag);
                if ("as_media_volume".equals(t)) {
                    String key = pickActiveMusicKey(am, pv);
                    Float pct = pv.getNumber(key, null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_SPEAKER", null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_BLUETOOTH", null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_USB_HEADSET", null);
                    if (pct != null && pct >= 0.0f) {
                        setStreamPct(am, AudioManager.STREAM_MUSIC, pct);
                    }
                } else {
                    Float modeObj = pv.getNumber("as_sound_mode", Float.valueOf(-1.0f));
                    int mode = modeObj != null ? Math.round(modeObj) : -1;
                    Boolean dnc = pv.getBoolean("as_do_not_change_volume", Boolean.FALSE);
                    boolean doNotChangeVol = Boolean.TRUE.equals(dnc);

                    if (mode == AudioManager.RINGER_MODE_SILENT
                            || mode == AudioManager.RINGER_MODE_VIBRATE
                            || mode == AudioManager.RINGER_MODE_NORMAL) {
                        if (mode == AudioManager.RINGER_MODE_SILENT && Build.VERSION.SDK_INT >= 23) {
                            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
                            if (nm != null && !nm.isNotificationPolicyAccessGranted()) {
                                Log.w(TAG, "DND policy access not granted; trying setRingerMode(SILENT)");
                            }
                        }
                        am.setRingerMode(mode);
                    }

                    if (!doNotChangeVol && (mode == AudioManager.RINGER_MODE_NORMAL || mode < 0)) {
                        Float ring = pv.getNumber("volume_level_STREAM_RING", null);
                        Float notif = pv.getNumber("volume_level_STREAM_NOTIFICATION", null);
                        Float sys = pv.getNumber("volume_level_STREAM_SYSTEM", null);
                        // Apply system/notification before ring so zeroed secondary streams
                        // cannot drop Vivo's AudioService back into vibrate and wipe ring volume.
                        if (sys != null && sys >= 0.0f) setStreamPct(am, AudioManager.STREAM_SYSTEM, sys);
                        if (notif != null && notif >= 0.0f) setStreamPct(am, AudioManager.STREAM_NOTIFICATION, notif);
                        if (mode == AudioManager.RINGER_MODE_NORMAL && am.getRingerMode() != AudioManager.RINGER_MODE_NORMAL) {
                            try { am.setRingerMode(AudioManager.RINGER_MODE_NORMAL); } catch (Throwable ignored) {}
                        }
                        if (ring != null && ring >= 0.0f) setStreamPct(am, AudioManager.STREAM_RING, ring);
                        if (mode == AudioManager.RINGER_MODE_NORMAL && am.getRingerMode() != AudioManager.RINGER_MODE_NORMAL) {
                            try { am.setRingerMode(AudioManager.RINGER_MODE_NORMAL); } catch (Throwable ignored) {}
                        }
                    }
                }
            }
        } catch (Throwable t) {
            Log.e(TAG, "apply failed: " + t, t);
            rc = ActionResult.ResultCode.FAIL_NOT_AVAILABLE;
        }
        if (cb != null) {
            cb.a(new com.samsung.android.sdk.routines.v3.data.a(rc, null));
        }
    }

    @Override
    public void i(Context ctx, String tag, ParameterValues pv, long id, v20.b cb) {
        if (cb == null) return;
        String label = "";
        try {
            String t = resolveTag(tag);
            if (pv != null) {
                if ("as_media_volume".equals(t)) {
                    Float pct = pv.getNumber("volume_level_STREAM_MUSIC_SPEAKER", null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_BLUETOOTH", null);
                    if (pct == null) pct = pv.getNumber("volume_level_STREAM_MUSIC_USB_HEADSET", null);
                    if (pct != null && pct >= 0.0f) {
                        label = Math.round(pct) + "%";
                    }
                } else {
                    Float modeObj = pv.getNumber("as_sound_mode", Float.valueOf(-1.0f));
                    int mode = modeObj != null ? Math.round(modeObj) : -1;
                    Boolean dnc = pv.getBoolean("as_do_not_change_volume", Boolean.FALSE);
                    if (mode == AudioManager.RINGER_MODE_SILENT) {
                        label = getStr(ctx, "volume_control_check_button_mute", "Mute");
                    } else if (mode == AudioManager.RINGER_MODE_VIBRATE) {
                        label = getStr(ctx, "volume_control_check_button_vibrate", "Vibrate");
                    } else if (mode == AudioManager.RINGER_MODE_NORMAL) {
                        label = getStr(ctx, "volume_control_check_button_sound", "Sound");
                        if (!Boolean.TRUE.equals(dnc)) {
                            Float ring = pv.getNumber("volume_level_STREAM_RING", null);
                            if (ring != null && ring >= 0.0f) {
                                label = label + " (" + getStr(ctx, "volume_control_row_item_name_ringtone", "Ringtone") + " " + Math.round(ring) + "%)";
                            }
                        }
                    }
                }
            }
        } catch (Throwable ignored) {}
        cb.a(label);
    }
}
"""
    with open(os.path.join(pkg_dir, "SoundVolumeActionHandler.java"), "w", encoding="utf-8") as f:
        f.write(handler_code)

    sound_act_code = r"""package port.samsung;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.media.AudioManager;
import android.os.Bundle;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.LinearLayout;
import android.widget.RadioButton;
import android.widget.RadioGroup;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;
import com.samsung.android.sdk.routines.v3.data.ParameterValues;

public class SoundModeVolumeActivity extends Activity {
    private int dp(int v) {
        return Math.round(TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, getResources().getDisplayMetrics()));
    }

    private static int curPct(Context ctx, AudioManager am, int stream, String sysKey, int fallbackPct) {
        try {
            if (am == null) return fallbackPct;
            int max = Math.max(1, am.getStreamMaxVolume(stream));
            int cur = am.getStreamVolume(stream);
            if (cur > 0 && am.getRingerMode() == AudioManager.RINGER_MODE_NORMAL) {
                return Math.round(cur * 100.0f / max);
            }
            if (sysKey != null) {
                int saved = android.provider.Settings.System.getInt(ctx.getContentResolver(), sysKey, -1);
                if (saved > 0 && saved <= max) {
                    return Math.round(saved * 100.0f / max);
                }
            }
            if (cur > 0) return Math.round(cur * 100.0f / max);
        } catch (Throwable ignored) {}
        return fallbackPct;
    }

    private SeekBar addSliderRow(LinearLayout parent, String label, int initialPct, int textColor, int subColor) {
        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams hp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        hp.topMargin = dp(12);
        header.setLayoutParams(hp);

        TextView tvName = new TextView(this);
        tvName.setText(label);
        tvName.setTextSize(14);
        tvName.setTextColor(textColor);
        LinearLayout.LayoutParams np = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f);
        header.addView(tvName, np);

        final TextView tvVal = new TextView(this);
        tvVal.setText(initialPct + "%");
        tvVal.setTextSize(14);
        tvVal.setTextColor(subColor);
        header.addView(tvVal);
        parent.addView(header);

        SeekBar sb = new SeekBar(this);
        sb.setMax(100);
        sb.setProgress(Math.max(0, Math.min(100, initialPct)));
        sb.setContentDescription(label + " volume slider");
        sb.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                tvVal.setText(progress + "%");
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        sp.topMargin = dp(4);
        parent.addView(sb, sp);
        return sb;
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);

        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;
        int cardBg = dark ? Color.parseColor("#252528") : Color.parseColor("#FCFCFF");
        int textColor = dark ? Color.parseColor("#F5F5F7") : Color.parseColor("#111115");
        int subColor = dark ? Color.parseColor("#A5A5AE") : Color.parseColor("#5F6368");
        int accent = Color.parseColor("#387AFF");

        String raw = getIntent().getStringExtra("parameterValues");
        if (raw == null || raw.isEmpty()) raw = getIntent().getStringExtra("intent_params");
        ParameterValues pv = (raw != null && !raw.isEmpty())
                ? ParameterValues.fromJsonString(raw) : ParameterValues.newInstance();
        if (pv == null) pv = ParameterValues.newInstance();

        AudioManager am = (AudioManager) getSystemService(Context.AUDIO_SERVICE);
        int initMode = Math.round(pv.getNumber("as_sound_mode", Float.valueOf((float) (am != null ? am.getRingerMode() : 2))));
        if (initMode < 0 || initMode > 2) initMode = 2;
        boolean initDnc = Boolean.TRUE.equals(pv.getBoolean("as_do_not_change_volume", Boolean.FALSE));
        Float sRing = pv.getNumber("volume_level_STREAM_RING", null);
        Float sNotif = pv.getNumber("volume_level_STREAM_NOTIFICATION", null);
        Float sSys = pv.getNumber("volume_level_STREAM_SYSTEM", null);
        int initRing = sRing != null ? Math.round(sRing) : curPct(this, am, AudioManager.STREAM_RING, "volume_ring", 70);
        int initNotif = sNotif != null ? Math.round(sNotif) : curPct(this, am, AudioManager.STREAM_NOTIFICATION, "volume_notification", 70);
        int initSys = sSys != null ? Math.round(sSys) : curPct(this, am, AudioManager.STREAM_SYSTEM, "volume_system", 50);

        LinearLayout outer = new LinearLayout(this);
        outer.setOrientation(LinearLayout.VERTICAL);
        outer.setGravity(Gravity.CENTER);
        outer.setPadding(dp(20), dp(24), dp(20), dp(24));

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(20), dp(20), dp(20), dp(16));
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(cardBg);
        gd.setCornerRadius(dp(24));
        card.setBackground(gd);

        TextView title = new TextView(this);
        title.setText("Sound mode and volume");
        title.setTextSize(20);
        title.setTextColor(textColor);
        title.getPaint().setFakeBoldText(true);
        card.addView(title);

        final RadioGroup rg = new RadioGroup(this);
        rg.setOrientation(RadioGroup.HORIZONTAL);
        LinearLayout.LayoutParams rgp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        rgp.topMargin = dp(14);
        rg.setLayoutParams(rgp);

        final RadioButton rbSound = new RadioButton(this);
        rbSound.setId(2);
        rbSound.setText("Sound");
        rbSound.setTextColor(textColor);
        final RadioButton rbVib = new RadioButton(this);
        rbVib.setId(1);
        rbVib.setText("Vibrate");
        rbVib.setTextColor(textColor);
        final RadioButton rbMute = new RadioButton(this);
        rbMute.setId(0);
        rbMute.setText("Mute");
        rbMute.setTextColor(textColor);

        for (RadioButton rb : new RadioButton[]{rbSound, rbVib, rbMute}) {
            LinearLayout.LayoutParams rbp = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f);
            rg.addView(rb, rbp);
        }
        rg.check(initMode);
        card.addView(rg);

        final CheckBox cbDnc = new CheckBox(this);
        cbDnc.setText("Don't change volume");
        cbDnc.setTextColor(subColor);
        cbDnc.setChecked(initDnc);
        LinearLayout.LayoutParams cbp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        cbp.topMargin = dp(10);
        card.addView(cbDnc, cbp);

        final LinearLayout slidersBox = new LinearLayout(this);
        slidersBox.setOrientation(LinearLayout.VERTICAL);
        final SeekBar sbRing = addSliderRow(slidersBox, "Ringtone", initRing, textColor, subColor);
        final SeekBar sbNotif = addSliderRow(slidersBox, "Notifications", initNotif, textColor, subColor);
        final SeekBar sbSys = addSliderRow(slidersBox, "System", initSys, textColor, subColor);
        card.addView(slidersBox);

        Runnable syncUi = new Runnable() {
            @Override public void run() {
                boolean isSound = rg.getCheckedRadioButtonId() == 2;
                boolean enableSliders = isSound && !cbDnc.isChecked();
                cbDnc.setEnabled(isSound);
                sbRing.setEnabled(enableSliders);
                sbNotif.setEnabled(enableSliders);
                sbSys.setEnabled(enableSliders);
                slidersBox.setAlpha(enableSliders ? 1.0f : 0.4f);
            }
        };
        syncUi.run();
        rg.setOnCheckedChangeListener(new RadioGroup.OnCheckedChangeListener() {
            @Override public void onCheckedChanged(RadioGroup group, int checkedId) { syncUi.run(); }
        });
        cbDnc.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { syncUi.run(); }
        });

        LinearLayout btns = new LinearLayout(this);
        btns.setOrientation(LinearLayout.HORIZONTAL);
        btns.setGravity(Gravity.END);
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        bp.topMargin = dp(18);
        btns.setLayoutParams(bp);

        Button btnCancel = new Button(this, null, android.R.attr.borderlessButtonStyle);
        btnCancel.setText("Cancel");
        btnCancel.setTextColor(subColor);
        btnCancel.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                setResult(RESULT_CANCELED);
                finish();
            }
        });
        btns.addView(btnCancel);

        Button btnDone = new Button(this, null, android.R.attr.borderlessButtonStyle);
        btnDone.setText("Done");
        btnDone.setTextColor(accent);
        btnDone.getPaint().setFakeBoldText(true);
        btnDone.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                int selMode = rg.getCheckedRadioButtonId();
                if (selMode < 0 || selMode > 2) selMode = 2;
                ParameterValues out = ParameterValues.newInstance();
                out.put("as_sound_mode", Float.valueOf((float) selMode));
                out.put("as_do_not_change_volume", Boolean.valueOf(cbDnc.isChecked()));
                out.put("volume_level_STREAM_RING", Float.valueOf((float) sbRing.getProgress()));
                out.put("volume_level_STREAM_NOTIFICATION", Float.valueOf((float) sbNotif.getProgress()));
                out.put("volume_level_STREAM_SYSTEM", Float.valueOf((float) sbSys.getProgress()));
                String json = out.toJsonString();
                Intent res = new Intent();
                res.putExtra("parameterValues", json);
                res.putExtra("intent_params", json);
                setResult(RESULT_OK, res);
                finish();
            }
        });
        btns.addView(btnDone);
        card.addView(btns);

        ScrollView sv = new ScrollView(this);
        sv.addView(card, new LinearLayout.LayoutParams(dp(340), LinearLayout.LayoutParams.WRAP_CONTENT));
        outer.addView(sv, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT));
        setContentView(outer);
    }
}
"""
    with open(os.path.join(pkg_dir, "SoundModeVolumeActivity.java"), "w", encoding="utf-8") as f:
        f.write(sound_act_code)

    media_act_code = r"""package port.samsung;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.media.AudioManager;
import android.os.Bundle;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;
import com.samsung.android.sdk.routines.v3.data.ParameterValues;

public class MediaVolumeActivity extends Activity {
    private int dp(int v) {
        return Math.round(TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, getResources().getDisplayMetrics()));
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);

        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;
        int cardBg = dark ? Color.parseColor("#252528") : Color.parseColor("#FCFCFF");
        int textColor = dark ? Color.parseColor("#F5F5F7") : Color.parseColor("#111115");
        int subColor = dark ? Color.parseColor("#A5A5AE") : Color.parseColor("#5F6368");
        int accent = Color.parseColor("#387AFF");

        String raw = getIntent().getStringExtra("parameterValues");
        if (raw == null || raw.isEmpty()) raw = getIntent().getStringExtra("intent_params");
        ParameterValues pv = (raw != null && !raw.isEmpty())
                ? ParameterValues.fromJsonString(raw) : ParameterValues.newInstance();
        if (pv == null) pv = ParameterValues.newInstance();

        AudioManager am = (AudioManager) getSystemService(Context.AUDIO_SERVICE);
        int cur = 50;
        if (am != null) {
            int max = Math.max(1, am.getStreamMaxVolume(AudioManager.STREAM_MUSIC));
            cur = Math.round(am.getStreamVolume(AudioManager.STREAM_MUSIC) * 100.0f / max);
        }
        Float initObj = pv.getNumber("volume_level_STREAM_MUSIC_SPEAKER", null);
        if (initObj == null) initObj = pv.getNumber("volume_level_STREAM_MUSIC_BLUETOOTH", null);
        if (initObj == null) initObj = pv.getNumber("volume_level_STREAM_MUSIC_USB_HEADSET", null);
        int initPct = initObj != null ? Math.round(initObj) : cur;
        initPct = Math.max(0, Math.min(100, initPct));

        LinearLayout outer = new LinearLayout(this);
        outer.setOrientation(LinearLayout.VERTICAL);
        outer.setGravity(Gravity.CENTER);
        outer.setPadding(dp(20), dp(24), dp(20), dp(24));

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(20), dp(20), dp(20), dp(16));
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(cardBg);
        gd.setCornerRadius(dp(24));
        card.setBackground(gd);

        TextView title = new TextView(this);
        title.setText("Media volume");
        title.setTextSize(20);
        title.setTextColor(textColor);
        title.getPaint().setFakeBoldText(true);
        card.addView(title);

        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams hp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        hp.topMargin = dp(16);
        header.setLayoutParams(hp);

        TextView tvMedia = new TextView(this);
        tvMedia.setText("Media");
        tvMedia.setTextSize(15);
        tvMedia.setTextColor(textColor);
        header.addView(tvMedia, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.0f));

        final TextView tvPct = new TextView(this);
        tvPct.setText(initPct + "%");
        tvPct.setTextSize(15);
        tvPct.setTextColor(accent);
        tvPct.getPaint().setFakeBoldText(true);
        header.addView(tvPct);
        card.addView(header);

        final SeekBar sb = new SeekBar(this);
        sb.setMax(100);
        sb.setProgress(initPct);
        sb.setContentDescription("Media volume slider");
        sb.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                tvPct.setText(progress + "%");
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        sp.topMargin = dp(8);
        card.addView(sb, sp);

        LinearLayout btns = new LinearLayout(this);
        btns.setOrientation(LinearLayout.HORIZONTAL);
        btns.setGravity(Gravity.END);
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        bp.topMargin = dp(18);
        btns.setLayoutParams(bp);

        Button btnCancel = new Button(this, null, android.R.attr.borderlessButtonStyle);
        btnCancel.setText("Cancel");
        btnCancel.setTextColor(subColor);
        btnCancel.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                setResult(RESULT_CANCELED);
                finish();
            }
        });
        btns.addView(btnCancel);

        Button btnDone = new Button(this, null, android.R.attr.borderlessButtonStyle);
        btnDone.setText("Done");
        btnDone.setTextColor(accent);
        btnDone.getPaint().setFakeBoldText(true);
        btnDone.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                float p = (float) sb.getProgress();
                ParameterValues out = ParameterValues.newInstance();
                out.put("volume_level_STREAM_MUSIC_SPEAKER", Float.valueOf(p));
                out.put("volume_level_STREAM_MUSIC_BLUETOOTH", Float.valueOf(p));
                out.put("volume_level_STREAM_MUSIC_USB_HEADSET", Float.valueOf(p));
                String json = out.toJsonString();
                Intent res = new Intent();
                res.putExtra("parameterValues", json);
                res.putExtra("intent_params", json);
                setResult(RESULT_OK, res);
                finish();
            }
        });
        btns.addView(btnDone);
        card.addView(btns);

        outer.addView(card, new LinearLayout.LayoutParams(dp(340), LinearLayout.LayoutParams.WRAP_CONTENT));
        setContentView(outer);
    }
}
"""
    with open(os.path.join(pkg_dir, "MediaVolumeActivity.java"), "w", encoding="utf-8") as f:
        f.write(media_act_code)


def write_compile_only_api_stubs(stub_src):
    if os.path.exists(stub_src):
        shutil.rmtree(stub_src)
    v20_dir = os.path.join(stub_src, "v20")
    data_dir = os.path.join(stub_src, "com", "samsung", "android", "sdk", "routines", "v3", "data")
    os.makedirs(v20_dir, exist_ok=True)
    os.makedirs(data_dir, exist_ok=True)
    stubs = {
        os.path.join(v20_dir, "a.java"): "package v20;\npublic interface a { void a(com.samsung.android.sdk.routines.v3.data.a r); }\n",
        os.path.join(v20_dir, "b.java"): "package v20;\npublic interface b { void a(Object o); }\n",
        os.path.join(v20_dir, "c.java"): """package v20;
import android.content.Context;
import com.samsung.android.sdk.routines.v3.data.*;
public interface c {
    f a(int code, long id, Context ctx, String tag);
    void b(Context ctx, String tag, ParameterValues pv, long id, b cb);
    void c(Context ctx, String tag, ParameterValues pv, long id, a cb);
    void d(Context ctx, String tag, ParameterValues pv, long id, b cb);
    SupportStatus e(Context ctx, String tag);
    void g(Context ctx, String tag, ParameterValues pv, long id, a cb);
    void i(Context ctx, String tag, ParameterValues pv, long id, b cb);
}
""",
        os.path.join(data_dir, "ActionResult.java"): """package com.samsung.android.sdk.routines.v3.data;
public class ActionResult {
    public enum ResultCode {
        SUCCESS, SUSPENDED, FAIL_INVALID_PARAMETER, FAIL_NOT_AVAILABLE, FAIL_NOT_SUPPORTED, FAIL_TIMEOUT, FAIL_CUSTOM_ERROR_CODE
    }
}
""",
        os.path.join(data_dir, "a.java"): """package com.samsung.android.sdk.routines.v3.data;
public class a {
    public a(ActionResult.ResultCode rc, ParameterValues pv) {}
    public a(int code, ParameterValues pv) {}
}
""",
        os.path.join(data_dir, "ActionValidity.java"): """package com.samsung.android.sdk.routines.v3.data;
public class ActionValidity {
    public enum Validity { VALID, INVALID_PARAMETER, NOT_AVAILABLE, NOT_SUPPORTED, CUSTOM_ERROR }
}
""",
        os.path.join(data_dir, "c.java"): """package com.samsung.android.sdk.routines.v3.data;
public class c {
    public c(ActionValidity.Validity v) {}
    public c(int code) {}
}
""",
        os.path.join(data_dir, "f.java"): "package com.samsung.android.sdk.routines.v3.data;\npublic class f {}\n",
        os.path.join(data_dir, "SupportStatus.java"): "package com.samsung.android.sdk.routines.v3.data;\npublic enum SupportStatus { SUPPORTED, NOT_SUPPORTED }\n",
        os.path.join(data_dir, "ParameterValues.java"): """package com.samsung.android.sdk.routines.v3.data;
import android.content.Intent;
public class ParameterValues {
    public static ParameterValues newInstance() { return new ParameterValues(); }
    public static ParameterValues fromIntent(Intent i) { return new ParameterValues(); }
    public static ParameterValues fromJsonString(String s) { return new ParameterValues(); }
    public Float getNumber(String k, Float def) { return def; }
    public Boolean getBoolean(String k, Boolean def) { return def; }
    public String getString(String k, String def) { return def; }
    public ParameterValues put(String k, Float v) { return this; }
    public ParameterValues put(String k, Boolean v) { return this; }
    public ParameterValues put(String k, String v) { return this; }
    public String toJsonString() { return "{}"; }
}
""",
    }
    for p, content in stubs.items():
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)



def write_rich_routines_compat(out_dir):
    pkg_dir = os.path.join(out_dir, "port", "samsung")
    os.makedirs(pkg_dir, exist_ok=True)
    code = """package port.samsung;

import android.app.Activity;
import android.content.ContentResolver;
import android.content.Context;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;

public final class RoutinesCompat {
    private static final String TAG = "RoutinesCompat";
    private static com.samsung.android.location.SemLocationManager sLocationMgr;
    private static com.samsung.android.sepunion.SemEventDelegationManager sEventMgr;
    private static com.samsung.android.wifi.SemWifiManager sWifiMgr;
    private static android.app.SemStatusBarManager sStatusBarMgr;
    private static com.samsung.android.desktopmode.SemDesktopModeManager sDesktopMgr;
    private static com.samsung.android.app.SemExecutableManager sExecMgr;

    private static Context appCtx(Context ctx) {
        if (ctx == null) return null;
        Context app = ctx.getApplicationContext();
        return app != null ? app : ctx;
    }

    public static synchronized Object getSystemService(Context ctx, String name) {
        if (ctx != null && name != null) {
            try {
                Object real = ctx.getSystemService(name);
                if (real != null) return real;
            } catch (Throwable ignored) {}
        }
        if (name == null) return null;
        Context c = appCtx(ctx);
        switch (name) {
            case "sec_location": {
                if (sLocationMgr == null) {
                    sLocationMgr = new com.samsung.android.location.SemLocationManager();
                }
                if (sLocationMgr.mContext == null && c != null) sLocationMgr.mContext = c;
                return sLocationMgr;
            }
            case "semeventdelegator": {
                if (sEventMgr == null) {
                    sEventMgr = new com.samsung.android.sepunion.SemEventDelegationManager(c);
                }
                if (sEventMgr.mContext == null && c != null) sEventMgr.mContext = c;
                return sEventMgr;
            }
            case "semcustomdump":
                return new com.samsung.android.sepunion.SemCustomDumpManager(c);
            case "sem_statusbar": {
                if (sStatusBarMgr == null) {
                    sStatusBarMgr = new android.app.SemStatusBarManager(c);
                }
                if (sStatusBarMgr.mContext == null && c != null) sStatusBarMgr.mContext = c;
                return sStatusBarMgr;
            }
            case "execute": {
                if (sExecMgr == null) {
                    sExecMgr = new com.samsung.android.app.SemExecutableManager(c);
                }
                if (sExecMgr.mContext == null && c != null) sExecMgr.mContext = c;
                return sExecMgr;
            }
            case "desktopmode": {
                if (sDesktopMgr == null) {
                    sDesktopMgr = new com.samsung.android.desktopmode.SemDesktopModeManager();
                }
                return sDesktopMgr;
            }
            case "sem_wifi": {
                if (sWifiMgr == null) {
                    sWifiMgr = new com.samsung.android.wifi.SemWifiManager();
                }
                if (sWifiMgr.mContext == null && c != null) sWifiMgr.mContext = c;
                return sWifiMgr;
            }
            default:
                return null;
        }
    }

    public static Object getSystemService(Activity act, String name) {
        return getSystemService((Context) act, name);
    }

    public static Object getSystemService(Context ctx, Class<?> cls) {
        if (ctx != null && cls != null) {
            try {
                Object real = ctx.getSystemService(cls);
                if (real != null) return real;
            } catch (Throwable ignored) {}
            String cn = cls.getName();
            if ("com.samsung.android.desktopmode.SemDesktopModeManager".equals(cn)) {
                return getSystemService(ctx, "desktopmode");
            } else if ("com.samsung.android.location.SemLocationManager".equals(cn)) {
                return getSystemService(ctx, "sec_location");
            } else if ("com.samsung.android.sepunion.SemEventDelegationManager".equals(cn)) {
                return getSystemService(ctx, "semeventdelegator");
            } else if ("com.samsung.android.sepunion.SemCustomDumpManager".equals(cn)) {
                return getSystemService(ctx, "semcustomdump");
            } else if ("android.app.SemStatusBarManager".equals(cn)) {
                return getSystemService(ctx, "sem_statusbar");
            } else if ("com.samsung.android.app.SemExecutableManager".equals(cn)) {
                return getSystemService(ctx, "execute");
            } else if ("com.samsung.android.wifi.SemWifiManager".equals(cn)) {
                return getSystemService(ctx, "sem_wifi");
            }
        }
        return null;
    }

    public static Bundle safeContentResolverCall(ContentResolver cr, Uri uri, String method, String arg, Bundle extras) {
        if (cr == null || uri == null) return null;
        try {
            return cr.call(uri, method, arg, extras);
        } catch (IllegalArgumentException | SecurityException e) {
            String auth = uri.getAuthority();
            if (auth != null
                    && (auth.startsWith("com.sec.") || auth.startsWith("com.samsung."))
                    && !auth.startsWith("com.samsung.android.app.routines")
                    && !auth.startsWith("com.samsung.android.app.routineplus")) {
                Log.w(TAG, "Ignoring missing/restricted Samsung provider " + auth + " method=" + method + ": " + e.getMessage());
                return null;
            }
            throw e;
        }
    }

    public static void collapsePanels(Context ctx) {
        if (ctx == null) return;
        try {
            Object sb = ctx.getSystemService("statusbar");
            if (sb != null) sb.getClass().getMethod("collapsePanels").invoke(sb);
        } catch (Throwable t) {
            Log.w(TAG, "collapsePanels failed: " + t.getMessage());
        }
    }

    public static void expandNotificationsPanel(Context ctx) {
        if (ctx == null) return;
        try {
            Object sb = ctx.getSystemService("statusbar");
            if (sb != null) sb.getClass().getMethod("expandNotificationsPanel").invoke(sb);
        } catch (Throwable t) {
            Log.w(TAG, "expandNotificationsPanel failed: " + t.getMessage());
        }
    }

    public static void expandQuickSettingsPanel(Context ctx) {
        if (ctx == null) return;
        try {
            Object sb = ctx.getSystemService("statusbar");
            if (sb != null) sb.getClass().getMethod("expandSettingsPanel").invoke(sb);
        } catch (Throwable t) {
            expandNotificationsPanel(ctx);
        }
    }

    public static Context resolveContext(Context c) {
        if (c != null) {
            try {
                Context app = c.getApplicationContext();
                return app != null ? app : c;
            } catch (Throwable ignored) {
                return c;
            }
        }
        try {
            Class<?> at = Class.forName("android.app.ActivityThread");
            Object app = at.getMethod("currentApplication").invoke(null);
            if (app instanceof Context) return (Context) app;
        } catch (Throwable ignored) {}
        return null;
    }

    public static boolean setSaturationLevel(int level) {
        Context ctx = resolveContext(null);
        if (ctx == null) return false;
        try {
            android.content.ContentResolver cr = ctx.getContentResolver();
            if (level <= 0) {
                android.provider.Settings.Secure.putInt(cr, "accessibility_display_daltonizer", 0);
                android.provider.Settings.Secure.putInt(cr, "accessibility_display_daltonizer_enabled", 1);
            } else {
                android.provider.Settings.Secure.putInt(cr, "accessibility_display_daltonizer_enabled", 0);
            }
            return true;
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "setSaturationLevel failed", t);
            return false;
        }
    }

    @SuppressWarnings("unchecked")
    private static <T extends Throwable> void sneakyThrow(Throwable t) throws T {
        throw (T) t;
    }

    public static int secureGetInt(android.content.ContentResolver cr, String name) {
        if (cr != null && "refresh_rate_mode".equals(name)) {
            try {
                int v = android.provider.Settings.Global.getInt(cr, "vivo_screen_refresh_rate_mode", -1);
                if (v == 60) return 0;
                if (v == 120) return 2;
                if (v == 1) return 1;
            } catch (Throwable ignored) {}
        }
        try {
            return android.provider.Settings.Secure.getInt(cr, name);
        } catch (Throwable t) {
            sneakyThrow(t);
            return 0;
        }
    }

    private static volatile int sHighContrastVal = 0;
    private static volatile long sHighContrastTs = 0L;

    public static int secureGetInt(android.content.ContentResolver cr, String name, int def) {
        if (cr != null && "refresh_rate_mode".equals(name)) {
            try {
                int v = android.provider.Settings.Global.getInt(cr, "vivo_screen_refresh_rate_mode", -1);
                int mapped = (v == 60) ? 0 : (v == 120 ? 2 : (v == 1 ? 1 : -1));
                android.util.Log.i("RoutinesCompat", "secureGetInt refresh_rate_mode vivo=" + v + " -> " + mapped);
                if (mapped >= 0) return mapped;
            } catch (Throwable ignored) {}
        }
        if (cr != null && "high_text_contrast_enabled".equals(name)) {
            long now = android.os.SystemClock.uptimeMillis();
            if (now - sHighContrastTs < 3000L && sHighContrastTs != 0L) {
                return sHighContrastVal;
            }
            int v = android.provider.Settings.Secure.getInt(cr, name, def);
            sHighContrastVal = v;
            sHighContrastTs = now;
            return v;
        }
        return android.provider.Settings.Secure.getInt(cr, name, def);
    }

    public static boolean securePutInt(android.content.ContentResolver cr, String name, int value) {
        if (cr != null && "refresh_rate_mode".equals(name)) {
            int vivoVal = (value == 0) ? 60 : (value == 2 ? 120 : 1);
            boolean ok = false;
            try {
                ok = android.provider.Settings.Global.putInt(cr, "vivo_screen_refresh_rate_mode", vivoVal);
            } catch (Throwable t) {
                android.util.Log.w("RoutinesCompat", "putInt vivo_screen_refresh_rate_mode failed", t);
            }
            try {
                android.provider.Settings.Secure.putInt(cr, name, value);
            } catch (Throwable ignored) {}
            android.util.Log.i("RoutinesCompat", "securePutInt refresh_rate_mode=" + value + " -> vivo=" + vivoVal + " ok=" + ok);
            return ok;
        }
        return android.provider.Settings.Secure.putInt(cr, name, value);
    }

    public static java.util.Map<String, android.app.AutomaticZenRule> getAutomaticZenRules(android.app.NotificationManager nm) {
        if (nm == null) return new java.util.HashMap<>();
        try {
            java.util.Map<String, android.app.AutomaticZenRule> m = nm.getAutomaticZenRules();
            return m != null ? m : new java.util.HashMap<>();
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "getAutomaticZenRules failed", t);
            return new java.util.HashMap<>();
        }
    }

    public static String addAutomaticZenRule(android.app.NotificationManager nm, android.app.AutomaticZenRule rule) {
        if (nm == null || rule == null) return null;
        try {
            return nm.addAutomaticZenRule(rule);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "addAutomaticZenRule failed", t);
            return null;
        }
    }

    public static android.app.AutomaticZenRule getAutomaticZenRule(android.app.NotificationManager nm, String id) {
        if (nm == null || id == null) return null;
        try {
            return nm.getAutomaticZenRule(id);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "getAutomaticZenRule failed", t);
            return null;
        }
    }

    public static boolean updateAutomaticZenRule(android.app.NotificationManager nm, String id, android.app.AutomaticZenRule rule) {
        if (nm == null || id == null || rule == null) return false;
        try {
            return nm.updateAutomaticZenRule(id, rule);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "updateAutomaticZenRule failed", t);
            return false;
        }
    }

    public static boolean removeAutomaticZenRule(android.app.NotificationManager nm, String id) {
        if (nm == null || id == null) return false;
        try {
            return nm.removeAutomaticZenRule(id);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "removeAutomaticZenRule failed", t);
            return false;
        }
    }

    public static void setAutomaticZenRuleState(android.app.NotificationManager nm, String id, android.service.notification.Condition cond) {
        if (nm == null || id == null) return;
        try {
            nm.setAutomaticZenRuleState(id, cond);
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "setAutomaticZenRuleState failed", t);
        }
    }

    private static final java.util.WeakHashMap<android.content.BroadcastReceiver, android.content.BroadcastReceiver> sBatReceiverMap = new java.util.WeakHashMap<>();

    public static android.content.Intent buildSecBatteryIntent(android.content.Intent bat) {
        if (bat == null) return null;
        android.content.Intent out = new android.content.Intent(bat);
        out.setAction("com.samsung.server.BatteryService.action.SEC_BATTERY_EVENT");
        int plugged = bat.getIntExtra(android.os.BatteryManager.EXTRA_PLUGGED, 0);
        int secPlug = (plugged == 8) ? 1 : plugged;
        out.putExtra("sec_plug_type", secPlug);
        return out;
    }

    public static android.content.Intent registerReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv, android.content.IntentFilter filter) {
        return registerReceiverCompat(ctx, rcv, filter, null, null, 2, false);
    }

    public static android.content.Intent registerReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv, android.content.IntentFilter filter, int flags) {
        return registerReceiverCompat(ctx, rcv, filter, null, null, flags, true);
    }

    public static android.content.Intent registerReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv, android.content.IntentFilter filter, String perm, android.os.Handler hdr) {
        return registerReceiverCompat(ctx, rcv, filter, perm, hdr, 2, false);
    }

    public static android.content.Intent registerReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv, android.content.IntentFilter filter, String perm, android.os.Handler hdr, int flags) {
        return registerReceiverCompat(ctx, rcv, filter, perm, hdr, flags, true);
    }

    private static android.content.Intent registerReceiverCompat(Context ctx, final android.content.BroadcastReceiver rcv, android.content.IntentFilter filter, String perm, android.os.Handler hdr, int flags, boolean hasFlags) {
        if (ctx == null) return null;
        boolean wantsSecBat = filter != null && filter.hasAction("com.samsung.server.BatteryService.action.SEC_BATTERY_EVENT");
        if (!wantsSecBat) {
            if (hasFlags) return ctx.registerReceiver(rcv, filter, perm, hdr, flags);
            if (perm != null || hdr != null) return ctx.registerReceiver(rcv, filter, perm, hdr);
            return ctx.registerReceiver(rcv, filter);
        }
        if (rcv == null) {
            android.content.Intent bat = ctx.registerReceiver(null, new android.content.IntentFilter(android.content.Intent.ACTION_BATTERY_CHANGED));
            return buildSecBatteryIntent(bat);
        }
        android.content.IntentFilter nf = new android.content.IntentFilter(filter);
        if (!nf.hasAction(android.content.Intent.ACTION_BATTERY_CHANGED)) {
            nf.addAction(android.content.Intent.ACTION_BATTERY_CHANGED);
        }
        android.content.BroadcastReceiver wrapper = new android.content.BroadcastReceiver() {
            @Override
            public void onReceive(Context c, android.content.Intent i) {
                android.content.Intent mapped = (i != null && android.content.Intent.ACTION_BATTERY_CHANGED.equals(i.getAction())) ? buildSecBatteryIntent(i) : i;
                try { rcv.onReceive(c, mapped); } catch (Throwable t) { android.util.Log.w("RoutinesCompat", "secBattery rcv err", t); }
            }
        };
        synchronized (sBatReceiverMap) {
            sBatReceiverMap.put(rcv, wrapper);
        }
        if (!hasFlags && android.os.Build.VERSION.SDK_INT >= 33) {
            hasFlags = true;
            flags = 2;
        }
        android.content.Intent ret = hasFlags
                ? ctx.registerReceiver(wrapper, nf, perm, hdr, flags)
                : ((perm != null || hdr != null) ? ctx.registerReceiver(wrapper, nf, perm, hdr) : ctx.registerReceiver(wrapper, nf));
        if (ret != null && android.content.Intent.ACTION_BATTERY_CHANGED.equals(ret.getAction())) {
            return buildSecBatteryIntent(ret);
        }
        return ret;
    }

    public static void unregisterReceiverCompat(Context ctx, android.content.BroadcastReceiver rcv) {
        if (ctx == null) return;
        android.content.BroadcastReceiver mapped = null;
        if (rcv != null) {
            synchronized (sBatReceiverMap) {
                mapped = sBatReceiverMap.remove(rcv);
            }
        }
        try {
            ctx.unregisterReceiver(mapped != null ? mapped : rcv);
        } catch (IllegalArgumentException ignored) {
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "unregisterReceiverCompat failed", t);
        }
    }

    public static boolean hasSystemFeatureCompat(android.content.pm.PackageManager pm, String name) {
        if ("com.samsung.feature.samsung_experience_mobile".equals(name)) return true;
        return pm != null && name != null && pm.hasSystemFeature(name);
    }

    public static boolean isGamePackage(Context ctx, String pkg) {
        if (pkg == null || pkg.isEmpty()) return false;
        Context c = resolveContext(ctx);
        if (c == null) return false;
        try {
            String curGame = android.provider.Settings.System.getString(c.getContentResolver(), "current_game_package");
            if (pkg.equals(curGame)) return true;
        } catch (Throwable ignored) {}
        try {
            android.content.pm.ApplicationInfo ai = c.getPackageManager().getApplicationInfo(pkg, android.content.pm.PackageManager.GET_META_DATA);
            if (ai != null) {
                if (android.os.Build.VERSION.SDK_INT >= 26 && ai.category == android.content.pm.ApplicationInfo.CATEGORY_GAME) {
                    return true;
                }
                if ((ai.flags & android.content.pm.ApplicationInfo.FLAG_IS_GAME) != 0) {
                    return true;
                }
                if (ai.metaData != null && (
                        ai.metaData.containsKey("com.google.android.gms.games.APP_ID")
                        || ai.metaData.containsKey("com.vivo.game.appid")
                        || ai.metaData.containsKey("com.unity.services.core.appid"))) {
                    return true;
                }
            }
        } catch (Throwable ignored) {}
        return false;
    }

    public static android.graphics.drawable.Drawable getUserBadgedIconCompat(
            android.content.pm.PackageManager pm,
            android.graphics.drawable.Drawable icon,
            android.os.UserHandle user) {
        if (pm == null || icon == null || user == null) return icon;
        try {
            return pm.getUserBadgedIcon(icon, user);
        } catch (Throwable ignored) {
            return icon;
        }
    }

    public static void setFontScaleCompat(Context ctx, float scale) {
        Context c = resolveContext(ctx);
        if (c == null) return;
        try {
            if (scale > 0.1f && scale < 5.0f) {
                android.provider.Settings.System.putFloat(c.getContentResolver(), android.provider.Settings.System.FONT_SCALE, scale);
            }
        } catch (Throwable ignored) {}
    }

    public static boolean applyForcedDisplayDensityCompat(int displayId, int density) {
        try {
            Class<?> wmg = Class.forName("android.view.WindowManagerGlobal");
            Object wm = wmg.getMethod("getWindowManagerService").invoke(null);
            if (wm == null) return false;
            int uid = android.os.Process.myUid() / 100000;
            if (density <= 0) {
                try {
                    wm.getClass().getMethod("clearForcedDisplayDensityForUser", int.class, int.class).invoke(wm, displayId, uid);
                    return true;
                } catch (NoSuchMethodException e) {
                    wm.getClass().getMethod("clearForcedDisplayDensityForUser", int.class).invoke(wm, displayId);
                    return true;
                }
            } else {
                try {
                    wm.getClass().getMethod("setForcedDisplayDensityForUser", int.class, int.class, int.class).invoke(wm, displayId, density, uid);
                    return true;
                } catch (NoSuchMethodException e) {
                    wm.getClass().getMethod("setForcedDisplayDensityForUser", int.class, int.class).invoke(wm, displayId, density);
                    return true;
                }
            }
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "applyForcedDisplayDensityCompat failed: " + t);
            return false;
        }
    }

    public static void killPackageCompat(Context ctx, String pkg) {
        if (pkg == null || pkg.isEmpty() || "com.samsung.android.app.routines".equals(pkg)) return;
        Context c = resolveContext(ctx);
        if (c == null) return;
        try {
            android.app.ActivityManager am = (android.app.ActivityManager) c.getSystemService(Context.ACTIVITY_SERVICE);
            if (am == null) return;
            boolean isTop = pkg.equals(getForegroundApp(c));
            if (!isTop) {
                try {
                    java.util.List<android.app.ActivityManager.RunningAppProcessInfo> procs = am.getRunningAppProcesses();
                    if (procs != null) {
                        for (android.app.ActivityManager.RunningAppProcessInfo p : procs) {
                            if (p != null && p.importance <= android.app.ActivityManager.RunningAppProcessInfo.IMPORTANCE_VISIBLE && p.pkgList != null) {
                                for (String pn : p.pkgList) {
                                    if (pkg.equals(pn)) { isTop = true; break; }
                                }
                            }
                            if (isTop) break;
                        }
                    }
                } catch (Throwable ignored) {}
            }
            if (isTop) {
                try {
                    android.content.Intent home = new android.content.Intent(android.content.Intent.ACTION_MAIN);
                    home.addCategory(android.content.Intent.CATEGORY_HOME);
                    home.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
                    c.startActivity(home);
                    Thread.sleep(250L);
                } catch (Throwable ignored) {}
            }
            am.killBackgroundProcesses(pkg);
            try { am.restartPackage(pkg); } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    public static boolean semRemoveTaskCompat(android.app.ActivityManager am, int taskId, int flags) {
        if (am == null || taskId < 0) return false;
        try {
            java.util.List<android.app.ActivityManager.AppTask> tasks = am.getAppTasks();
            if (tasks != null) {
                for (android.app.ActivityManager.AppTask t : tasks) {
                    if (t != null && t.getTaskInfo() != null && t.getTaskInfo().taskId == taskId) {
                        t.finishAndRemoveTask();
                        return true;
                    }
                }
            }
        } catch (Throwable ignored) {}
        try {
            Object res = am.getClass().getMethod("removeTask", int.class).invoke(am, taskId);
            return res instanceof Boolean && (Boolean) res;
        } catch (Throwable ignored) {}
        return false;
    }

    public static void semForceStopPackageCompat(android.app.ActivityManager am, String pkg) {
        killPackageCompat(null, pkg);
    }

    public static void setRotationCompat(Context ctx, int accel, int userRot, boolean isReverse) {
        Context c = resolveContext(ctx);
        if (c == null) return;
        try {
            android.content.ContentResolver cr = c.getContentResolver();
            if (accel == 1) {
                android.provider.Settings.System.putInt(cr, android.provider.Settings.System.ACCELEROMETER_ROTATION, 1);
                if (userRot >= 0 && userRot <= 3) {
                    android.provider.Settings.System.putInt(cr, android.provider.Settings.System.USER_ROTATION, userRot);
                }
            } else {
                android.provider.Settings.System.putInt(cr, android.provider.Settings.System.ACCELEROMETER_ROTATION, 0);
                if (userRot >= 0 && userRot <= 3) {
                    android.provider.Settings.System.putInt(cr, android.provider.Settings.System.USER_ROTATION, userRot);
                }
            }
            try { android.provider.Settings.Global.putInt(cr, "sehome_portrait_mode_only", accel == 1 ? 0 : 1); } catch (Throwable ignored) {}
        } catch (Throwable t) {
            android.util.Log.w("RoutinesCompat", "setRotationCompat failed: " + t);
        }
    }

    public static String getForegroundApp(Context ctx) {
        Context c = resolveContext(ctx);
        if (c == null) return "";
        try {
            android.app.usage.UsageStatsManager usm = (android.app.usage.UsageStatsManager) c.getSystemService(Context.USAGE_STATS_SERVICE);
            if (usm == null) return "";
            long now = System.currentTimeMillis();
            android.app.usage.UsageEvents evs = usm.queryEvents(now - 60000L, now);
            if (evs == null) return "";
            android.app.usage.UsageEvents.Event ev = new android.app.usage.UsageEvents.Event();
            String lastPkg = "";
            long lastTs = -1L;
            while (evs.hasNextEvent()) {
                evs.getNextEvent(ev);
                if (ev.getEventType() == android.app.usage.UsageEvents.Event.ACTIVITY_RESUMED && ev.getTimeStamp() >= lastTs) {
                    lastTs = ev.getTimeStamp();
                    lastPkg = ev.getPackageName() != null ? ev.getPackageName() : "";
                }
            }
            return lastPkg;
        } catch (Throwable ignored) {
            return "";
        }
    }

    public static void notifyChangeCompat(android.content.ContentResolver cr, android.net.Uri uri, android.database.ContentObserver obs) {
        if (cr != null && uri != null) {
            try { cr.notifyChange(uri, obs); } catch (Throwable ignored) {}
        }
        EventDelegationRuntime.dispatchContentUri(uri);
    }

    public static void notifyChangeCompat(android.content.ContentResolver cr, android.net.Uri uri, android.database.ContentObserver obs, int flags) {
        if (cr != null && uri != null) {
            try { cr.notifyChange(uri, obs, flags); } catch (Throwable ignored) {}
        }
        EventDelegationRuntime.dispatchContentUri(uri);
    }

    public static void notifyChangeCompat(android.content.ContentResolver cr, android.net.Uri uri, android.database.ContentObserver obs, boolean syncToNetwork) {
        if (cr != null && uri != null) {
            try { cr.notifyChange(uri, obs, syncToNetwork); } catch (Throwable ignored) {}
        }
        EventDelegationRuntime.dispatchContentUri(uri);
    }

    public static boolean isForegroundGame(Context ctx) {
        return isGamePackage(ctx, getForegroundApp(ctx));
    }

    // ---- Fast cached PackageManager icon & single-package query helpers (eliminates Search UI-thread Binder IPC stalls) ----
    private static final android.util.LruCache<String, android.graphics.drawable.Drawable.ConstantState> sAppIconCache =
            new android.util.LruCache<>(256);
    private static final android.util.LruCache<String, android.graphics.drawable.Drawable.ConstantState> sActIconCache =
            new android.util.LruCache<>(256);

    private static final class CachedIntentList {
        final long ts;
        final java.util.List<android.content.pm.ResolveInfo> list;
        CachedIntentList(long ts, java.util.List<android.content.pm.ResolveInfo> list) {
            this.ts = ts;
            this.list = list;
        }
    }
    private static final android.util.LruCache<String, CachedIntentList> sQueryIntentCache =
            new android.util.LruCache<>(256);

    public static android.graphics.drawable.Drawable getApplicationIconCached(
            android.content.pm.PackageManager pm, String pkg) {
        if (pm == null || pkg == null) return null;
        android.graphics.drawable.Drawable.ConstantState cs = sAppIconCache.get(pkg);
        if (cs != null) {
            android.graphics.drawable.Drawable d = cs.newDrawable();
            if (d != null) return d;
        }
        try {
            android.graphics.drawable.Drawable d = pm.getApplicationIcon(pkg);
            if (d != null) {
                android.graphics.drawable.Drawable.ConstantState dcs = d.getConstantState();
                if (dcs != null) sAppIconCache.put(pkg, dcs);
            }
            return d;
        } catch (android.content.pm.PackageManager.NameNotFoundException nnfe) {
            sneakyThrow(nnfe);
            return null;
        }
    }

    public static android.graphics.drawable.Drawable getApplicationIconTrayCached(
            android.content.pm.PackageManager pm, String pkg) {
        if (pm == null || pkg == null) return null;
        try {
            return getApplicationIconCached(pm, pkg);
        } catch (Throwable t) {
            return null;
        }
    }

    public static android.graphics.drawable.Drawable getActivityIconCached(
            android.content.pm.PackageManager pm, android.content.ComponentName cn) {
        if (pm == null || cn == null) return null;
        String key = cn.flattenToShortString();
        android.graphics.drawable.Drawable.ConstantState cs = sActIconCache.get(key);
        if (cs != null) {
            android.graphics.drawable.Drawable d = cs.newDrawable();
            if (d != null) return d;
        }
        try {
            android.graphics.drawable.Drawable d = pm.getActivityIcon(cn);
            if (d != null) {
                android.graphics.drawable.Drawable.ConstantState dcs = d.getConstantState();
                if (dcs != null) sActIconCache.put(key, dcs);
            }
            return d;
        } catch (android.content.pm.PackageManager.NameNotFoundException nnfe) {
            sneakyThrow(nnfe);
            return null;
        }
    }

    public static android.graphics.drawable.Drawable getActivityIconTrayCached(
            android.content.pm.PackageManager pm, android.content.ComponentName cn) {
        if (pm == null || cn == null) return null;
        try {
            return getActivityIconCached(pm, cn);
        } catch (Throwable t) {
            return null;
        }
    }

    public static java.util.List<android.content.pm.ResolveInfo> queryIntentActivitiesCached(
            android.content.pm.PackageManager pm, android.content.Intent intent, int flags) {
        if (pm == null || intent == null) return new java.util.ArrayList<>();
        String pkg = intent.getPackage();
        if (flags == 0 && pkg != null && intent.getData() == null && intent.getComponent() == null) {
            StringBuilder kb = new StringBuilder(pkg).append('|')
                    .append(intent.getAction() != null ? intent.getAction() : "");
            java.util.Set<String> cats = intent.getCategories();
            if (cats != null && !cats.isEmpty()) {
                for (String c : cats) kb.append('|').append(c);
            }
            String key = kb.toString();
            long now = android.os.SystemClock.uptimeMillis();
            CachedIntentList cached = sQueryIntentCache.get(key);
            if (cached != null && (now - cached.ts) < 15000L) {
                return new java.util.ArrayList<>(cached.list);
            }
            java.util.List<android.content.pm.ResolveInfo> fresh = pm.queryIntentActivities(intent, flags);
            if (fresh != null) {
                java.util.ArrayList<android.content.pm.ResolveInfo> copy = new java.util.ArrayList<>(fresh);
                sQueryIntentCache.put(key, new CachedIntentList(now, copy));
                return new java.util.ArrayList<>(copy);
            }
            return new java.util.ArrayList<>();
        }
        java.util.List<android.content.pm.ResolveInfo> res = pm.queryIntentActivities(intent, flags);
        return res != null ? res : new java.util.ArrayList<>();
    }

    // ---- One UI Rounded Corners compatibility (semSetRoundedCorners / semGetRoundedCorners) ----
    private static final java.util.WeakHashMap<android.view.View, int[]> sRoundedCornerState =
            new java.util.WeakHashMap<>();
    private static volatile float sSeslCornerRadiusPx = -1f;

    private static float resolveCornerRadiusPx(android.view.View v) {
        if (sSeslCornerRadiusPx > 0f) return sSeslCornerRadiusPx;
        try {
            Context ctx = v.getContext();
            if (ctx != null) {
                android.content.res.Resources res = ctx.getResources();
                int id = res.getIdentifier("sesl_rounded_corner_radius", "dimen", ctx.getPackageName());
                if (id != 0) {
                    float px = res.getDimension(id);
                    if (px > 0f) {
                        sSeslCornerRadiusPx = px;
                        return px;
                    }
                }
                float px = android.util.TypedValue.applyDimension(
                        android.util.TypedValue.COMPLEX_UNIT_DIP, 26.0f, res.getDisplayMetrics());
                sSeslCornerRadiusPx = px;
                return px;
            }
        } catch (Throwable ignored) {}
        return 78.0f;
    }

    public static int getRoundedCornersCompat(android.view.View v) {
        if (v == null) return 0;
        synchronized (sRoundedCornerState) {
            int[] st = sRoundedCornerState.get(v);
            return st != null ? st[0] : 0;
        }
    }

    public static void setRoundedCornersCompat(android.view.View v, int corners) {
        setRoundedCornersCompat(v, corners, null);
    }

    public static void setRoundedCornersCompat(android.view.View v, int corners, Object insetPairObj) {
        if (v == null) return;
        int masked = corners & 15;
        int insetL = 0;
        int insetR = 0;
        if (insetPairObj instanceof android.util.Pair<?, ?>) {
            android.util.Pair<?, ?> p = (android.util.Pair<?, ?>) insetPairObj;
            if (p.first instanceof Number) insetL = Math.max(0, ((Number) p.first).intValue());
            if (p.second instanceof Number) insetR = Math.max(0, ((Number) p.second).intValue());
        }
        synchronized (sRoundedCornerState) {
            int[] prev = sRoundedCornerState.get(v);
            if (prev != null && prev[0] == masked && prev[1] == insetL && prev[2] == insetR) {
                return;
            }
            sRoundedCornerState.put(v, new int[]{masked, insetL, insetR});
        }
        if (masked == 0) {
            v.setClipToOutline(false);
            v.setOutlineProvider(android.view.ViewOutlineProvider.BACKGROUND);
            v.invalidateOutline();
            return;
        }
        final float radius = resolveCornerRadiusPx(v);
        final int rInt = Math.max(1, Math.round(radius));
        final int fMasked = masked;
        final int fL = insetL;
        final int fR = insetR;
        v.setOutlineProvider(new android.view.ViewOutlineProvider() {
            @Override
            public void getOutline(android.view.View view, android.graphics.Outline outline) {
                int w = view.getWidth();
                int h = view.getHeight();
                int left = fL;
                int right = w - fR;
                if (w <= 0 || h <= 0 || right <= left) return;
                if (fMasked == 15) {
                    outline.setRoundRect(left, 0, right, h, radius);
                } else if (fMasked == 3) {
                    outline.setRoundRect(left, 0, right, h + rInt, radius);
                } else if (fMasked == 12) {
                    outline.setRoundRect(left, -rInt, right, h, radius);
                } else if (fMasked == 5) {
                    outline.setRoundRect(left, 0, right + rInt, h, radius);
                } else if (fMasked == 10) {
                    outline.setRoundRect(left - rInt, 0, right, h, radius);
                } else if (android.os.Build.VERSION.SDK_INT >= 33) {
                    float tl = (fMasked & 1) != 0 ? radius : 0f;
                    float tr = (fMasked & 2) != 0 ? radius : 0f;
                    float bl = (fMasked & 4) != 0 ? radius : 0f;
                    float br = (fMasked & 8) != 0 ? radius : 0f;
                    android.graphics.Path path = new android.graphics.Path();
                    path.addRoundRect(
                            new android.graphics.RectF(left, 0f, right, h),
                            new float[]{tl, tl, tr, tr, br, br, bl, bl},
                            android.graphics.Path.Direction.CW);
                    outline.setPath(path);
                } else {
                    outline.setRoundRect(left, 0, right, h, radius);
                }
            }
        });
        v.setClipToOutline(true);
        v.invalidateOutline();
    }
}
"""
    with open(os.path.join(pkg_dir, "RoutinesCompat.java"), "w", encoding="utf-8") as f:
        f.write(code)

    pick_wifi_code = r"""package port.samsung;

import android.app.Activity;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.wifi.ScanResult;
import android.net.wifi.WifiConfiguration;
import android.net.wifi.WifiInfo;
import android.net.wifi.WifiManager;
import android.os.Build;
import android.os.Bundle;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.TextView;
import android.widget.Toast;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

public class PickWifiNetworkActivity extends Activity {
    private EditText mInput;
    private ArrayAdapter<String> mAdapter;
    private final ArrayList<String> mSsids = new ArrayList<>();
    private final BroadcastReceiver mScanReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            loadWifiList(false);
        }
    };

    private static String cleanSsid(String raw) {
        if (raw == null) return "";
        String s = raw.trim();
        if (s.startsWith("\"") && s.endsWith("\"") && s.length() >= 2) {
            s = s.substring(1, s.length() - 1);
        }
        if ("<unknown ssid>".equalsIgnoreCase(s) || "0x".equalsIgnoreCase(s)) return "";
        return s;
    }

    private int dp(int v) {
        return (int) TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, getResources().getDisplayMetrics());
    }

    private void returnSsid(String ssid) {
        if (ssid == null || ssid.trim().isEmpty()) {
            Toast.makeText(this, "Please select or enter a Wi-Fi SSID", Toast.LENGTH_SHORT).show();
            return;
        }
        Intent res = new Intent();
        res.putExtra("ssid", ssid.trim());
        setResult(RESULT_OK, res);
        finish();
    }

    private void loadWifiList(boolean triggerScan) {
        Set<String> seen = new LinkedHashSet<>();
        String connectedSsid = "";
        try {
            WifiManager wm = (WifiManager) getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            if (wm != null) {
                try {
                    WifiInfo wi = wm.getConnectionInfo();
                    if (wi != null) {
                        String s = cleanSsid(wi.getSSID());
                        if (!s.isEmpty()) {
                            connectedSsid = s;
                            seen.add(s);
                        }
                    }
                } catch (Throwable ignored) {}
                if (Build.VERSION.SDK_INT >= 29) {
                    try {
                        ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
                        if (cm != null) {
                            Network n = cm.getActiveNetwork();
                            NetworkCapabilities nc = n != null ? cm.getNetworkCapabilities(n) : null;
                            if (nc != null && nc.getTransportInfo() instanceof WifiInfo) {
                                String s = cleanSsid(((WifiInfo) nc.getTransportInfo()).getSSID());
                                if (!s.isEmpty()) {
                                    if (connectedSsid.isEmpty()) connectedSsid = s;
                                    seen.add(s);
                                }
                            }
                        }
                    } catch (Throwable ignored) {}
                }
                if (triggerScan) {
                    try { wm.startScan(); } catch (Throwable ignored) {}
                }
                try {
                    List<ScanResult> scans = wm.getScanResults();
                    if (scans != null) {
                        for (ScanResult sr : scans) {
                            String s = cleanSsid(sr != null ? sr.SSID : null);
                            if (!s.isEmpty()) seen.add(s);
                        }
                    }
                } catch (Throwable ignored) {}
                try {
                    @SuppressWarnings("deprecation")
                    List<WifiConfiguration> cfgs = wm.getConfiguredNetworks();
                    if (cfgs != null) {
                        for (WifiConfiguration cfg : cfgs) {
                            String s = cleanSsid(cfg != null ? cfg.SSID : null);
                            if (!s.isEmpty()) seen.add(s);
                        }
                    }
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}

        mSsids.clear();
        mSsids.addAll(seen);
        if (mAdapter != null) mAdapter.notifyDataSetChanged();
        if (mInput != null && mInput.getText().length() == 0 && !connectedSsid.isEmpty()) {
            mInput.setText(connectedSsid);
            mInput.setSelection(connectedSsid.length());
        }
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        setTheme(android.R.style.Theme_DeviceDefault_DayNight);
        requestWindowFeature(android.view.Window.FEATURE_NO_TITLE);
        super.onCreate(savedInstanceState);
        String callerPkg = getCallingPackage();
        if (callerPkg != null && !callerPkg.equals(getPackageName())) {
            finish();
            return;
        }

        final LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setFitsSystemWindows(true);
        final int pad = dp(16);
        root.setPadding(pad, pad, pad, pad);
        if (Build.VERSION.SDK_INT >= 30) {
            root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
                @Override
                public android.view.WindowInsets onApplyWindowInsets(View v, android.view.WindowInsets insets) {
                    android.graphics.Insets sb = insets.getInsets(android.view.WindowInsets.Type.systemBars());
                    v.setPadding(pad + sb.left, pad + sb.top, pad + sb.right, pad + sb.bottom);
                    return insets;
                }
            });
        }

        TextView titleView = new TextView(this);
        titleView.setText("Select Wi-Fi network");
        titleView.setTextSize(TypedValue.COMPLEX_UNIT_SP, 20);
        titleView.setPadding(0, 0, 0, dp(12));
        root.addView(titleView);

        LinearLayout entryRow = new LinearLayout(this);
        entryRow.setOrientation(LinearLayout.HORIZONTAL);
        entryRow.setGravity(Gravity.CENTER_VERTICAL);

        mInput = new EditText(this);
        mInput.setHint("Enter Wi-Fi network name (SSID)");
        mInput.setSingleLine(true);
        LinearLayout.LayoutParams etLp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        entryRow.addView(mInput, etLp);

        Button addBtn = new Button(this);
        addBtn.setText("Done");
        addBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                returnSsid(mInput.getText().toString());
            }
        });
        entryRow.addView(addBtn);
        root.addView(entryRow);

        LinearLayout headerRow = new LinearLayout(this);
        headerRow.setOrientation(LinearLayout.HORIZONTAL);
        headerRow.setGravity(Gravity.CENTER_VERTICAL);
        headerRow.setPadding(0, dp(12), 0, dp(6));

        TextView label = new TextView(this);
        label.setText("Detected Wi-Fi networks (tap to select)");
        headerRow.addView(label, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        Button refreshBtn = new Button(this);
        refreshBtn.setText("Scan");
        refreshBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                loadWifiList(true);
            }
        });
        headerRow.addView(refreshBtn);
        root.addView(headerRow);

        ListView lv = new ListView(this);
        mAdapter = new ArrayAdapter<>(this, android.R.layout.simple_list_item_1, mSsids);
        lv.setAdapter(mAdapter);
        lv.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            @Override
            public void onItemClick(AdapterView<?> parent, View view, int position, long id) {
                if (position >= 0 && position < mSsids.size()) {
                    returnSsid(mSsids.get(position));
                }
            }
        });
        root.addView(lv, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));

        setContentView(root);
        loadWifiList(true);
    }

    @Override
    protected void onResume() {
        super.onResume();
        try {
            registerReceiver(mScanReceiver, new IntentFilter(WifiManager.SCAN_RESULTS_AVAILABLE_ACTION), 2);
        } catch (Throwable ignored) {}
    }

    @Override
    protected void onPause() {
        try { unregisterReceiver(mScanReceiver); } catch (Throwable ignored) {}
        super.onPause();
    }
}
"""
    with open(os.path.join(pkg_dir, "PickWifiNetworkActivity.java"), "w", encoding="utf-8") as f:
        f.write(pick_wifi_code)

    app_watcher_code = r"""package port.samsung;

import android.app.usage.UsageEvents;
import android.app.usage.UsageStatsManager;
import android.content.Context;
import android.os.Handler;
import android.os.HandlerThread;
import android.util.Log;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

public final class AppWatcherRuntime {
    private static final String TAG = "AppWatcherRuntime";
    private static final long POLL_MS = 450L;

    private static final class Entry {
        final Object callback;
        final Method resumeMethod;
        final Object pauseTarget;
        final Method pauseMethod;
        final Object notifyTarget;
        final Method notifyMethod;

        Entry(Object cb) throws Exception {
            this.callback = cb;
            this.resumeMethod = cb.getClass().getMethod("a", int.class, String.class, String.class);
            Field bf = cb.getClass().getField("b");
            this.pauseTarget = bf.get(cb);
            this.pauseMethod = this.pauseTarget.getClass().getMethod("b", int.class, String.class, String.class);
            Field af = cb.getClass().getField("a");
            this.notifyTarget = af.get(cb);
            this.notifyMethod = this.notifyTarget.getClass().getMethod("P", String.class);
        }

        void onResume(String pkg, String cls) {
            try { resumeMethod.invoke(callback, 0, pkg, cls); } catch (Throwable t) { Log.w(TAG, "resume invoke err", t); }
        }

        void onPause(String pkg, String cls) {
            try {
                pauseMethod.invoke(pauseTarget, 0, pkg, cls);
                notifyMethod.invoke(notifyTarget, pkg);
            } catch (Throwable t) { Log.w(TAG, "pause invoke err", t); }
        }
    }

    private static final Map<Object, Entry> sEntries = new HashMap<>();
    private static Context sCtx;
    private static HandlerThread sThread;
    private static Handler sHandler;
    private static long sLastEventTs = 0L;
    private static final java.util.Set<String> sSeenAtMaxTs = new java.util.HashSet<>();
    private static boolean sRunning = false;

    private static final Runnable sPollTask = new Runnable() {
        @Override
        public void run() {
            pollOnce();
            synchronized (sEntries) {
                if (!sEntries.isEmpty() && sHandler != null) {
                    sHandler.postDelayed(this, POLL_MS);
                } else {
                    sRunning = false;
                }
            }
        }
    };

    public static void register(Object key, Object callback) {
        register(null, key, callback);
    }

    public static void register(Context ctx, Object key, Object callback) {
        if (key == null || callback == null) return;
        Context app = RoutinesCompat.resolveContext(ctx);
        if (app == null) return;
        try {
            Entry e = new Entry(callback);
            synchronized (sEntries) {
                sCtx = app;
                sEntries.put(key, e);
                if (sThread == null) {
                    sThread = new HandlerThread("AppWatcherRuntime");
                    sThread.start();
                    sHandler = new Handler(sThread.getLooper());
                }
                if (!sRunning) {
                    sLastEventTs = System.currentTimeMillis() - 3000L;
                    sRunning = true;
                    sHandler.post(sPollTask);
                }
            }
            Log.i(TAG, "Registered AppWatcher entry key=" + key);
        } catch (Throwable t) {
            Log.w(TAG, "register failed", t);
        }
    }

    public static void unregister(Object key) {
        if (key == null) return;
        synchronized (sEntries) {
            sEntries.remove(key);
            if (sEntries.isEmpty()) {
                sRunning = false;
                if (sHandler != null) sHandler.removeCallbacks(sPollTask);
            }
        }
        Log.i(TAG, "Unregistered AppWatcher entry key=" + key);
    }

    private static void pollOnce() {
        Context ctx;
        ArrayList<Entry> list;
        long start;
        synchronized (sEntries) {
            if (sEntries.isEmpty() || sCtx == null) return;
            ctx = sCtx;
            list = new ArrayList<>(sEntries.values());
            start = sLastEventTs > 0 ? sLastEventTs : (System.currentTimeMillis() - 3000L);
        }
        try {
            UsageStatsManager usm = (UsageStatsManager) ctx.getSystemService(Context.USAGE_STATS_SERVICE);
            if (usm == null) return;
            long now = System.currentTimeMillis();
            if (now <= start) return;
            UsageEvents evs = usm.queryEvents(start, now);
            if (evs == null) return;
            UsageEvents.Event ev = new UsageEvents.Event();
            long maxTs = start;
            java.util.HashSet<String> maxKeys = new java.util.HashSet<>();
            while (evs.hasNextEvent()) {
                evs.getNextEvent(ev);
                int t = ev.getEventType();
                if (t != UsageEvents.Event.ACTIVITY_RESUMED && t != UsageEvents.Event.ACTIVITY_PAUSED) continue;
                String pkg = ev.getPackageName();
                if (pkg == null || pkg.isEmpty()) continue;
                long ts = ev.getTimeStamp();
                String cls = ev.getClassName() != null ? ev.getClassName() : "";
                String k = ts + ":" + t + ":" + pkg + ":" + cls;
                synchronized (sEntries) {
                    if (ts < sLastEventTs) continue;
                    if (ts == sLastEventTs && sSeenAtMaxTs.contains(k)) continue;
                }
                if (ts > maxTs) {
                    maxTs = ts;
                    maxKeys.clear();
                    maxKeys.add(k);
                } else if (ts == maxTs) {
                    maxKeys.add(k);
                }
                if (t == UsageEvents.Event.ACTIVITY_RESUMED) {
                    Log.i(TAG, "Event RESUME pkg=" + pkg + " cls=" + cls);
                    for (Entry e : list) e.onResume(pkg, cls);
                } else {
                    Log.i(TAG, "Event PAUSE pkg=" + pkg + " cls=" + cls);
                    for (Entry e : list) e.onPause(pkg, cls);
                }
            }
            synchronized (sEntries) {
                if (maxTs > sLastEventTs) {
                    sLastEventTs = maxTs;
                    sSeenAtMaxTs.clear();
                    sSeenAtMaxTs.addAll(maxKeys);
                } else if (maxTs == sLastEventTs && !maxKeys.isEmpty()) {
                    sSeenAtMaxTs.addAll(maxKeys);
                }
            }
        } catch (Throwable t) {
            Log.w(TAG, "pollOnce err", t);
        }
    }
}
"""
    with open(os.path.join(pkg_dir, "AppWatcherRuntime.java"), "w", encoding="utf-8") as f:
        f.write(app_watcher_code)

    event_deleg_code = r"""package port.samsung;

import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.database.ContentObserver;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.telephony.TelephonyManager;
import android.util.Log;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

public final class EventDelegationRuntime {
    private static final String TAG = "EventDelegationRuntime";
    private static final Map<PendingIntent, BroadcastReceiver> sReceivers = new HashMap<>();
    private static final Map<PendingIntent, ContentObserver> sObservers = new HashMap<>();
    private static final Map<PendingIntent, Uri> sObserverUris = new HashMap<>();
    private static final Map<PendingIntent, Long> sLastUriDispatchMs = new HashMap<>();
    private static final Map<PendingIntent, BroadcastReceiver> sCustomReceivers = new HashMap<>();
    private static Context sLastCtx;

    private static void sendPendingIntent(Context ctx, PendingIntent pi, Intent fillIn, final String label) {
        try {
            pi.send(ctx, 0, fillIn, new PendingIntent.OnFinished() {
                @Override
                public void onSendFinished(PendingIntent pendingIntent, Intent intent, int resultCode, String resultData, Bundle resultExtras) {
                    Log.i(TAG, "PI delivered [" + label + "] code=" + resultCode);
                }
            }, null);
        } catch (Throwable t) {
            Log.w(TAG, "PI send failed [" + label + "]", t);
        }
    }

    public static int getCount() {
        synchronized (sReceivers) {
            return sReceivers.size() + sObservers.size() + sCustomReceivers.size();
        }
    }

    public static void registerPendingIntent(Context ctx, IntentFilter filter, final PendingIntent pi, int flags, List allowPkgs) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || filter == null || pi == null) return;
        sLastCtx = c;
        unregisterPendingIntent(c, filter, pi);
        final boolean hasSecBat = filter.hasAction("com.samsung.server.BatteryService.action.SEC_BATTERY_EVENT");
        IntentFilter realFilter = new IntentFilter(filter);
        if (hasSecBat && !realFilter.hasAction(Intent.ACTION_BATTERY_CHANGED)) {
            realFilter.addAction(Intent.ACTION_BATTERY_CHANGED);
        }
        BroadcastReceiver rcv = new BroadcastReceiver() {
            String lastBatSig = "";
            @Override
            public void onReceive(Context context, Intent intent) {
                try {
                    Intent sendIntent = intent != null ? intent : new Intent();
                    if (hasSecBat && Intent.ACTION_BATTERY_CHANGED.equals(sendIntent.getAction())) {
                        int plugged = sendIntent.getIntExtra(android.os.BatteryManager.EXTRA_PLUGGED, 0);
                        int status = sendIntent.getIntExtra(android.os.BatteryManager.EXTRA_STATUS, -1);
                        String sig = plugged + ":" + status;
                        if (sig.equals(lastBatSig)) return;
                        lastBatSig = sig;
                        sendIntent = RoutinesCompat.buildSecBatteryIntent(sendIntent);
                    }
                    sendPendingIntent(context, pi, sendIntent, "bc:" + sendIntent.getAction());
                } catch (Throwable t) {
                    Log.w(TAG, "PendingIntent broadcast forward err", t);
                }
            }
        };
        try {
            c.registerReceiver(rcv, realFilter, 2);
            synchronized (sReceivers) {
                sReceivers.put(pi, rcv);
            }
            Log.i(TAG, "Registered PendingIntent receiver actions=" + filter.countActions() + " secBat=" + hasSecBat);
        } catch (Throwable t) {
            Log.w(TAG, "registerPendingIntent failed", t);
        }
    }

    public static void unregisterPendingIntent(Context ctx, IntentFilter filter, PendingIntent pi) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || pi == null) return;
        BroadcastReceiver rcv;
        synchronized (sReceivers) {
            rcv = sReceivers.remove(pi);
        }
        if (rcv != null) {
            try { c.unregisterReceiver(rcv); } catch (Throwable ignored) {}
        }
    }

    private static void deliverContentUri(Context c, PendingIntent pi, Uri targetUri, String src) {
        long now = android.os.SystemClock.uptimeMillis();
        synchronized (sObservers) {
            Long prev = sLastUriDispatchMs.get(pi);
            if (prev != null && (now - prev) < 60L) return;
            sLastUriDispatchMs.put(pi, now);
        }
        Log.i(TAG, "ContentUri trigger (" + src + ") uri=" + targetUri);
        Intent i = new Intent();
        i.setData(targetUri);
        i.putExtra("uri", targetUri.toString());
        sendPendingIntent(c, pi, i, "uri:" + src);
    }

    public static void dispatchContentUri(final Uri changedUri) {
        if (changedUri == null) return;
        final Context c = RoutinesCompat.resolveContext(sLastCtx);
        if (c == null) return;
        final java.util.ArrayList<Map.Entry<PendingIntent, Uri>> matches = new java.util.ArrayList<>();
        String changedStr = changedUri.toString();
        synchronized (sObservers) {
            for (Map.Entry<PendingIntent, Uri> e : sObserverUris.entrySet()) {
                Uri reg = e.getValue();
                if (reg != null && (changedStr.equals(reg.toString()) || changedStr.startsWith(reg.toString()))) {
                    matches.add(new java.util.AbstractMap.SimpleEntry<>(e.getKey(), changedUri));
                }
            }
        }
        if (matches.isEmpty()) return;
        new Handler(Looper.getMainLooper()).post(new Runnable() {
            @Override
            public void run() {
                for (Map.Entry<PendingIntent, Uri> m : matches) {
                    deliverContentUri(c, m.getKey(), m.getValue(), "notifyChange");
                }
            }
        });
    }

    public static void registerContentUri(Context ctx, final Uri uri, final PendingIntent pi) {
        final Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || uri == null || pi == null) return;
        sLastCtx = c;
        unregisterContentUri(c, uri, pi);
        ContentObserver obs = new ContentObserver(new Handler(Looper.getMainLooper())) {
            @Override
            public void onChange(boolean selfChange) {
                onChange(selfChange, uri);
            }
            @Override
            public void onChange(boolean selfChange, Uri changedUri) {
                deliverContentUri(c, pi, changedUri != null ? changedUri : uri, "ContentObserver");
            }
        };
        try {
            c.getContentResolver().registerContentObserver(uri, true, obs);
            synchronized (sObservers) {
                sObservers.put(pi, obs);
                sObserverUris.put(pi, uri);
            }
            Log.i(TAG, "Registered ContentUri=" + uri);
        } catch (Throwable t) {
            Log.w(TAG, "registerContentUri failed uri=" + uri, t);
        }
    }

    public static void unregisterContentUri(Context ctx, Uri uri, PendingIntent pi) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || pi == null) return;
        ContentObserver obs;
        synchronized (sObservers) {
            obs = sObservers.remove(pi);
            sObserverUris.remove(pi);
            sLastUriDispatchMs.remove(pi);
        }
        if (obs != null) {
            try { c.getContentResolver().unregisterContentObserver(obs); } catch (Throwable ignored) {}
        }
    }

    public static void registerCustomEvent(Context ctx, String event, final PendingIntent pi, Bundle bundle) {
        final Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || event == null || pi == null) return;
        unregisterCustomEvent(c, event, pi, bundle);
        if ("monitor_call_state".equals(event)) {
            BroadcastReceiver rcv = new BroadcastReceiver() {
                @Override
                public void onReceive(Context context, Intent intent) {
                    if (intent == null) return;
                    String stateStr = intent.getStringExtra(TelephonyManager.EXTRA_STATE);
                    if (stateStr == null) return;
                    int cs = 0;
                    if (TelephonyManager.EXTRA_STATE_RINGING.equals(stateStr)) cs = 1;
                    else if (TelephonyManager.EXTRA_STATE_OFFHOOK.equals(stateStr)) cs = 2;
                    @SuppressWarnings("deprecation")
                    String num = intent.getStringExtra(TelephonyManager.EXTRA_INCOMING_NUMBER);
                    Intent out = new Intent();
                    out.putExtra("call_state", cs);
                    out.putExtra("phone_number", num != null ? num : "");
                    try {
                        pi.send(context, 0, out);
                    } catch (Throwable t) {
                        Log.w(TAG, "call_state send err", t);
                    }
                }
            };
            try {
                c.registerReceiver(rcv, new IntentFilter(TelephonyManager.ACTION_PHONE_STATE_CHANGED), 2);
                synchronized (sCustomReceivers) { sCustomReceivers.put(pi, rcv); }
                Log.i(TAG, "Registered monitor_call_state");
            } catch (Throwable t) {
                Log.w(TAG, "register monitor_call_state failed", t);
            }
        } else if ("monitor_package_state".equals(event)) {
            BroadcastReceiver rcv = new BroadcastReceiver() {
                @Override
                public void onReceive(Context context, Intent intent) {
                    if (intent == null) return;
                    String act = intent.getAction();
                    String pkg = intent.getData() != null ? intent.getData().getSchemeSpecificPart() : "";
                    String st = Intent.ACTION_PACKAGE_ADDED.equals(act) ? "package_added"
                            : (Intent.ACTION_PACKAGE_REMOVED.equals(act) ? "package_removed" : "package_modified");
                    Intent out = new Intent();
                    out.putExtra("package_name", pkg != null ? pkg : "");
                    out.putExtra("package_state", st);
                    try { pi.send(context, 0, out); } catch (Throwable ignored) {}
                }
            };
            try {
                IntentFilter pf = new IntentFilter();
                pf.addAction(Intent.ACTION_PACKAGE_ADDED);
                pf.addAction(Intent.ACTION_PACKAGE_CHANGED);
                pf.addAction(Intent.ACTION_PACKAGE_REMOVED);
                pf.addDataScheme("package");
                c.registerReceiver(rcv, pf, 2);
                synchronized (sCustomReceivers) { sCustomReceivers.put(pi, rcv); }
                Log.i(TAG, "Registered monitor_package_state");
            } catch (Throwable t) {
                Log.w(TAG, "register monitor_package_state failed", t);
            }
        }
    }

    public static void unregisterCustomEvent(Context ctx, String event, PendingIntent pi, Bundle bundle) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || pi == null) return;
        BroadcastReceiver rcv;
        synchronized (sCustomReceivers) {
            rcv = sCustomReceivers.remove(pi);
        }
        if (rcv != null) {
            try { c.unregisterReceiver(rcv); } catch (Throwable ignored) {}
        }
    }

    public static void unregisterAll(Context ctx) {
        Context c = RoutinesCompat.resolveContext(ctx);
        synchronized (sReceivers) {
            if (c != null) {
                for (BroadcastReceiver r : sReceivers.values()) {
                    try { c.unregisterReceiver(r); } catch (Throwable ignored) {}
                }
            }
            sReceivers.clear();
        }
        synchronized (sObservers) {
            if (c != null) {
                for (ContentObserver o : sObservers.values()) {
                    try { c.getContentResolver().unregisterContentObserver(o); } catch (Throwable ignored) {}
                }
            }
            sObservers.clear();
        }
        synchronized (sCustomReceivers) {
            if (c != null) {
                for (BroadcastReceiver r : sCustomReceivers.values()) {
                    try { c.unregisterReceiver(r); } catch (Throwable ignored) {}
                }
            }
            sCustomReceivers.clear();
        }
    }
}
"""
    with open(os.path.join(pkg_dir, "EventDelegationRuntime.java"), "w", encoding="utf-8") as f:
        f.write(event_deleg_code)

    geofence_code = r"""package port.samsung;

import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.net.wifi.ScanResult;
import android.net.wifi.WifiInfo;
import android.net.wifi.WifiManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.Looper;
import android.util.Log;
import com.samsung.android.location.SemAddRemoveGeofenceResult;
import com.samsung.android.location.SemGeopointGeofence;
import com.samsung.android.location.SemGeopointGeofenceResult;
import com.samsung.android.location.SemLocationListener;
import com.samsung.android.location.SemLocationManager;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public final class GeofenceRuntime {
    private static final String TAG = "GeofenceRuntime";
    private static final long POLL_MS = 10000L;

    private static final class FenceEntry {
        final SemGeopointGeofence geo;
        final PendingIntent pi;
        int lastState = 0; // 0=unknown, 1=enter, 2=exit

        FenceEntry(SemGeopointGeofence g, PendingIntent p) {
            this.geo = g;
            this.pi = p;
        }
    }

    private static final Map<String, FenceEntry> sFences = new HashMap<>();
    private static final Map<SemLocationListener, LocationListener> sListeners = new HashMap<>();
    private static Context sCtx;
    private static HandlerThread sThread;
    private static Handler sHandler;
    private static boolean sRunning = false;

    private static final Runnable sPollTask = new Runnable() {
        @Override
        public void run() {
            evaluateAll();
            synchronized (sFences) {
                if (!sFences.isEmpty() && sHandler != null) {
                    sHandler.postDelayed(this, POLL_MS);
                } else {
                    sRunning = false;
                }
            }
        }
    };

    public static SemAddRemoveGeofenceResult fillResult(List ids, int code) {
        SemAddRemoveGeofenceResult res = new SemAddRemoveGeofenceResult();
        res.hash = new HashMap();
        if (ids != null) {
            for (Object id : ids) {
                if (id != null) res.hash.put(String.valueOf(id), Integer.valueOf(code));
            }
        }
        return res;
    }

    public static int addGeofence(Context ctx, SemGeopointGeofence geo, PendingIntent pi) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (geo == null || pi == null || c == null) return SemLocationManager.ERROR_ILLEGAL_ARGUMENT;
        synchronized (sFences) {
            sCtx = c;
            String id = geo.getRequestId();
            if (id == null || id.isEmpty()) id = "geo_" + System.currentTimeMillis();
            sFences.put(id, new FenceEntry(geo, pi));
            ensureLoopLocked();
        }
        Log.i(TAG, "addGeofence id=" + geo.getRequestId() + " lat=" + geo.getLatitude() + " lon=" + geo.getLongitude() + " r=" + geo.getRadius());
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static SemAddRemoveGeofenceResult addGeofenceList(Context ctx, List geos, PendingIntent pi) {
        SemAddRemoveGeofenceResult res = new SemAddRemoveGeofenceResult();
        res.hash = new HashMap();
        if (geos == null) return res;
        for (Object obj : geos) {
            if (obj instanceof SemGeopointGeofence) {
                SemGeopointGeofence g = (SemGeopointGeofence) obj;
                int code = addGeofence(ctx, g, pi);
                res.hash.put(g.getRequestId(), Integer.valueOf(code));
            }
        }
        return res;
    }

    public static int removeGeofence(String id) {
        if (id == null) return SemLocationManager.OPERATION_SUCCESS;
        synchronized (sFences) {
            sFences.remove(id);
            stopLoopIfEmptyLocked();
        }
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static int removeGeofence(PendingIntent pi) {
        if (pi == null) return SemLocationManager.OPERATION_SUCCESS;
        synchronized (sFences) {
            Iterator<Map.Entry<String, FenceEntry>> it = sFences.entrySet().iterator();
            while (it.hasNext()) {
                if (pi.equals(it.next().getValue().pi)) it.remove();
            }
            stopLoopIfEmptyLocked();
        }
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static SemAddRemoveGeofenceResult removeGeofences(List ids) {
        SemAddRemoveGeofenceResult res = new SemAddRemoveGeofenceResult();
        res.hash = new HashMap();
        if (ids != null) {
            synchronized (sFences) {
                for (Object idObj : ids) {
                    if (idObj != null) {
                        String id = String.valueOf(idObj);
                        sFences.remove(id);
                        res.hash.put(id, Integer.valueOf(SemLocationManager.OPERATION_SUCCESS));
                    }
                }
                stopLoopIfEmptyLocked();
            }
        }
        return res;
    }

    private static void ensureLoopLocked() {
        if (sThread == null) {
            sThread = new HandlerThread("GeofenceRuntime");
            sThread.start();
            sHandler = new Handler(sThread.getLooper());
        }
        if (!sRunning) {
            sRunning = true;
            sHandler.postDelayed(sPollTask, 500L);
        }
    }

    private static void stopLoopIfEmptyLocked() {
        if (sFences.isEmpty()) {
            sRunning = false;
            if (sHandler != null) sHandler.removeCallbacks(sPollTask);
        }
    }

    private static Location getBestLastLocation(Context ctx) {
        try {
            LocationManager lm = (LocationManager) ctx.getSystemService(Context.LOCATION_SERVICE);
            if (lm == null) return null;
            Location best = null;
            for (String p : lm.getProviders(true)) {
                try {
                    Location l = lm.getLastKnownLocation(p);
                    if (l != null && (best == null || l.getTime() > best.getTime())) {
                        best = l;
                    }
                } catch (SecurityException ignored) {}
            }
            return best;
        } catch (Throwable ignored) {
            return null;
        }
    }

    private static String getConnectedBssid(Context ctx) {
        try {
            WifiManager wm = (WifiManager) ctx.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            if (wm == null) return "";
            WifiInfo wi = wm.getConnectionInfo();
            String b = wi != null ? wi.getBSSID() : null;
            return b != null ? b.toLowerCase(Locale.US) : "";
        } catch (Throwable ignored) {
            return "";
        }
    }

    private static boolean matchesWifi(Context ctx, String[] bssids) {
        if (bssids == null || bssids.length == 0) return false;
        String conn = getConnectedBssid(ctx);
        for (String target : bssids) {
            if (target != null && !target.isEmpty() && target.equalsIgnoreCase(conn)) return true;
        }
        try {
            WifiManager wm = (WifiManager) ctx.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            List<ScanResult> scans = wm != null ? wm.getScanResults() : null;
            if (scans != null) {
                for (ScanResult sr : scans) {
                    if (sr == null || sr.BSSID == null) continue;
                    for (String target : bssids) {
                        if (target != null && !target.isEmpty() && target.equalsIgnoreCase(sr.BSSID)) return true;
                    }
                }
            }
        } catch (Throwable ignored) {}
        return false;
    }

    private static void evaluateAll() {
        Context ctx;
        ArrayList<FenceEntry> entries;
        synchronized (sFences) {
            if (sFences.isEmpty() || sCtx == null) return;
            ctx = sCtx;
            entries = new ArrayList<>(sFences.values());
        }
        Location loc = getBestLastLocation(ctx);
        for (FenceEntry fe : entries) {
            boolean inside = false;
            boolean hasSignal = false;
            String[] bssids = fe.geo.getWifiBssidList();
            if (bssids != null && bssids.length > 0) {
                hasSignal = true;
                if (matchesWifi(ctx, bssids)) inside = true;
            }
            if (!inside && loc != null && (fe.geo.getLatitude() != 0.0 || fe.geo.getLongitude() != 0.0)) {
                hasSignal = true;
                float[] d = new float[1];
                Location.distanceBetween(loc.getLatitude(), loc.getLongitude(), fe.geo.getLatitude(), fe.geo.getLongitude(), d);
                if (d[0] <= Math.max(fe.geo.getRadius(), 50)) inside = true;
            }
            if (!hasSignal) continue;
            int newState = inside ? SemLocationManager.GEOFENCE_ENTER : SemLocationManager.GEOFENCE_EXIT;
            if (newState != fe.lastState) {
                fe.lastState = newState;
                int dir = fe.geo.getMonitoringDirection();
                if (dir == 0 || (dir & newState) != 0) {
                    fireGeofence(ctx, fe, newState, loc);
                }
            }
        }
    }

    private static void fireGeofence(Context ctx, FenceEntry fe, int transition, Location loc) {
        try {
            String reqId = fe.geo.getRequestId();
            Location outLoc = loc != null ? loc : new Location("geofence");
            if (loc == null) {
                outLoc.setLatitude(fe.geo.getLatitude());
                outLoc.setLongitude(fe.geo.getLongitude());
            }
            Intent i = new Intent();
            Bundle b = new Bundle();
            b.putString(SemGeopointGeofenceResult.PREFIX_LOCATION_IDS + "0", reqId);
            b.putInt(SemGeopointGeofenceResult.PREFIX_DIRECTION + "0", transition);
            b.putParcelable(SemGeopointGeofenceResult.PREFIX_LOCATION_LOCATIONS + "0", outLoc);
            i.putExtra(SemGeopointGeofenceResult.KEY_BUNDLE_OF_GEOFENCE_RESULTS, b);
            i.putExtra(SemLocationManager.GEOFENCE_REQUEST_ID, reqId);
            i.putExtra(SemLocationManager.GEOFENCE_TRANSITION, transition);
            i.putExtra(SemLocationManager.GEOFENCE_LOCATION, outLoc);
            try {
                i.putExtra("_id", Integer.parseInt(reqId));
            } catch (NumberFormatException ignored) {}
            fe.pi.send(ctx, 0, i);
            Log.i(TAG, "Fired geofence reqId=" + reqId + " transition=" + transition);
        } catch (Throwable t) {
            Log.w(TAG, "fireGeofence err", t);
        }
    }

    public static SemGeopointGeofenceResult createResultFrom(Intent intent) {
        if (intent == null) return null;
        SemGeopointGeofenceResult res = new SemGeopointGeofenceResult();
        res.locations = new HashMap();
        res.transitions = new HashMap();
        Bundle b = intent.getBundleExtra(SemGeopointGeofenceResult.KEY_BUNDLE_OF_GEOFENCE_RESULTS);
        if (b != null) {
            int idx = 0;
            while (b.containsKey(SemGeopointGeofenceResult.PREFIX_LOCATION_IDS + idx)) {
                String id = b.getString(SemGeopointGeofenceResult.PREFIX_LOCATION_IDS + idx);
                int tr = b.getInt(SemGeopointGeofenceResult.PREFIX_DIRECTION + idx, SemGeopointGeofenceResult.TRANSITION_DOES_NOT_EXIST);
                Location loc = b.getParcelable(SemGeopointGeofenceResult.PREFIX_LOCATION_LOCATIONS + idx);
                if (id != null) {
                    res.transitions.put(id, Integer.valueOf(tr));
                    if (loc != null) res.locations.put(id, loc);
                }
                idx++;
            }
        }
        String singleId = intent.getStringExtra(SemLocationManager.GEOFENCE_REQUEST_ID);
        if (singleId != null && !res.transitions.containsKey(singleId)) {
            int tr = intent.getIntExtra(SemLocationManager.GEOFENCE_TRANSITION, SemGeopointGeofenceResult.TRANSITION_DOES_NOT_EXIST);
            Location loc = intent.getParcelableExtra(SemLocationManager.GEOFENCE_LOCATION);
            res.transitions.put(singleId, Integer.valueOf(tr));
            if (loc != null) res.locations.put(singleId, loc);
        }
        return res;
    }

    public static int requestSingleLocation(Context ctx, int accuracy, int timeout, boolean addressNeeded, final PendingIntent pi) {
        final Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || pi == null) return SemLocationManager.ERROR_ILLEGAL_ARGUMENT;
        Location loc = getBestLastLocation(c);
        if (loc != null) {
            try {
                Intent i = new Intent();
                i.putExtra(SemLocationManager.CURRENT_LOCATION, loc);
                pi.send(c, 0, i);
                return SemLocationManager.OPERATION_SUCCESS;
            } catch (Throwable ignored) {}
        }
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static int requestSingleLocation(Context ctx, int accuracy, int timeout, boolean addressNeeded, final SemLocationListener listener) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || listener == null) return SemLocationManager.ERROR_ILLEGAL_ARGUMENT;
        Location loc = getBestLastLocation(c);
        if (loc != null) {
            try { listener.onLocationChanged(loc); } catch (Throwable ignored) {}
            return SemLocationManager.OPERATION_SUCCESS;
        }
        try {
            final LocationManager lm = (LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
            if (lm != null && lm.isProviderEnabled(LocationManager.FUSED_PROVIDER)) {
                lm.getCurrentLocation(LocationManager.FUSED_PROVIDER, null, c.getMainExecutor(), new java.util.function.Consumer<Location>() {
                    @Override
                    public void accept(Location l) {
                        if (l != null) {
                            try { listener.onLocationChanged(l); } catch (Throwable ignored) {}
                        }
                    }
                });
            }
        } catch (Throwable ignored) {}
        return SemLocationManager.OPERATION_SUCCESS;
    }

    public static int requestLocationUpdates(Context ctx, boolean isHighAccuracy, final SemLocationListener listener) {
        Context c = RoutinesCompat.resolveContext(ctx);
        if (c == null || listener == null) return SemLocationManager.ERROR_ILLEGAL_ARGUMENT;
        try {
            LocationManager lm = (LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
            if (lm == null) return SemLocationManager.ERROR_LOCATION_CURRENTLY_UNAVAILABLE;
            LocationListener ll = new LocationListener() {
                @Override
                public void onLocationChanged(Location l) {
                    if (l != null) {
                        try { listener.onLocationChanged(l); } catch (Throwable ignored) {}
                    }
                }
            };
            String prov = lm.isProviderEnabled(LocationManager.FUSED_PROVIDER) ? LocationManager.FUSED_PROVIDER : LocationManager.NETWORK_PROVIDER;
            lm.requestLocationUpdates(prov, 5000L, 10f, ll, Looper.getMainLooper());
            synchronized (sListeners) { sListeners.put(listener, ll); }
            return SemLocationManager.OPERATION_SUCCESS;
        } catch (Throwable t) {
            Log.w(TAG, "requestLocationUpdates err", t);
            return SemLocationManager.ERROR_LOCATION_CURRENTLY_UNAVAILABLE;
        }
    }

    public static int removeLocationUpdates(SemLocationListener listener) {
        if (listener == null) return SemLocationManager.OPERATION_SUCCESS;
        LocationListener ll;
        synchronized (sListeners) { ll = sListeners.remove(listener); }
        Context c = RoutinesCompat.resolveContext(null);
        if (ll != null && c != null) {
            try {
                LocationManager lm = (LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
                if (lm != null) lm.removeUpdates(ll);
            } catch (Throwable ignored) {}
        }
        return SemLocationManager.OPERATION_SUCCESS;
    }
}
"""
    with open(os.path.join(pkg_dir, "GeofenceRuntime.java"), "w", encoding="utf-8") as f:
        f.write(geofence_code)



def write_aosp_inner_shims(inner_src_dir, fdefs):
    """Compile inner classes of AOSP classes (like VibrationEffect$SemMagnitudeType) inside minimal outer shells,
    then copy ONLY the $Inner.class files (never the AOSP outer .class!)."""
    # 1. android.os.VibrationEffect$SemMagnitudeType
    p1 = os.path.join(inner_src_dir, "android", "os")
    os.makedirs(p1, exist_ok=True)
    with open(os.path.join(p1, "VibrationEffect.java"), "w", encoding="utf-8") as f:
        f.write("""package android.os;
public abstract class VibrationEffect {
    public enum SemMagnitudeType {
        TYPE_TOUCH,
        TYPE_NOTIFICATION,
        TYPE_CALL,
        TYPE_MAX,
        TYPE_MIN,
        TYPE_EXTRA,
        TYPE_FORCE
    }
}
""")
    # 2. android.app.Activity$SemTranslucentConversionListener
    p2 = os.path.join(inner_src_dir, "android", "app")
    os.makedirs(p2, exist_ok=True)
    with open(os.path.join(p2, "Activity.java"), "w", encoding="utf-8") as f:
        f.write("""package android.app;
public class Activity {
    public interface SemTranslucentConversionListener {
        void onTranslucentConversionCompleted(boolean drawComplete);
    }
}
""")
    # 3. android.app.ActivityManager$SemProcessListener & SemActivityControllerListener
    with open(os.path.join(p2, "ActivityManager.java"), "w", encoding="utf-8") as f:
        f.write("""package android.app;
public class ActivityManager {
    public interface SemProcessListener {
        void onForegroundActivitiesChanged(int pid, int uid, boolean foregroundActivities);
        void onProcessDied(int pid, int uid);
    }
    public interface SemActivityControllerListener {
        boolean onActivityStarting(android.content.Intent intent, String pkg);
        boolean onActivityResuming(String pkg);
        boolean onAppCrashed(String processName, int pid, String shortMsg, String longMsg, long timeMillis, String stackTrace);
        int onAppEarlyNotResponding(String processName, int pid, String annotation);
        int onAppNotResponding(String processName, int pid, String processStats);
        int onSystemNotResponding(String msg);
    }
}
""")
    # 4. android.widget.SeekBar$SemOnSeekBarHoverListener
    p3 = os.path.join(inner_src_dir, "android", "widget")
    os.makedirs(p3, exist_ok=True)
    with open(os.path.join(p3, "SeekBar.java"), "w", encoding="utf-8") as f:
        f.write("""package android.widget;
public class SeekBar {
    public interface SemOnSeekBarHoverListener {
        void onStartTrackingHover(android.widget.SeekBar seekBar, int hoverLevel);
        void onStopTrackingHover(android.widget.SeekBar seekBar);
        void onHoverChanged(android.widget.SeekBar seekBar, int hoverLevel, boolean fromUser);
    }
}
""")


RICH_OVERRIDES = {
    "Lcom/samsung/android/feature/SemFloatingFeature;",
    "Lcom/samsung/android/feature/IFloatingFeature;",
    "Lcom/samsung/android/feature/FloatingFeature;",
    "Lcom/samsung/android/feature/SemCscFeature;",
    "Lcom/samsung/android/feature/SemCarrierFeature;",
    "Landroid/os/SemSystemProperties;",
    "Lcom/samsung/android/util/SemLog;",
    "Landroid/view/SemBlurInfo;",
    "Landroid/view/SemBlurInfo$Builder;",
    "Landroid/os/VibrationEffect$SemMagnitudeType;",
    "Landroid/app/Activity$SemTranslucentConversionListener;",
    "Landroid/app/ActivityManager$SemProcessListener;",
    "Landroid/app/ActivityManager$SemActivityControllerListener;",
    "Landroid/widget/SeekBar$SemOnSeekBarHoverListener;",
}

AOSP_SUPERCLASS_BODIES = {
    "Landroid/app/Service;": (
        "    @Override public android.os.IBinder onBind(android.content.Intent intent) { return null; }\n"
    ),
    "Landroid/content/BroadcastReceiver;": (
        "    @Override public void onReceive(android.content.Context context, android.content.Intent intent) {}\n"
    ),
    "Landroid/graphics/drawable/Drawable;": (
        "    @Override public void draw(android.graphics.Canvas canvas) {}\n"
        "    @Override public void setAlpha(int alpha) {}\n"
        "    @Override public void setColorFilter(android.graphics.ColorFilter colorFilter) {}\n"
        "    @Override public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }\n"
    ),
    "Landroid/widget/FrameLayout;": (
        "    public {simple}(android.content.Context ctx) { super(ctx); }\n"
        "    public {simple}(android.content.Context ctx, android.util.AttributeSet attrs) { super(ctx, attrs); }\n"
    ),
}

AOSP_IFACE_BODIES = {
    "Landroid/os/Parcelable;": (
        "    public int describeContents() { return 0; }\n"
        "    public void writeToParcel(android.os.Parcel dest, int flags) {}\n"
    ),
    "Landroid/os/IInterface;": (
        "    public android.os.IBinder asBinder() { return null; }\n"
    ),
    "Landroid/graphics/drawable/Animatable;": (
        "    public void start() {}\n"
        "    public void stop() {}\n"
        "    public boolean isRunning() { return false; }\n"
    ),
    "Ljava/lang/AutoCloseable;": (
        "    public void close() {}\n"
    ),
}


def generate_all_samsung_shims(dep, fdefs, aosp_classes):
    fconsts_path = os.path.join(WORK, "framework_constants.json")
    fconsts = {}
    if os.path.exists(fconsts_path):
        with open(fconsts_path, "r", encoding="utf-8") as f:
            fconsts = json.load(f)

    RICH_CLASS_CTORS = {
        ("Lcom/samsung/android/location/SemGeopointGeofence;", ("double", "double", "int", "java.lang.String")): "this.mLatitude = a0; this.mLongitude = a1; this.mRadius = a2; this.mRequestId = a3 != null ? a3 : \"\";",
        ("Lcom/samsung/android/desktopmode/SemDesktopModeState;", ()): "this.enabled = DISABLED; this.displayType = DISPLAY_TYPE_NONE; this.state = STATE_UNDEFINED;",
        ("Landroid/app/SemStatusBarManager;", ("android.content.Context",)): "this.mContext = a0;",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", ("android.content.Context",)): "this.mContext = a0;",
        ("Lcom/samsung/android/sepunion/SemCustomDumpManager;", ("android.content.Context",)): "this.mContext = a0;",
        ("Lcom/samsung/android/app/SemExecutableManager;", ("android.content.Context",)): "this.mContext = a0;",
    }

    RICH_CLASS_METHODS = {
        ("Lcom/samsung/android/location/SemGeopointGeofence;", "getLatitude", ()): "return this.mLatitude;",
        ("Lcom/samsung/android/location/SemGeopointGeofence;", "getLongitude", ()): "return this.mLongitude;",
        ("Lcom/samsung/android/location/SemGeopointGeofence;", "getRadius", ()): "return this.mRadius;",
        ("Lcom/samsung/android/location/SemGeopointGeofence;", "getRequestId", ()): "return this.mRequestId != null ? this.mRequestId : \"\";",
        ("Lcom/samsung/android/location/SemGeopointGeofence;", "getMonitoringDirection", ()): "return this.monitoringDirection;",
        ("Lcom/samsung/android/location/SemGeopointGeofence;", "setMonitoringDirection", ("int",)): "this.monitoringDirection = a0;",
        ("Lcom/samsung/android/location/SemGeopointGeofence;", "getWifiBssidList", ()): "return this.mWifiBssids;",
        ("Lcom/samsung/android/location/SemGeopointGeofence;", "setWifiBssids", ("java.lang.String[]",)): "this.mWifiBssids = a0;",
        ("Lcom/samsung/android/desktopmode/SemDesktopModeState;", "getEnabled", ()): "return this.enabled;",
        ("Lcom/samsung/android/desktopmode/SemDesktopModeState;", "getDisplayType", ()): "return this.displayType;",
        ("Lcom/samsung/android/desktopmode/SemDesktopModeState;", "getState", ()): "return this.state;",
        ("Lcom/samsung/android/desktopmode/SemDesktopModeManager;", "getDesktopModeState", ()): "return new SemDesktopModeState();",
        ("Landroid/app/SemStatusBarManager;", "collapsePanels", ()): "port.samsung.RoutinesCompat.collapsePanels(this.mContext);",
        ("Landroid/app/SemStatusBarManager;", "expandNotificationsPanel", ()): "port.samsung.RoutinesCompat.expandNotificationsPanel(this.mContext);",
        ("Landroid/app/SemStatusBarManager;", "expandQuickSettingsPanel", ()): "port.samsung.RoutinesCompat.expandQuickSettingsPanel(this.mContext);",
        ("Lcom/samsung/android/bluetooth/SemBluetoothCastAdapter;", "isBluetoothCastSupported", ()): "return false;",
        ("Landroid/bluetooth/SemBluetoothUuid;", "isUuidPresent", ("android.os.ParcelUuid[]", "android.os.ParcelUuid")): "if (a0 == null || a1 == null) return false; for (android.os.ParcelUuid u : a0) { if (a1.equals(u)) return true; } return false;",
        ("Lcom/samsung/android/hardware/display/SemColorDisplayManager;", "getInstance", ()): "return new SemColorDisplayManager();",
        ("Lcom/samsung/android/hardware/display/SemColorDisplayManager;", "setSaturationLevel", ("int",)): "return port.samsung.RoutinesCompat.setSaturationLevel(a0);",
        ("Lcom/samsung/android/game/SemGameManager;", "isAvailable", ()): "return true;",
        ("Lcom/samsung/android/game/SemGameManager;", "isGamePackage", ("java.lang.String",)): "return port.samsung.RoutinesCompat.isGamePackage(null, a0);",
        ("Lcom/samsung/android/game/SemGameManager;", "isForegroundGame", ()): "return port.samsung.RoutinesCompat.isForegroundGame(null);",
        ("Lcom/samsung/android/game/SemGameManager;", "getForegroundApp", ()): "return port.samsung.RoutinesCompat.getForegroundApp(null);",
        ("Lcom/samsung/android/location/SemLocationManager;", "isAvailable", ("int",)): "return a0 == 1 || a0 == 2;",
        ("Lcom/samsung/android/location/SemLocationManager;", "addGeofence", ("com.samsung.android.location.SemGeopointGeofence", "android.app.PendingIntent")): "return port.samsung.GeofenceRuntime.addGeofence(this.mContext, a0, a1);",
        ("Lcom/samsung/android/location/SemLocationManager;", "addGeofence", ("java.util.List", "android.app.PendingIntent")): "return port.samsung.GeofenceRuntime.addGeofenceList(this.mContext, a0, a1);",
        ("Lcom/samsung/android/location/SemLocationManager;", "removeGeofence", ("java.lang.String",)): "return port.samsung.GeofenceRuntime.removeGeofence(a0);",
        ("Lcom/samsung/android/location/SemLocationManager;", "removeGeofence", ("android.app.PendingIntent",)): "return port.samsung.GeofenceRuntime.removeGeofence(a0);",
        ("Lcom/samsung/android/location/SemLocationManager;", "removeGeofences", ("java.util.List",)): "return port.samsung.GeofenceRuntime.removeGeofences(a0);",
        ("Lcom/samsung/android/location/SemLocationManager;", "requestSingleLocation", ("int", "int", "boolean", "android.app.PendingIntent")): "return port.samsung.GeofenceRuntime.requestSingleLocation(this.mContext, a0, a1, a2, a3);",
        ("Lcom/samsung/android/location/SemLocationManager;", "requestSingleLocation", ("int", "int", "boolean", "com.samsung.android.location.SemLocationListener")): "return port.samsung.GeofenceRuntime.requestSingleLocation(this.mContext, a0, a1, a2, a3);",
        ("Lcom/samsung/android/location/SemLocationManager;", "requestLocationUpdates", ("boolean", "com.samsung.android.location.SemLocationListener")): "return port.samsung.GeofenceRuntime.requestLocationUpdates(this.mContext, a0, a1);",
        ("Lcom/samsung/android/location/SemLocationManager;", "removeLocationUpdates", ("com.samsung.android.location.SemLocationListener",)): "return port.samsung.GeofenceRuntime.removeLocationUpdates(a0);",
        ("Lcom/samsung/android/location/SemAddRemoveGeofenceResult;", "getResults", ()): "return this.hash != null ? this.hash : new java.util.HashMap();",
        ("Lcom/samsung/android/location/SemAddRemoveGeofenceResult;", "getResult", ("java.lang.String",)): "return (this.hash != null && this.hash.containsKey(a0)) ? ((Integer) this.hash.get(a0)).intValue() : ID_DOES_NOT_EXISTS;",
        ("Lcom/samsung/android/location/SemAddRemoveGeofenceResult;", "getRequestIds", ()): "return this.hash != null ? new java.util.ArrayList(this.hash.keySet()) : new java.util.ArrayList();",
        ("Lcom/samsung/android/location/SemAddRemoveGeofenceResult;", "getFailedRequestId", ()): "java.util.ArrayList out = new java.util.ArrayList(); if (this.hash != null) { for (Object k : this.hash.keySet()) { Object v = this.hash.get(k); if (v instanceof Integer && ((Integer) v).intValue() != 0) out.add(k); } } return out;",
        ("Lcom/samsung/android/location/SemAddRemoveGeofenceResult;", "fillResult", ("java.util.List", "int")): "return port.samsung.GeofenceRuntime.fillResult(a0, a1);",
        ("Lcom/samsung/android/location/SemGeopointGeofenceResult;", "createFrom", ("android.content.Intent",)): "return port.samsung.GeofenceRuntime.createResultFrom(a0);",
        ("Lcom/samsung/android/location/SemGeopointGeofenceResult;", "getGeofenceIds", ()): "return this.transitions != null ? new java.util.ArrayList(this.transitions.keySet()) : new java.util.ArrayList();",
        ("Lcom/samsung/android/location/SemGeopointGeofenceResult;", "getTransition", ("java.lang.String",)): "return (this.transitions != null && this.transitions.containsKey(a0)) ? ((Integer) this.transitions.get(a0)).intValue() : TRANSITION_DOES_NOT_EXIST;",
        ("Lcom/samsung/android/location/SemGeopointGeofenceResult;", "getLocation", ("java.lang.String",)): "return this.locations != null ? (android.location.Location) this.locations.get(a0) : null;",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "registerPendingIntent", ("android.content.IntentFilter", "android.app.PendingIntent", "int", "java.util.List")): "port.samsung.EventDelegationRuntime.registerPendingIntent(this.mContext, a0, a1, a2, a3);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "registerPendingIntent", ("android.content.IntentFilter", "android.app.PendingIntent", "int", "java.util.List", "java.lang.String", "int")): "port.samsung.EventDelegationRuntime.registerPendingIntent(this.mContext, a0, a1, a2, a3);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "unregisterPendingIntent", ("android.content.IntentFilter", "android.app.PendingIntent")): "port.samsung.EventDelegationRuntime.unregisterPendingIntent(this.mContext, a0, a1);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "unregisterPendingIntent", ("android.content.IntentFilter", "android.app.PendingIntent", "java.lang.String", "int")): "port.samsung.EventDelegationRuntime.unregisterPendingIntent(this.mContext, a0, a1);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "registerContentUri", ("android.net.Uri", "android.app.PendingIntent")): "port.samsung.EventDelegationRuntime.registerContentUri(this.mContext, a0, a1);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "registerContentUriAsUser", ("android.net.Uri", "android.app.PendingIntent", "java.lang.String", "int")): "port.samsung.EventDelegationRuntime.registerContentUri(this.mContext, a0, a1);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "unregisterContentUri", ("android.net.Uri", "android.app.PendingIntent")): "port.samsung.EventDelegationRuntime.unregisterContentUri(this.mContext, a0, a1);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "unregisterContentUriAsUser", ("android.net.Uri", "android.app.PendingIntent", "java.lang.String", "int")): "port.samsung.EventDelegationRuntime.unregisterContentUri(this.mContext, a0, a1);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "registerCustomEvent", ("java.lang.String", "android.app.PendingIntent", "android.os.Bundle")): "port.samsung.EventDelegationRuntime.registerCustomEvent(this.mContext, a0, a1, a2);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "registerCustomEventAsUser", ("java.lang.String", "android.app.PendingIntent", "android.os.Bundle", "java.lang.String", "int")): "port.samsung.EventDelegationRuntime.registerCustomEvent(this.mContext, a0, a1, a2);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "unregisterCustomEvent", ("java.lang.String", "android.app.PendingIntent", "android.os.Bundle")): "port.samsung.EventDelegationRuntime.unregisterCustomEvent(this.mContext, a0, a1, a2);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "unregisterCustomEventAsUser", ("java.lang.String", "android.app.PendingIntent", "android.os.Bundle", "java.lang.String", "int")): "port.samsung.EventDelegationRuntime.unregisterCustomEvent(this.mContext, a0, a1, a2);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "unregisterAll", ()): "port.samsung.EventDelegationRuntime.unregisterAll(this.mContext);",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "getNumPendingIntent", ("int",)): "return port.samsung.EventDelegationRuntime.getCount();",
        ("Lcom/samsung/android/sepunion/SemEventDelegationManager;", "getNumPendingIntentAsUser", ("int", "java.lang.String", "int")): "return port.samsung.EventDelegationRuntime.getCount();",
        ("Lcom/samsung/android/app/SemExecutableManager;", "getShortcuts", ("com.samsung.android.app.SemExecutableManager$ShortcutQuery", "android.os.UserHandle")): "return new java.util.ArrayList();",
        ("Lcom/samsung/android/app/SemExecutableManager;", "getShortcutIconDrawable", ("android.content.pm.ShortcutInfo", "int")): "return null;",
        ("Lcom/samsung/android/app/SemExecutableManager$ShortcutQuery;", "setQueryFlags", ("int",)): "this.mQueryFlags = a0;",
        ("Lcom/samsung/android/app/SemExecutableManager$ShortcutQuery;", "setPackage", ("java.lang.String",)): "this.mPackage = a0;",
    }

    RICH_CLASS_STATIC = {
        ("Lcom/samsung/android/bluetooth/SemBluetoothCastAdapter;", "isBluetoothCastSupported"),
        ("Landroid/bluetooth/SemBluetoothUuid;", "isUuidPresent"),
        ("Lcom/samsung/android/game/SemGameManager;", "isGamePackage"),
        ("Lcom/samsung/android/location/SemAddRemoveGeofenceResult;", "fillResult"),
        ("Lcom/samsung/android/location/SemGeopointGeofenceResult;", "createFrom"),
    }

    RICH_CLASS_FIELDS = {
        ("Landroid/bluetooth/SemBluetoothUuid;", "AUDIO_SINK"): 'android.os.ParcelUuid.fromString("0000110b-0000-1000-8000-00805f9b34fb")',
    }

    # Collect all external Samsung classes + their referenced methods/fields across all 37 apps
    all_sam_classes = set()
    ref_methods = defaultdict(set)
    ref_fields = defaultdict(set)
    for a in dep["apps"]:
        for c in a["ext_samsung_classes"]:
            all_sam_classes.add(c)
        for c, ms in a["ext_samsung_methods"].items():
            ref_methods[c].update(ms)
        for c, fs in a["ext_samsung_fields"].items():
            ref_fields[c].update(fs)

    # Also pull in parent Samsung superclasses & interfaces from fdefs
    queue = list(all_sam_classes)
    while queue:
        c = queue.pop()
        d = fdefs.get(c)
        if not d:
            continue
        sc = d.get("superclass")
        if sc and sc not in aosp_classes and sc != "Ljava/lang/Object;" and sc not in all_sam_classes:
            all_sam_classes.add(sc)
            queue.append(sc)
        for iface in d.get("interfaces", []):
            if iface not in aosp_classes and iface not in all_sam_classes:
                all_sam_classes.add(iface)
                queue.append(iface)

    # Ensure enclosing outer classes exist for nested Samsung classes
    enclosing_added = set()
    for c in list(all_sam_classes):
        if c in RICH_OVERRIDES:
            continue
        inner_part = c[1:-1]
        if "$" in inner_part:
            parts = inner_part.split("$")
            for k in range(1, len(parts)):
                outer = "L" + "$".join(parts[:k]) + ";"
                if outer not in aosp_classes and outer not in all_sam_classes:
                    enclosing_added.add(outer)
    all_sam_classes.update(enclosing_added)
    # Reflection-resolved inner classes used by Routines (e.g. SemExecutableManager$ShortcutQuery)
    shortcut_query_desc = "Lcom/samsung/android/app/SemExecutableManager$ShortcutQuery;"
    all_sam_classes.add("Lcom/samsung/android/app/SemExecutableManager;")
    all_sam_classes.add(shortcut_query_desc)
    ref_methods[shortcut_query_desc].update({
        "<init>()V",
        "setQueryFlags(I)V",
        "setPackage(Ljava/lang/String;)V",
    })
    ref_fields[shortcut_query_desc].update({
        "FLAG_MATCH_MANIFEST:I",
        "FLAG_MATCH_DYNAMIC:I",
        "FLAG_MATCH_PINNED:I",
        "FLAG_MATCH_CACHED:I",
        "FLAG_GET_KEY_FIELDS_ONLY:I",
        "mQueryFlags:I",
        "mPackage:Ljava/lang/String;",
    })
    ref_methods["Lcom/samsung/android/app/SemExecutableManager;"].update({
        "getShortcuts(Lcom/samsung/android/app/SemExecutableManager$ShortcutQuery;Landroid/os/UserHandle;)Ljava/util/List;",
        "getShortcutIconDrawable(Landroid/content/pm/ShortcutInfo;I)Landroid/graphics/drawable/Drawable;",
    })

    valid_types = aosp_classes | all_sam_classes | RICH_OVERRIDES

    # Group non-override classes by top-level class
    trees = defaultdict(dict)  # top_desc -> {full_desc: parts_from_top}
    for c in sorted(all_sam_classes):
        if c in RICH_OVERRIDES:
            continue
        if c in aosp_classes:
            continue
        raw = c[1:-1]
        top_raw = raw.split("$")[0]
        top_desc = "L" + top_raw + ";"
        if top_desc in aosp_classes:
            continue
        trees[top_desc][c] = raw.split("$")

    def render_class(cls_desc, simple_name, is_static_nested, children_map, indent=""):
        d = fdefs.get(cls_desc)
        flags = d["flags"] if d else 0
        is_iface = bool(flags & 0x0200)
        is_enum = bool(flags & 0x4000)

        # Infer interface if name looks like listener/callback/I* and not in fdefs
        if not d:
            if simple_name.endswith("Listener") or simple_name.endswith("Callback") or (
                simple_name.startswith("I") and len(simple_name) > 1 and simple_name[1].isupper()
            ):
                # Check if <init> is referenced — if <init> is referenced it's a class!
                if not any(m.startswith("<init>(") for m in ref_methods.get(cls_desc, ())):
                    is_iface = True

        # Superclass & interfaces
        sc = d["superclass"] if d else None
        if sc in (None, "Ljava/lang/Object;", "Ljava/lang/Enum;", "Landroid/media/audiofx/AudioEffect;"):
            sc = None
        if sc and sc not in valid_types:
            sc = None
        # Avoid extending a final/non-subclassable AOSP class
        if sc == "Landroid/widget/FrameLayout;" and is_iface:
            sc = None

        ifaces = []
        if d and not is_enum:
            for iface in d.get("interfaces", []):
                if iface in valid_types and iface not in (
                    "Landroid/media/SubtitleController$Listener;",
                    "Landroid/view/Window$Callback;",
                    "Landroid/view/KeyEvent$Callback;",
                ):
                    # Verify it's actually an interface if in our shim set
                    id_def = fdefs.get(iface)
                    if iface in aosp_classes or (id_def and (id_def["flags"] & 0x0200)) or iface in (
                        "Lcom/samsung/android/feature/IFloatingFeature;",
                    ):
                        ifaces.append(iface)

        mod = "public static " if is_static_nested else "public "
        if is_enum:
            header = f"{indent}{mod}enum {simple_name} {{"
        elif is_iface:
            ext = ""
            if ifaces:
                ext = " extends " + ", ".join(desc_to_java(i, valid_types) for i in ifaces)
            header = f"{indent}{mod}interface {simple_name}{ext} {{"
        else:
            ext = f" extends {desc_to_java(sc, valid_types)}" if sc else ""
            imp = ""
            if ifaces:
                imp = " implements " + ", ".join(desc_to_java(i, valid_types) for i in ifaces)
            header = f"{indent}{mod}class {simple_name}{ext}{imp} {{"

        lines = [header]
        ind2 = indent + "    "

        if is_enum:
            # Collect enum constants
            consts = []
            if d:
                for sf in d["static_fields"]:
                    if sf["type"] == cls_desc and sf["name"] != "$VALUES":
                        consts.append(sf["name"])
            for rf in ref_fields.get(cls_desc, ()):
                fn, ft = rf.split(":", 1)
                if ft == cls_desc and fn not in consts and fn != "$VALUES":
                    consts.append(fn)
            if not consts:
                consts = ["DEFAULT"]
            lines.append(ind2 + ", ".join(consts) + ";")
            # Extra methods on enum
            seen_m = {"values()", "valueOf(java.lang.String)", "<init>()", "<clinit>()"}
            for msig in sorted(ref_methods.get(cls_desc, ())):
                mname, mproto = msig.split("(", 1)
                mproto = "(" + mproto
                if mname in ("<init>", "<clinit>", "values", "valueOf", "name", "ordinal", "toString"):
                    continue
                params, ret = parse_proto(mproto)
                p_java = [desc_to_java(p, valid_types) for p in params]
                key = f"{mname}({','.join(p_java)})"
                if key in seen_m:
                    continue
                seen_m.add(key)
                r_java = desc_to_java(ret, valid_types)
                p_decl = ", ".join(f"{t} a{i}" for i, t in enumerate(p_java))
                ret_stmt = default_return_expr(ret, valid_types)
                lines.append(f"{ind2}public {r_java} {mname}({p_decl}) {{ {ret_stmt} }}")
        else:
            # Gather all fields (from fdefs + ref_fields)
            field_map = {}  # name -> (type, is_static)
            if d:
                for sf in d["static_fields"]:
                    if "$" not in sf["name"] and sf["name"] not in JAVA_KEYWORDS:
                        field_map[sf["name"]] = (sf["type"], True)
                for inf in d["instance_fields"]:
                    if "$" not in inf["name"] and inf["name"] not in JAVA_KEYWORDS and inf["name"] not in field_map:
                        field_map[inf["name"]] = (inf["type"], False)
            for rf in sorted(ref_fields.get(cls_desc, ())):
                fn, ft = rf.split(":", 1)
                if "$" in fn or fn in JAVA_KEYWORDS:
                    continue
                if fn not in field_map:
                    # Uppercase usually static constant
                    is_st = fn.isupper() or is_iface
                    field_map[fn] = (ft, is_st)

            fc_cls = fconsts.get(cls_desc, {})
            for fn, (ft, is_st) in sorted(field_map.items()):
                if fn in ("CREATOR",) and "Landroid/os/Parcelable;" in ifaces:
                    continue
                jt = desc_to_java(ft, valid_types)
                val = RICH_CLASS_FIELDS.get((cls_desc, fn))
                if val is None and is_st:
                    val = fc_cls.get(f"{fn}:{ft}")
                if val is None:
                    val = default_field_expr(ft, valid_types)
                if is_iface:
                    lines.append(f"{ind2}public static final {jt} {fn} = {val};")
                else:
                    st_kw = "static " if is_st else ""
                    lines.append(f"{ind2}public {st_kw}{jt} {fn} = {val};")

            if not is_iface:
                # Special AOSP superclass/interface required overrides
                if sc in AOSP_SUPERCLASS_BODIES:
                    lines.append(AOSP_SUPERCLASS_BODIES[sc].replace("{simple}", simple_name).rstrip())
                for iface in ifaces:
                    if iface in AOSP_IFACE_BODIES:
                        lines.append(AOSP_IFACE_BODIES[iface].rstrip())
                if "Landroid/os/Parcelable;" in ifaces:
                    fq = desc_to_java(cls_desc, valid_types)
                    lines.append(
                        f"{ind2}public static final android.os.Parcelable.Creator<{fq}> CREATOR = "
                        f"new android.os.Parcelable.Creator<{fq}>() {{\n"
                        f"{ind2}    public {fq} createFromParcel(android.os.Parcel p) {{ return new {fq}(); }}\n"
                        f"{ind2}    public {fq}[] newArray(int s) {{ return new {fq}[s]; }}\n"
                        f"{ind2}}};"
                    )

            # Gather methods (referenced + fdefs)
            seen_ctors = set()
            seen_methods = {}  # (mname, tuple(p_java)) -> (is_static, ret_desc)
            if sc == "Landroid/widget/FrameLayout;":
                seen_ctors.add(("android.content.Context",))
                seen_ctors.add(("android.content.Context", "android.util.AttributeSet"))
            if sc == "Landroid/app/Service;":
                seen_methods[("onBind", ("android.content.Intent",))] = (False, "Landroid/os/IBinder;")
            if sc == "Landroid/content/BroadcastReceiver;":
                seen_methods[("onReceive", ("android.content.Context", "android.content.Intent"))] = (False, "V")
            if sc == "Landroid/graphics/drawable/Drawable;":
                seen_methods[("draw", ("android.graphics.Canvas",))] = (False, "V")
                seen_methods[("setAlpha", ("int",))] = (False, "V")
                seen_methods[("setColorFilter", ("android.graphics.ColorFilter",))] = (False, "V")
                seen_methods[("getOpacity", ())] = (False, "I")
            if "Landroid/os/Parcelable;" in ifaces:
                seen_methods[("describeContents", ())] = (False, "I")
                seen_methods[("writeToParcel", ("android.os.Parcel", "int"))] = (False, "V")
            if "Landroid/os/IInterface;" in ifaces:
                seen_methods[("asBinder", ())] = (False, "Landroid/os/IBinder;")
            if "Landroid/graphics/drawable/Animatable;" in ifaces:
                seen_methods[("start", ())] = (False, "V")
                seen_methods[("stop", ())] = (False, "V")
                seen_methods[("isRunning", ())] = (False, "Z")
            if "Ljava/lang/AutoCloseable;" in ifaces:
                seen_methods[("close", ())] = (False, "V")

            # Known Object / Binder / Handler / View final methods we must never override improperly
            FORBIDDEN_METHODS = {
                "getClass", "notify", "notifyAll", "wait", "finalize", "<clinit>",
                "attachInterface", "linkToDeath", "unlinkToDeath", "isBinderAlive",
                "pingBinder", "dump", "dumpAsync", "transact", "getInterfaceDescriptor",
                "getHeight", "getWidth", "getLeft", "getTop", "getRight", "getBottom",
                "removeCallbacksAndMessages",
            }
            if sc == "Landroid/os/Handler;":
                FORBIDDEN_METHODS.update({"obtainMessage", "sendMessage", "post", "postDelayed", "removeCallbacks"})

            method_candidates = []  # (mname, mproto, is_static, priority)
            # Priority 1: from framework_defs (has exact static flag!)
            if d:
                for m in d["direct_methods"]:
                    is_st = bool(m["flags"] & 0x0008)
                    method_candidates.append((m["name"], m["proto"], is_st, 1))
                for m in d["virtual_methods"]:
                    is_st = bool(m["flags"] & 0x0008)
                    method_candidates.append((m["name"], m["proto"], is_st, 1))
            # Priority 2: from ref_methods (ensures every referenced method exists even if not in fdefs)
            for msig in sorted(ref_methods.get(cls_desc, ())):
                mname, mproto = msig.split("(", 1)
                mproto = "(" + mproto
                is_st = (cls_desc, mname) in RICH_CLASS_STATIC or mname in ("getInstance", "asInterface", "createInstance", "from", "of", "isSupported", "isAvailable")
                method_candidates.append((mname, mproto, is_st, 2))

            # Always add default no-arg constructor for non-interface classes (unless FrameLayout)
            if not is_iface and sc != "Landroid/widget/FrameLayout;":
                cbody0 = RICH_CLASS_CTORS.get((cls_desc, ()), "")
                lines.append(f"{ind2}public {simple_name}() {{ {cbody0} }}")
                seen_ctors.add(())

            for mname, mproto, is_st, prio in method_candidates:
                if mname in FORBIDDEN_METHODS or "$" in mname or mname in JAVA_KEYWORDS:
                    continue
                # Skip bridge/synthetic methods
                params, ret = parse_proto(mproto)
                # For priority 1 (fdefs), only include methods whose types are all valid OR referenced
                if prio == 1 and f"{mname}{mproto}" not in ref_methods.get(cls_desc, ()):
                    all_ok = all(p.lstrip("[") in valid_types or p.lstrip("[") in PRIM_TO_JAVA for p in params)
                    ret_ok = ret.lstrip("[") in valid_types or ret.lstrip("[") in PRIM_TO_JAVA
                    if not (all_ok and ret_ok):
                        continue

                p_java = tuple(desc_to_java(p, valid_types) for p in params)
                if mname == "<init>":
                    if is_iface or p_java in seen_ctors:
                        continue
                    seen_ctors.add(p_java)
                    p_decl = ", ".join(f"{t} a{i}" for i, t in enumerate(p_java))
                    if sc == "Landroid/widget/FrameLayout;":
                        ctx_arg = next((f"a{i}" for i, t in enumerate(p_java) if t == "android.content.Context"), "null")
                        lines.append(f"{ind2}public {simple_name}({p_decl}) {{ super({ctx_arg}); }}")
                    else:
                        cbody = RICH_CLASS_CTORS.get((cls_desc, p_java), "")
                        lines.append(f"{ind2}public {simple_name}({p_decl}) {{ {cbody} }}")
                    continue

                if (mname, p_java) in seen_methods:
                    continue
                seen_methods[(mname, p_java)] = (is_st, ret)
                r_java = desc_to_java(ret, valid_types)
                p_decl = ", ".join(f"{t} a{i}" for i, t in enumerate(p_java))

                if is_iface:
                    if is_st:
                        ret_stmt = default_return_expr(ret, valid_types)
                        lines.append(f"{ind2}public static {r_java} {mname}({p_decl}) {{ {ret_stmt} }}")
                    else:
                        lines.append(f"{ind2}{r_java} {mname}({p_decl});")
                else:
                    st_kw = "static " if is_st else ""
                    # Smart return for builder/singleton/asInterface methods!
                    if (cls_desc, mname, p_java) in RICH_CLASS_METHODS:
                        body = RICH_CLASS_METHODS[(cls_desc, mname, p_java)]
                    elif not is_st and ret == cls_desc:
                        body = "return this;"
                    elif is_st and mname == "getInstance" and ret == cls_desc and sc != "Landroid/widget/FrameLayout;":
                        body = f"return new {simple_name}();"
                    elif is_st and mname == "asInterface" and ret in valid_types:
                        body = "return null;"
                    else:
                        body = default_return_expr(ret, valid_types)
                    lines.append(f"{ind2}public {st_kw}{r_java} {mname}({p_decl}) {{ {body} }}")

            # Also implement any methods inherited from parent shim interfaces (if concrete class)
            if not is_iface:
                for iface in ifaces:
                    if iface not in aosp_classes:
                        iface_ms = []
                        if iface in fdefs:
                            for m in fdefs[iface]["virtual_methods"]:
                                iface_ms.append((m["name"], m["proto"], False))
                        for msig in sorted(ref_methods.get(iface, ())):
                            mn, mp = msig.split("(", 1)
                            iface_ms.append((mn, "(" + mp, True))
                        for mn, mp, is_ref in iface_ms:
                            if mn in FORBIDDEN_METHODS or "$" in mn or mn in JAVA_KEYWORDS or mn in ("<init>", "<clinit>"):
                                continue
                            ps, rt = parse_proto(mp)
                            if not is_ref:
                                all_ok = all(p.lstrip("[") in valid_types or p.lstrip("[") in PRIM_TO_JAVA for p in ps)
                                rt_ok = rt.lstrip("[") in valid_types or rt.lstrip("[") in PRIM_TO_JAVA
                                if not (all_ok and rt_ok):
                                    continue
                            pj = tuple(desc_to_java(p, valid_types) for p in ps)
                            if (mn, pj) in seen_methods:
                                continue
                            seen_methods[(mn, pj)] = (False, rt)
                            rj = desc_to_java(rt, valid_types)
                            pd = ", ".join(f"{t} a{i}" for i, t in enumerate(pj))
                            body = default_return_expr(rt, valid_types)
                            lines.append(f"{ind2}public {rj} {mn}({pd}) {{ {body} }}")

        # Render nested children
        for child_desc, child_simple in sorted(children_map.get(cls_desc, [])):
            lines.append(render_class(child_desc, child_simple, True, children_map, ind2))

        lines.append(f"{indent}}}")
        return "\n".join(lines)

    count = 0
    for top_desc, members in sorted(trees.items()):
        top_raw = top_desc[1:-1]
        pkg = ".".join(top_raw.split("/")[:-1])
        top_simple = top_raw.split("/")[-1]

        children_map = defaultdict(list)
        for m_desc, parts in members.items():
            if len(parts) > 1:
                parent_desc = "L" + "$".join(parts[:-1]) + ";"
                children_map[parent_desc].append((m_desc, parts[-1]))

        pkg_dir = os.path.join(SHIM_SRC, *top_raw.split("/")[:-1])
        os.makedirs(pkg_dir, exist_ok=True)
        body = render_class(top_desc, top_simple, False, children_map, "")
        content = (f"package {pkg};\n\n" if pkg else "") + body + "\n"
        with open(os.path.join(pkg_dir, f"{top_simple}.java"), "w", encoding="utf-8") as f:
            f.write(content)
        count += 1

    print(f"Generated {count} top-level Samsung shim Java files (covering {len(all_sam_classes)} classes).")
    return valid_types, all_sam_classes


def generate_sem_bridge(dep, fdefs, valid_types):
    """Generate port.samsung.SemBridge covering ALL 395 AOSP sem* methods + ALL 17 AOSP sem* fields."""
    # Exclude inner classes of AOSP outer classes from javac-visible types in SemBridge (use Object param instead!)
    aosp_inner_types = {
        "Landroid/os/VibrationEffect$SemMagnitudeType;",
        "Landroid/app/Activity$SemTranslucentConversionListener;",
        "Landroid/app/ActivityManager$SemProcessListener;",
        "Landroid/app/ActivityManager$SemActivityControllerListener;",
        "Landroid/widget/SeekBar$SemOnSeekBarHoverListener;",
    }
    valid_types = valid_types - aosp_inner_types
    all_methods = set()
    all_fields = set()
    for a in dep["apps"]:
        all_methods.update(a["aosp_sem_methods"])
        all_fields.update(a["aosp_sem_fields"])

    # Determine static vs instance for every AOSP sem* method & field using framework_defs.json
    def is_method_static(cls, mname, mproto):
        d = fdefs.get(cls)
        if d:
            for m in d["direct_methods"] + d["virtual_methods"]:
                if m["name"] == mname and m["proto"] == mproto:
                    return bool(m["flags"] & 0x0008)
        # Heuristic fallback
        if cls in (
            "Landroid/os/UserHandle;",
            "Landroid/os/VibrationEffect;",
            "Landroid/view/HapticFeedbackConstants;",
            "Landroid/text/TextUtils;",
            "Landroid/provider/Settings$System;",
            "Landroid/provider/Settings$Secure;",
            "Landroid/provider/Settings$Global;",
            "Landroid/app/ActivityManager;",
            "Landroid/media/MediaRecorder;",
            "Landroid/os/Build$VERSION;",
        ) and mname not in ("semGetIdentifier", "semRemoveTask", "semSetProcessImportant"):
            return True
        return False

    def is_field_static(cls, fname, ftype):
        d = fdefs.get(cls)
        if d:
            for f in d["static_fields"]:
                if f["name"] == fname:
                    return True
            for f in d["instance_fields"]:
                if f["name"] == fname:
                    return False
        return fname.isupper()

    bridge_map = {"methods": {}, "fields_get": {}, "fields_put": {}}
    lines = [
        "package port.samsung;",
        "",
        "import android.app.*;",
        "import android.bluetooth.*;",
        "import android.content.*;",
        "import android.content.pm.*;",
        "import android.content.res.*;",
        "import android.graphics.drawable.Drawable;",
        "import android.media.*;",
        "import android.os.*;",
        "import android.provider.Settings;",
        "import android.view.*;",
        "import android.view.accessibility.*;",
        "import android.view.inputmethod.*;",
        "import java.util.*;",
        "",
        "public final class SemBridge {",
        "    public static String getManufacturer() { return \"samsung\"; }",
        "    public static String getBrand() { return \"samsung\"; }",
        "",
    ]

    # Hand-crafted real AOSP implementations for critical AOSP sem* methods!
    SMART_METHOD_BODIES = {
        "Landroid/os/UserHandle;->semGetMyUserId()I": "return android.os.Process.myUid() / 100000;",
        "Landroid/os/UserHandle;->semGetCallingUserId()I": "return android.os.Process.myUid() / 100000;",
        "Landroid/os/UserHandle;->semGetIdentifier()I": "return android.os.Process.myUid() / 100000;",
        "Landroid/os/UserHandle;->semOf(I)Landroid/os/UserHandle;": "return android.os.UserHandle.getUserHandleForUid(a0 * 100000);",
        "Landroid/app/ActivityManager;->semGetCurrentUser()I": "return android.os.Process.myUid() / 100000;",
        "Landroid/app/Activity;->semOverridePendingTransition(II)V": "if (self != null) self.overridePendingTransition(a0, a1);",
        "Landroid/app/Activity;->semIsResumed()Z": "return self != null && !self.isFinishing() && !self.isDestroyed();",
        "Landroid/app/ActivityOptions;->semSetPopOverOptions([I[I[Landroid/graphics/Point;[I)Landroid/app/ActivityOptions;": "return self;",
        "Landroid/media/AudioManager;->semGetRingerModeInternal()I": "return self != null ? self.getRingerMode() : 2;",
        "Landroid/media/AudioAttributes$Builder;->semAddAudioTag(Ljava/lang/String;)Landroid/media/AudioAttributes$Builder;": "return self;",
        "Landroid/bluetooth/BluetoothDevice;->semGetAliasName()Ljava/lang/String;": "try { if (self == null) return \"\"; String a = self.getAlias(); return a != null ? a : (self.getName() != null ? self.getName() : \"\"); } catch (Throwable t) { return \"\"; }",
        "Landroid/content/ClipData;->semGetItems()Ljava/util/ArrayList;": "java.util.ArrayList list = new java.util.ArrayList(); if (self != null) { for (int i = 0; i < self.getItemCount(); i++) list.add(self.getItemAt(i)); } return list;",
        "Landroid/content/pm/PackageManager;->semGetActivityIconForIconTray(Landroid/content/ComponentName;I)Landroid/graphics/drawable/Drawable;": "return port.samsung.RoutinesCompat.getActivityIconTrayCached(self, a0);",
        "Landroid/content/pm/PackageManager;->semGetApplicationIconForIconTray(Ljava/lang/String;I)Landroid/graphics/drawable/Drawable;": "return port.samsung.RoutinesCompat.getApplicationIconTrayCached(self, a0);",
        "Landroid/content/pm/PackageManager;->getApplicationIcon(Ljava/lang/String;)Landroid/graphics/drawable/Drawable;": "return port.samsung.RoutinesCompat.getApplicationIconCached(self, a0);",
        "Landroid/content/pm/PackageManager;->getActivityIcon(Landroid/content/ComponentName;)Landroid/graphics/drawable/Drawable;": "return port.samsung.RoutinesCompat.getActivityIconCached(self, a0);",
        "Landroid/content/pm/PackageManager;->queryIntentActivities(Landroid/content/Intent;I)Ljava/util/List;": "return port.samsung.RoutinesCompat.queryIntentActivitiesCached(self, a0, a1);",
        "Landroid/content/pm/PackageManager;->semGetDrawableForIconTray(Landroid/graphics/drawable/Drawable;I)Landroid/graphics/drawable/Drawable;": "return a0;",
        "Landroid/view/View;->semGetRoundedCorners()I": "return port.samsung.RoutinesCompat.getRoundedCornersCompat(self);",
        "Landroid/view/View;->semSetRoundedCorners(I)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0);",
        "Landroid/view/View;->semSetRoundedCorners(ILandroid/util/Pair;)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0, a1);",
        "Landroid/view/ViewGroup;->semSetRoundedCorners(I)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0);",
        "Landroid/view/ViewGroup;->semSetRoundedCorners(ILandroid/util/Pair;)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0, a1);",
        "Landroid/widget/FrameLayout;->semSetRoundedCorners(I)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0);",
        "Landroid/widget/FrameLayout;->semSetRoundedCorners(ILandroid/util/Pair;)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0, a1);",
        "Landroid/widget/ImageView;->semSetRoundedCorners(I)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0);",
        "Landroid/widget/LinearLayout;->semSetRoundedCorners(I)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0);",
        "Landroid/widget/LinearLayout;->semSetRoundedCorners(ILandroid/util/Pair;)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0, a1);",
        "Landroid/widget/ListView;->semSetRoundedCorners(I)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0);",
        "Landroid/widget/RelativeLayout;->semSetRoundedCorners(I)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0);",
        "Landroid/widget/ScrollView;->semSetRoundedCorners(I)V": "port.samsung.RoutinesCompat.setRoundedCornersCompat(self, a0);",
        "Landroid/content/pm/PackageManager;->semGetPackageInfoAsUser(Ljava/lang/String;II)Landroid/content/pm/PackageInfo;": "try { return self != null ? self.getPackageInfo(a0, a1) : null; } catch (Throwable t) { return null; }",
        "Landroid/content/pm/PackageManager;->semQueryIntentActivitiesAsUser(Landroid/content/Intent;II)Ljava/util/List;": "try { return self != null ? self.queryIntentActivities(a0, a1) : new java.util.ArrayList(); } catch (Throwable t) { return new java.util.ArrayList(); }",
        "Landroid/app/KeyguardManager;->semIsKeyguardShowingAndNotOccluded()Z": "return self != null && self.isKeyguardLocked();",
        "Landroid/app/KeyguardManager;->semSetPendingIntentAfterUnlock(Landroid/app/PendingIntent;Landroid/content/Intent;)V": "try { if (a0 != null) a0.send(); } catch (Throwable ignored) {}",
        "Landroid/os/VibrationEffect;->semCreateWaveform(IILandroid/os/VibrationEffect$SemMagnitudeType;)Landroid/os/VibrationEffect;": "return android.os.VibrationEffect.createOneShot(25L, android.os.VibrationEffect.DEFAULT_AMPLITUDE);",
        "Landroid/os/VibrationEffect;->semCreateWaveform(II)Landroid/os/VibrationEffect;": "return android.os.VibrationEffect.createOneShot(25L, android.os.VibrationEffect.DEFAULT_AMPLITUDE);",
        "Landroid/view/HapticFeedbackConstants;->semGetVibrationIndex(I)I": "return android.view.HapticFeedbackConstants.CLOCK_TICK;",
        "Landroid/view/ViewGroup$MarginLayoutParams;->semSetMarginsRelative(IIII)V": "if (self != null) { self.setMarginStart(a0); self.topMargin = a1; self.setMarginEnd(a2); self.bottomMargin = a3; }",
        "Landroid/view/inputmethod/InputMethodManager;->semMinimizeSoftInput(Landroid/os/IBinder;I)Z": "return self != null && self.hideSoftInputFromWindow(a0, 0);",
        "Landroid/view/accessibility/AccessibilityManager;->semIsScreenReaderEnabled()Z": "return self != null && self.isTouchExplorationEnabled();",
        "Landroid/view/View;->semRequestAccessibilityFocus()Z": "if (self != null) self.sendAccessibilityEvent(android.view.accessibility.AccessibilityEvent.TYPE_VIEW_FOCUSED); return false;",
        "Landroid/provider/Settings$System;->semGetIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I": "return android.provider.Settings.System.getInt(a0, a1, a2);",
        "Landroid/provider/Settings$System;->semGetStringForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)Ljava/lang/String;": "return android.provider.Settings.System.getString(a0, a1);",
        "Landroid/provider/Settings$System;->semPutIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)Z": "try { return android.provider.Settings.System.putInt(a0, a1, a2); } catch (Throwable t) { return false; }",
        "Landroid/provider/Settings$Secure;->semGetIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I": "return android.provider.Settings.Secure.getInt(a0, a1, a2);",
        "Landroid/provider/Settings$Secure;->semGetStringForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)Ljava/lang/String;": "return android.provider.Settings.Secure.getString(a0, a1);",
        "Landroid/provider/Settings$Secure;->semPutIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)Z": "try { return android.provider.Settings.Secure.putInt(a0, a1, a2); } catch (Throwable t) { return false; }",
        "Landroid/provider/Settings$Global;->semGetIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I": "return android.provider.Settings.Global.getInt(a0, a1, a2);",
        "Landroid/provider/Settings$Global;->semGetStringForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)Ljava/lang/String;": "return android.provider.Settings.Global.getString(a0, a1);",
        "Landroid/media/MediaRecorder;->semGetInputSource(I)I": "return android.media.MediaRecorder.AudioSource.MIC;",
        "Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;": "return port.samsung.RoutinesCompat.getSystemService(self, a0);",
        "Landroid/content/Context;->getSystemService(Ljava/lang/Class;)Ljava/lang/Object;": "return port.samsung.RoutinesCompat.getSystemService(self, a0);",
        "Landroid/app/Activity;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;": "return port.samsung.RoutinesCompat.getSystemService(self, a0);",
        "Landroid/content/ContentResolver;->call(Landroid/net/Uri;Ljava/lang/String;Ljava/lang/String;Landroid/os/Bundle;)Landroid/os/Bundle;": "return port.samsung.RoutinesCompat.safeContentResolverCall(self, a0, a1, a2, a3);",
        "Landroid/telephony/TelephonyManager;->getSupportedRadioAccessFamily()J": "try { return self != null ? self.getSupportedRadioAccessFamily() : 0x8FFFFL; } catch (Throwable t) { return 0x8FFFFL; }",
        "Landroid/app/NotificationManager;->getAutomaticZenRules()Ljava/util/Map;": "return port.samsung.RoutinesCompat.getAutomaticZenRules(self);",
        "Landroid/app/NotificationManager;->addAutomaticZenRule(Landroid/app/AutomaticZenRule;)Ljava/lang/String;": "return port.samsung.RoutinesCompat.addAutomaticZenRule(self, a0);",
        "Landroid/app/NotificationManager;->getAutomaticZenRule(Ljava/lang/String;)Landroid/app/AutomaticZenRule;": "return port.samsung.RoutinesCompat.getAutomaticZenRule(self, a0);",
        "Landroid/app/NotificationManager;->updateAutomaticZenRule(Ljava/lang/String;Landroid/app/AutomaticZenRule;)Z": "return port.samsung.RoutinesCompat.updateAutomaticZenRule(self, a0, a1);",
        "Landroid/app/NotificationManager;->removeAutomaticZenRule(Ljava/lang/String;)Z": "return port.samsung.RoutinesCompat.removeAutomaticZenRule(self, a0);",
        "Landroid/app/NotificationManager;->setAutomaticZenRuleState(Ljava/lang/String;Landroid/service/notification/Condition;)V": "port.samsung.RoutinesCompat.setAutomaticZenRuleState(self, a0, a1);",
        "Landroid/provider/Settings$Secure;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;)I": "return port.samsung.RoutinesCompat.secureGetInt(a0, a1);",
        "Landroid/provider/Settings$Secure;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I": "return port.samsung.RoutinesCompat.secureGetInt(a0, a1, a2);",
        "Landroid/provider/Settings$Secure;->putInt(Landroid/content/ContentResolver;Ljava/lang/String;I)Z": "return port.samsung.RoutinesCompat.securePutInt(a0, a1, a2);",
        "Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;)Landroid/content/Intent;": "return port.samsung.RoutinesCompat.registerReceiverCompat(self, a0, a1);",
        "Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;I)Landroid/content/Intent;": "return port.samsung.RoutinesCompat.registerReceiverCompat(self, a0, a1, a2);",
        "Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;)Landroid/content/Intent;": "return port.samsung.RoutinesCompat.registerReceiverCompat(self, a0, a1, a2, a3);",
        "Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;I)Landroid/content/Intent;": "return port.samsung.RoutinesCompat.registerReceiverCompat(self, a0, a1, a2, a3, a4);",
        "Landroid/content/Context;->unregisterReceiver(Landroid/content/BroadcastReceiver;)V": "port.samsung.RoutinesCompat.unregisterReceiverCompat(self, a0);",
        "Landroid/content/pm/PackageManager;->hasSystemFeature(Ljava/lang/String;)Z": "return port.samsung.RoutinesCompat.hasSystemFeatureCompat(self, a0);",
        "Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;)V": "port.samsung.RoutinesCompat.notifyChangeCompat(self, a0, a1);",
        "Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;I)V": "port.samsung.RoutinesCompat.notifyChangeCompat(self, a0, a1, a2);",
        "Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;Z)V": "port.samsung.RoutinesCompat.notifyChangeCompat(self, a0, a1, a2);",
        "Landroid/content/pm/PackageManager;->getUserBadgedIcon(Landroid/graphics/drawable/Drawable;Landroid/os/UserHandle;)Landroid/graphics/drawable/Drawable;": "return port.samsung.RoutinesCompat.getUserBadgedIconCompat(self, a0, a1);",
        "Landroid/app/ActivityManager;->semRemoveTask(II)Z": "return port.samsung.RoutinesCompat.semRemoveTaskCompat(self, a0, a1);",
        "Landroid/app/ActivityManager;->semForceStopPackage(Ljava/lang/String;)V": "port.samsung.RoutinesCompat.semForceStopPackageCompat(self, a0);",
    }

    # Include extra explicitly bridged AOSP methods from SMART_METHOD_BODIES
    all_methods.update(SMART_METHOD_BODIES.keys())

    # Generate bridge methods for ALL 395 AOSP sem* methods
    for sig in sorted(all_methods):
        cls, rest = sig.split("->", 1)
        mname, mproto = rest.split("(", 1)
        mproto = "(" + mproto
        is_st = is_method_static(cls, mname, mproto)
        params, ret = parse_proto(mproto)

        h = hashlib.md5(sig.encode("utf-8")).hexdigest()[:10]
        bridge_name = f"m_{h}"

        # Build bridge DEX proto & Java declaration
        dex_params = [] if is_st else [cls]
        dex_params.extend(params)
        bridge_dex_proto = f"({''.join(dex_params)}){ret}"

        # Handle unknown hidden param/ret types (map to Object in Java AND update bridge_dex_proto?
        # NO! Smali invoke-static MUST match the EXACT DEX proto of the compiled SemBridge method!)
        # Wait: if a param type is in valid_types (AOSP + our shims), Java uses the EXACT type -> DEX proto matches 100%!
        # What if a param/ret is a hidden non-Sem AOSP class NOT in android-36.jar and NOT in our shims?
        # Then Java uses java.lang.Object, AND our smali call site still passes a register holding an Object reference
        # (in Dalvik bytecode, any Object reference is subtype of Ljava/lang/Object;, so passing it to Ljava/lang/Object; param is 100% VALID!).
        # For return type if hidden, cast or keep Object — let's record exact compiled DEX proto in bridge_map!
        java_params = []
        compiled_dex_params = []
        if not is_st:
            cls_ok = cls in valid_types
            java_params.append(f"{desc_to_java(cls, valid_types)} self")
            compiled_dex_params.append(cls if cls_ok else "Ljava/lang/Object;")
        for i, p in enumerate(params):
            p_base = p.lstrip("[")
            p_ok = p_base in PRIM_TO_JAVA or p_base in valid_types
            java_params.append(f"{desc_to_java(p, valid_types)} a{i}")
            compiled_dex_params.append(p if p_ok else "Ljava/lang/Object;")

        r_base = ret.lstrip("[")
        r_ok = r_base in PRIM_TO_JAVA or r_base in valid_types
        r_java = desc_to_java(ret, valid_types)
        compiled_ret = ret if r_ok else "Ljava/lang/Object;"
        compiled_proto = f"({''.join(compiled_dex_params)}){compiled_ret}"

        if sig in SMART_METHOD_BODIES:
            body = SMART_METHOD_BODIES[sig]
        elif not is_st and ret == cls and cls in valid_types:
            body = "return self;"
        else:
            body = default_return_expr(ret, valid_types)

        lines.append(f"    // {sig}")
        lines.append(f"    public static {r_java} {bridge_name}({', '.join(java_params)}) {{ {body} }}")
        bridge_map["methods"][sig] = {
            "bridge_name": bridge_name,
            "bridge_proto": compiled_proto,
            "is_static": is_st,
            "orig_ret": ret,
            "compiled_ret": compiled_ret,
        }

    # Generate bridge getters & setters for ALL 17 AOSP sem* fields
    SMART_FIELD_GET = {
        "Landroid/os/Build$VERSION;->SEM_PLATFORM_INT:I": "return 170500;",
        "Landroid/os/Build$VERSION;->SEM_INT:I": "return 3602;",
        "Landroid/os/Build$VERSION;->SEM_FIRST_SDK_INT:I": "return 33;",
        "Landroid/content/res/Configuration;->semDisplayDeviceType:I": "return 0;",
        "Landroid/content/res/Configuration;->semDesktopModeEnabled:I": "return 0;",
        "Landroid/content/res/Configuration;->semMobileKeyboardCovered:I": "return 0;",
        "Landroid/content/res/Configuration;->semButtonShapeEnabled:I": "return 0;",
        "Landroid/os/UserHandle;->SEM_ALL:Landroid/os/UserHandle;": "return android.os.UserHandle.getUserHandleForUid(android.os.Process.myUid());",
        "Landroid/os/UserHandle;->SEM_OWNER:Landroid/os/UserHandle;": "return android.os.UserHandle.getUserHandleForUid(android.os.Process.myUid());",
        "Landroid/os/UserHandle;->SEM_CURRENT:Landroid/os/UserHandle;": "return android.os.UserHandle.getUserHandleForUid(android.os.Process.myUid());",
        "Landroid/app/UiModeManager;->SEM_ACTION_ENTER_DESKTOP_MODE:Ljava/lang/String;": 'return "android.app.action.ENTER_KNOX_DESKTOP_MODE";',
        "Landroid/app/UiModeManager;->SEM_ACTION_EXIT_DESKTOP_MODE:Ljava/lang/String;": 'return "android.app.action.EXIT_KNOX_DESKTOP_MODE";',
    }

    for sig in sorted(all_fields):
        cls, rest = sig.split("->", 1)
        fname, ftype = rest.split(":", 1)
        is_st = is_field_static(cls, fname, ftype)
        h = hashlib.md5(sig.encode("utf-8")).hexdigest()[:10]
        gname = f"fg_{h}"
        pname = f"fp_{h}"

        ft_base = ftype.lstrip("[")
        ft_ok = ft_base in PRIM_TO_JAVA or ft_base in valid_types
        ft_java = desc_to_java(ftype, valid_types)
        comp_ft = ftype if ft_ok else "Ljava/lang/Object;"

        cls_ok = cls in valid_types
        cls_java = desc_to_java(cls, valid_types)
        comp_cls = cls if cls_ok else "Ljava/lang/Object;"

        body = SMART_FIELD_GET.get(sig, default_return_expr(ftype, valid_types))
        if is_st:
            lines.append(f"    public static {ft_java} {gname}() {{ {body} }}")
            lines.append(f"    public static void {pname}({ft_java} val) {{}}")
            bridge_map["fields_get"][sig] = {"bridge_name": gname, "bridge_proto": f"(){comp_ft}", "is_static": True}
            bridge_map["fields_put"][sig] = {"bridge_name": pname, "bridge_proto": f"({comp_ft})V", "is_static": True}
        else:
            lines.append(f"    public static {ft_java} {gname}({cls_java} self) {{ {body} }}")
            lines.append(f"    public static void {pname}({cls_java} self, {ft_java} val) {{}}")
            bridge_map["fields_get"][sig] = {"bridge_name": gname, "bridge_proto": f"({comp_cls}){comp_ft}", "is_static": False}
            bridge_map["fields_put"][sig] = {"bridge_name": pname, "bridge_proto": f"({comp_cls}{comp_ft})V", "is_static": False}

    lines.append("}")
    pkg_dir = os.path.join(SHIM_SRC, "port", "samsung")
    os.makedirs(pkg_dir, exist_ok=True)
    with open(os.path.join(pkg_dir, "SemBridge.java"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    with open(os.path.join(WORK, "sembridge_map.json"), "w", encoding="utf-8") as f:
        json.dump(bridge_map, f, indent=2)
    cond_sigs = {
        "Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;",
        "Landroid/content/Context;->getSystemService(Ljava/lang/Class;)Ljava/lang/Object;",
        "Landroid/app/Activity;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;",
        "Landroid/content/ContentResolver;->call(Landroid/net/Uri;Ljava/lang/String;Ljava/lang/String;Landroid/os/Bundle;)Landroid/os/Bundle;",
        "Landroid/app/NotificationManager;->getAutomaticZenRules()Ljava/util/Map;",
        "Landroid/app/NotificationManager;->addAutomaticZenRule(Landroid/app/AutomaticZenRule;)Ljava/lang/String;",
        "Landroid/app/NotificationManager;->getAutomaticZenRule(Ljava/lang/String;)Landroid/app/AutomaticZenRule;",
        "Landroid/app/NotificationManager;->updateAutomaticZenRule(Ljava/lang/String;Landroid/app/AutomaticZenRule;)Z",
        "Landroid/app/NotificationManager;->removeAutomaticZenRule(Ljava/lang/String;)Z",
        "Landroid/app/NotificationManager;->setAutomaticZenRuleState(Ljava/lang/String;Landroid/service/notification/Condition;)V",
        "Landroid/provider/Settings$Secure;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;)I",
        "Landroid/provider/Settings$Secure;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I",
        "Landroid/provider/Settings$Secure;->putInt(Landroid/content/ContentResolver;Ljava/lang/String;I)Z",
        "Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;)Landroid/content/Intent;",
        "Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;I)Landroid/content/Intent;",
        "Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;)Landroid/content/Intent;",
        "Landroid/content/Context;->registerReceiver(Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;Ljava/lang/String;Landroid/os/Handler;I)Landroid/content/Intent;",
        "Landroid/content/Context;->unregisterReceiver(Landroid/content/BroadcastReceiver;)V",
        "Landroid/content/pm/PackageManager;->hasSystemFeature(Ljava/lang/String;)Z",
        "Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;)V",
        "Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;I)V",
        "Landroid/content/ContentResolver;->notifyChange(Landroid/net/Uri;Landroid/database/ContentObserver;Z)V",
        "Landroid/content/pm/PackageManager;->getApplicationIcon(Ljava/lang/String;)Landroid/graphics/drawable/Drawable;",
        "Landroid/content/pm/PackageManager;->getActivityIcon(Landroid/content/ComponentName;)Landroid/graphics/drawable/Drawable;",
        "Landroid/content/pm/PackageManager;->queryIntentActivities(Landroid/content/Intent;I)Ljava/util/List;",
    }
    dt_lines = []
    for sig in sorted(bridge_map["methods"].keys()):
        dt_lines.append(("C:" if sig in cond_sigs else "M:") + sig)
    for sig in sorted(set(bridge_map["fields_get"].keys()) | set(bridge_map["fields_put"].keys())):
        dt_lines.append("F:" + sig)
    dt_lines.append("F:Landroid/os/Build;->MANUFACTURER:Ljava/lang/String;")
    dt_lines.append("F:Landroid/os/Build;->BRAND:Ljava/lang/String;")
    with open(os.path.join(WORK, "dirty_targets.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(dt_lines) + "\n")
    print(f"Generated SemBridge.java with {len(all_methods)} method bridges & {len(all_fields)} field bridges.")


def compile_shims():
    # Step 1: Compile AOSP inner shims first so SemBridge can compile against them
    os.makedirs(SHIM_INNER_CLS, exist_ok=True)
    inner_java = []
    for root, _, files in os.walk(SHIM_INNER_SRC):
        for fn in files:
            if fn.endswith(".java"):
                inner_java.append(os.path.join(root, fn))
    res1 = subprocess.run(
        ["javac", "--release", "8", "-cp", ANDROID_JAR, "-d", SHIM_INNER_CLS, *inner_java],
        capture_output=True, text=True
    )
    if res1.returncode != 0:
        print("INNER JAVAC FAILED:\n", res1.stderr)
        raise SystemExit(1)

    # Copy ONLY the $Inner.class files to SHIM_CLS (never copy the dummy outer AOSP classes!)
    os.makedirs(SHIM_CLS, exist_ok=True)
    inner_only_dir = os.path.join(WORK, "shim_inner_only")
    if os.path.exists(inner_only_dir):
        shutil.rmtree(inner_only_dir)
    os.makedirs(inner_only_dir, exist_ok=True)
    for root, _, files in os.walk(SHIM_INNER_CLS):
        for fn in files:
            if fn.endswith(".class") and "$" in fn:
                rel = os.path.relpath(os.path.join(root, fn), SHIM_INNER_CLS)
                for target_root in (SHIM_CLS, inner_only_dir):
                    dst = os.path.join(target_root, rel)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(os.path.join(root, fn), dst)

    # Step 1b: Compile API stubs onto javac classpath ONLY (never copied into SHIM_CLS/shim.jar!)
    stub_src = os.path.join(WORK, "shim_api_stub_src")
    stub_cls = os.path.join(WORK, "shim_api_stub_cls")
    write_compile_only_api_stubs(stub_src)
    if os.path.exists(stub_cls):
        shutil.rmtree(stub_cls)
    os.makedirs(stub_cls, exist_ok=True)
    stub_java = []
    for root, _, files in os.walk(stub_src):
        for fn in files:
            if fn.endswith(".java"):
                stub_java.append(os.path.join(root, fn))
    res_stub = subprocess.run(
        ["javac", "--release", "8", "-cp", ANDROID_JAR, "-d", stub_cls, *stub_java],
        capture_output=True, text=True
    )
    if res_stub.returncode != 0:
        print("API STUB JAVAC FAILED:\n", res_stub.stderr)
        raise SystemExit(1)

    # Step 2: Compile ALL Samsung shims + SemBridge (NO routines.v3 dependency!)
    java_files = []
    for root, _, files in os.walk(SHIM_SRC):
        for fn in files:
            if fn.endswith(".java"):
                java_files.append(os.path.join(root, fn))
    argfile = os.path.join(WORK, "javac_files.txt")
    with open(argfile, "w", encoding="utf-8") as f:
        for jf in java_files:
            f.write('"' + jf.replace("\\", "/") + '"\n')

    cp = f"{ANDROID_JAR};{inner_only_dir}"
    res2 = subprocess.run(
        ["javac", "--release", "11", "-Xlint:none", "-cp", cp, "-d", SHIM_CLS, f"@{argfile}"],
        capture_output=True, text=True
    )
    if res2.returncode != 0:
        print("SHIM JAVAC FAILED:\n", res2.stderr[:6000])
        with open(os.path.join(WORK, "javac_errors.txt"), "w", encoding="utf-8") as ef:
            ef.write(res2.stderr)
        raise SystemExit(1)
    print(f"javac compiled {len(java_files)} universal shim source files cleanly!")

    # Step 3: Jar all universal compiled classes and convert to classes.dex with d8
    shim_jar = os.path.join(WORK, "shim.jar")
    with zipfile.ZipFile(shim_jar, "w", zipfile.ZIP_DEFLATED) as zf:
        cls_count = 0
        for root, _, files in os.walk(SHIM_CLS):
            for fn in files:
                if fn.endswith(".class"):
                    full = os.path.join(root, fn)
                    rel = os.path.relpath(full, SHIM_CLS).replace("\\", "/")
                    zf.write(full, rel)
                    cls_count += 1
    print(f"Packaged {cls_count} universal shim .class files into shim.jar")

    dex_out = os.path.join(WORK, "shim_dex_out")
    if os.path.exists(dex_out):
        shutil.rmtree(dex_out)
    os.makedirs(dex_out, exist_ok=True)
    d8_jar = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools\36.0.0\lib\d8.jar")
    res3 = subprocess.run(
        ["java", "-Xmx1024M", "-cp", d8_jar, "com.android.tools.r8.D8",
         "--min-api", "26", "--lib", ANDROID_JAR, "--output", dex_out, shim_jar],
        capture_output=True, text=True
    )
    if res3.returncode != 0:
        print("D8 FAILED:\n", res3.stderr)
        raise SystemExit(1)
    print("d8 compiled universal shim classes.dex successfully!")

    # Step 3b: Compile Modes & Routines specific volume handlers/UI into separate DEX (so other apps stay 100% pure!)
    rex_src = os.path.join(WORK, "routines_extra_src")
    rex_cls = os.path.join(WORK, "routines_extra_cls")
    rex_dex = os.path.join(WORK, "routines_extra_dex")
    for d in (rex_cls, rex_dex):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)
    rex_java = []
    for root, _, files in os.walk(rex_src):
        for fn in files:
            if fn.endswith(".java"):
                rex_java.append(os.path.join(root, fn))
    if rex_java:
        res_rex = subprocess.run(
            ["javac", "--release", "11", "-Xlint:none", "-cp", f"{ANDROID_JAR};{SHIM_CLS};{stub_cls}", "-d", rex_cls, *rex_java],
            capture_output=True, text=True
        )
        if res_rex.returncode != 0:
            print("ROUTINES EXTRA JAVAC FAILED:\n", res_rex.stderr)
            raise SystemExit(1)
        rex_jar = os.path.join(WORK, "routines_extra.jar")
        with zipfile.ZipFile(rex_jar, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(rex_cls):
                for fn in files:
                    if fn.endswith(".class"):
                        full = os.path.join(root, fn)
                        zf.write(full, os.path.relpath(full, rex_cls).replace("\\", "/"))
        res_d8_rex = subprocess.run(
            ["java", "-Xmx1024M", "-cp", d8_jar, "com.android.tools.r8.D8",
             "--min-api", "26", "--lib", ANDROID_JAR, "--output", rex_dex, rex_jar],
            capture_output=True, text=True
        )
        if res_d8_rex.returncode != 0:
            print("ROUTINES EXTRA D8 FAILED:\n", res_d8_rex.stderr)
            raise SystemExit(1)
        print(f"d8 compiled Routines volume extra classes.dex ({len(rex_java)} Java files) cleanly!")

    # Step 4: Baksmali shim classes.dex using apktool (via minimal dummy APK) so smali syntax is 100% apktool 3.0.3 native!
    dummy_apk = os.path.join(WORK, "shim_dummy.apk")
    with zipfile.ZipFile(dummy_apk, "w") as zf:
        zf.write(os.path.join(dex_out, "classes.dex"), "classes.dex")
    if os.path.exists(SHIM_SMALI):
        shutil.rmtree(SHIM_SMALI)
    res4 = subprocess.run(
        ["cmd", "/c", "apktool", "d", "-r", "-f", dummy_apk, "-o", SHIM_SMALI],
        capture_output=True, text=True
    )
    if res4.returncode != 0:
        print("BAKSMALI FAILED:\n", res4.stdout, res4.stderr)
        raise SystemExit(1)
    print(f"Baksmalied all shim classes into {SHIM_SMALI}\\smali !")


def main():
    for d in (SHIM_SRC, SHIM_CLS, SHIM_INNER_SRC, SHIM_INNER_CLS, os.path.join(WORK, "routines_extra_src")):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    aosp_classes = load_aosp_classes()
    dep = json.load(open(os.path.join(WORK, "dependency_analysis.json"), encoding="utf-8"))
    fdefs = json.load(open(os.path.join(WORK, "framework_defs.json"), encoding="utf-8"))
    feats = load_floating_features()
    print(f"Loaded {len(feats)} real Galaxy S23 One UI 8.5 floating features!")

    write_rich_floating_feature(SHIM_SRC, feats)
    write_rich_system_props(SHIM_SRC)
    write_rich_semlog(SHIM_SRC)
    write_rich_csc_carrier(SHIM_SRC)
    write_rich_blur_info(SHIM_SRC)
    write_rich_routines_compat(SHIM_SRC)
    rex_pkg_dir = os.path.join(WORK, "routines_extra_src", "port", "samsung")
    os.makedirs(rex_pkg_dir, exist_ok=True)
    write_sound_volume_handlers(rex_pkg_dir)
    write_aosp_inner_shims(SHIM_INNER_SRC, fdefs)

    valid_types, _ = generate_all_samsung_shims(dep, fdefs, aosp_classes)
    generate_sem_bridge(dep, fdefs, valid_types)
    compile_shims()


if __name__ == "__main__":
    main()
