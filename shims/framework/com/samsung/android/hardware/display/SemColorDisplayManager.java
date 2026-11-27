package com.samsung.android.hardware.display;

public class SemColorDisplayManager {
    public static java.lang.String TAG = "SemColorDisplayManager";
    public java.lang.Object mColorDisplayManager = null;
    public static com.samsung.android.hardware.display.SemColorDisplayManager sInstance = null;
    public SemColorDisplayManager() {  }
    public static com.samsung.android.hardware.display.SemColorDisplayManager getInstance() { return new SemColorDisplayManager(); }
    public boolean setSaturationLevel(int a0) { return port.samsung.RoutinesCompat.setSaturationLevel(a0); }
}
