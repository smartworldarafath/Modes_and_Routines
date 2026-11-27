package com.samsung.android.location;

public class SemAddRemoveGeofenceResult {
    public static int ID_DOES_NOT_EXISTS = 0x6a;
    public java.util.HashMap hash = null;
    public SemAddRemoveGeofenceResult() {  }
    public static com.samsung.android.location.SemAddRemoveGeofenceResult extractResult(android.os.Bundle a0) { return null; }
    public static com.samsung.android.location.SemAddRemoveGeofenceResult fillResult(java.util.List a0, int a1) { return port.samsung.GeofenceRuntime.fillResult(a0, a1); }
    public java.util.List getFailedRequestId() { java.util.ArrayList out = new java.util.ArrayList(); if (this.hash != null) { for (Object k : this.hash.keySet()) { Object v = this.hash.get(k); if (v instanceof Integer && ((Integer) v).intValue() != 0) out.add(k); } } return out; }
    public java.util.List getRequestIds() { return this.hash != null ? new java.util.ArrayList(this.hash.keySet()) : new java.util.ArrayList(); }
    public int getResult(java.lang.String a0) { return (this.hash != null && this.hash.containsKey(a0)) ? ((Integer) this.hash.get(a0)).intValue() : ID_DOES_NOT_EXISTS; }
    public java.util.Map getResults() { return this.hash != null ? this.hash : new java.util.HashMap(); }
}
