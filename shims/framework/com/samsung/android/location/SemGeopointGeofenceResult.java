package com.samsung.android.location;

public class SemGeopointGeofenceResult {
    public static java.lang.String KEY_BUNDLE_OF_GEOFENCE_RESULTS = "geofence_directions";
    public static java.lang.String PREFIX_DIRECTION = "dir";
    public static java.lang.String PREFIX_LOCATION_IDS = "locId";
    public static java.lang.String PREFIX_LOCATION_LOCATIONS = "locLoc";
    public static int TRANSITION_DOES_NOT_EXIST = 0xffffffff;
    public java.util.HashMap locations = null;
    public java.util.HashMap transitions = null;
    public SemGeopointGeofenceResult() {  }
    public static com.samsung.android.location.SemGeopointGeofenceResult createFrom(android.content.Intent a0) { return port.samsung.GeofenceRuntime.createResultFrom(a0); }
    public void insertLocations(android.os.Bundle a0) {  }
    public void insertTransitions(android.os.Bundle a0) {  }
    public boolean isEmpty() { return false; }
    public java.util.List getGeofenceEnter() { return new java.util.ArrayList(); }
    public java.util.List getGeofenceExit() { return new java.util.ArrayList(); }
    public java.util.List getGeofenceIds() { return this.transitions != null ? new java.util.ArrayList(this.transitions.keySet()) : new java.util.ArrayList(); }
    public android.location.Location getLocation(java.lang.String a0) { return this.locations != null ? (android.location.Location) this.locations.get(a0) : null; }
    public java.util.List getLocations() { return new java.util.ArrayList(); }
    public int getTransition(java.lang.String a0) { return (this.transitions != null && this.transitions.containsKey(a0)) ? ((Integer) this.transitions.get(a0)).intValue() : TRANSITION_DOES_NOT_EXIST; }
}
