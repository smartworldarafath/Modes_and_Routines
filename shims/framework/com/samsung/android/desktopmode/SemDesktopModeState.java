package com.samsung.android.desktopmode;

public class SemDesktopModeState implements android.os.Parcelable {
    public static int DISABLED = 0x2;
    public static int DISABLING = 0x1;
    public static int DISPLAY_TYPE_DUAL = 0x66;
    public static int DISPLAY_TYPE_NONE = 0x0;
    public static int DISPLAY_TYPE_STANDALONE = 0x65;
    public static int ENABLED = 0x4;
    public static int ENABLING = 0x3;
    public static int STATE_BEFORE_CONFIG_CHANGE = 0x1e;
    public static int STATE_CONFIG_CHANGE_FINISHED = 0x32;
    public static int STATE_CONFIG_CHANGE_STARTED = 0x28;
    public static int STATE_LOADING_SCREEN_SHOWN = 0x14;
    public static int STATE_UNDEFINED = 0x0;
    public static int STATE_WELCOME_DIALOG_SHOWN = 0xa;
    public int displayType = 0;
    public int enabled = 0;
    public int state = 0;
    public int describeContents() { return 0; }
    public void writeToParcel(android.os.Parcel dest, int flags) {}
    public static final android.os.Parcelable.Creator<com.samsung.android.desktopmode.SemDesktopModeState> CREATOR = new android.os.Parcelable.Creator<com.samsung.android.desktopmode.SemDesktopModeState>() {
        public com.samsung.android.desktopmode.SemDesktopModeState createFromParcel(android.os.Parcel p) { return new com.samsung.android.desktopmode.SemDesktopModeState(); }
        public com.samsung.android.desktopmode.SemDesktopModeState[] newArray(int s) { return new com.samsung.android.desktopmode.SemDesktopModeState[s]; }
    };
    public SemDesktopModeState() { this.enabled = DISABLED; this.displayType = DISPLAY_TYPE_NONE; this.state = STATE_UNDEFINED; }
    public SemDesktopModeState(int a0, int a1) {  }
    public SemDesktopModeState(int a0, int a1, int a2) {  }
    public SemDesktopModeState(android.os.Parcel a0) {  }
    public SemDesktopModeState(com.samsung.android.desktopmode.SemDesktopModeState a0) {  }
    public static java.lang.String displayTypeToString(int a0) { return ""; }
    public static java.lang.String enabledToString(int a0) { return ""; }
    public void readFromParcel(android.os.Parcel a0) {  }
    public static java.lang.String stateToString(int a0) { return ""; }
    public boolean compareTo(int a0, int a1) { return false; }
    public boolean compareTo(int a0, int a1, int a2) { return false; }
    public boolean equals(java.lang.Object a0) { return false; }
    public int getDisplayType() { return this.displayType; }
    public int getEnabled() { return this.enabled; }
    public int getState() { return this.state; }
    public int hashCode() { return 0; }
    public void setDisplayType(int a0) {  }
    public void setEnabled(int a0) {  }
    public void setState(int a0) {  }
    public java.lang.String toString() { return ""; }
    public void update(int a0, int a1, int a2) {  }
}
