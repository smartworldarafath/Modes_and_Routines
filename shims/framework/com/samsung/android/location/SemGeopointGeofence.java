package com.samsung.android.location;

public class SemGeopointGeofence {
    public static int MONITORING_ENTER = 0x1;
    public static int MONITORING_EXIT = 0x2;
    public static int MONITORING_UNKNOWN = 0x4;
    public double mLatitude = 0;
    public double mLongitude = 0;
    public int mRadius = 0;
    public java.lang.String mRequestId = "";
    public java.lang.String[] mWifiBssids = null;
    public int monitoringDirection = 0;
    public SemGeopointGeofence() {  }
    public SemGeopointGeofence(double a0, double a1, int a2, java.lang.String a3) { this.mLatitude = a0; this.mLongitude = a1; this.mRadius = a2; this.mRequestId = a3 != null ? a3 : ""; }
    public double getLatitude() { return this.mLatitude; }
    public double getLongitude() { return this.mLongitude; }
    public int getMonitoringDirection() { return this.monitoringDirection; }
    public int getRadius() { return this.mRadius; }
    public java.lang.String getRequestId() { return this.mRequestId != null ? this.mRequestId : ""; }
    public java.lang.String[] getWifiBssidList() { return this.mWifiBssids; }
    public void setMonitoringDirection(int a0) { this.monitoringDirection = a0; }
    public void setWifiBssids(java.lang.String[] a0) { this.mWifiBssids = a0; }
}
