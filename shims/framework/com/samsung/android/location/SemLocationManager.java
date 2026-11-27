package com.samsung.android.location;

public class SemLocationManager {
    public static java.lang.String ACTION_SERVICE_READY = "com.samsung.android.location.SERVICE_READY";
    public static java.lang.String BATCHED_LOCATION = "batchedlocation";
    public static int CURRENT_ADDRESS_FROM_LOCATION = 0xa;
    public static java.lang.String CURRENT_LOCATION = "currentlocation";
    public static java.lang.String CURRENT_LOCATION_ADDRESS = "currentlocationaddress";
    public static int CURRENT_LOCATION_MOST_ACCURATE = 0x9;
    public static int CURRENT_LOCATION_SINGLE = 0x7;
    public static int CURRENT_LOCATION_TRACKING = 0x8;
    public static int ERROR_ALREADY_STARTED = 0xfffffffb;
    public static int ERROR_EXCEPTION = 0xfffffffc;
    public static int ERROR_ID_NOT_EXIST = 0xfffffffd;
    public static int ERROR_ILLEGAL_ARGUMENT = 0xfffffffe;
    public static int ERROR_LOCATION_CURRENTLY_UNAVAILABLE = 0xffffff9c;
    public static int ERROR_NOT_INITIALIZED = 0xffffffff;
    public static int ERROR_NOT_SUPPORTED = 0xfffffff9;
    public static int ERROR_TOO_MANY_GEOFENCE = 0xfffffffa;
    public static java.lang.String FLUSH_COMPLETED = "flushcompleted";
    public static java.lang.String GEOFENCE_BLUETOOTH_ADDRESS = "geofencebluetoothaddress";
    public static int GEOFENCE_ENTER = 0x1;
    public static int GEOFENCE_EXIT = 0x2;
    public static java.lang.String GEOFENCE_LOCATION = "location";
    public static java.lang.String GEOFENCE_REQUEST_ID = "requestid";
    public static java.lang.String GEOFENCE_TRANSITION = "transition";
    public static int GEOFENCE_TYPE_BLE_SCAN = 0x5;
    public static int GEOFENCE_TYPE_BT = 0x3;
    public static int GEOFENCE_TYPE_EVENT = 0x4;
    public static int GEOFENCE_TYPE_GEOPOINT = 0x1;
    public static int GEOFENCE_TYPE_WIFI = 0x2;
    public static int GEOFENCE_UNKNOWN = 0x0;
    public static int LOCATION_BATCHING = 0xb;
    public static int OPERATION_SUCCESS = 0x0;
    public static java.lang.String PERMISSION_ALWAYS_SCAN = "permissionalwaysscan";
    public static java.lang.String TAG = "SemLocationManager";
    public android.content.Context mContext = null;
    public java.util.HashMap mLocListeners = null;
    public java.lang.Object mService = null;
    public SemLocationManager() {  }
    public int addGeofence(com.samsung.android.location.SemBluetoothGeofence a0, android.app.PendingIntent a1) { return 0; }
    public int addGeofence(com.samsung.android.location.SemGeopointGeofence a0, android.app.PendingIntent a1) { return port.samsung.GeofenceRuntime.addGeofence(this.mContext, a0, a1); }
    public com.samsung.android.location.SemAddRemoveGeofenceResult addGeofence(java.util.List a0, android.app.PendingIntent a1) { return port.samsung.GeofenceRuntime.addGeofenceList(this.mContext, a0, a1); }
    public void flushBatchedLocations() {  }
    public boolean isAvailable(int a0) { return a0 == 1 || a0 == 2; }
    public int removeBatchedLocations(android.app.PendingIntent a0) { return 0; }
    public int removeGeofence(android.app.PendingIntent a0) { return port.samsung.GeofenceRuntime.removeGeofence(a0); }
    public int removeGeofence(java.lang.String a0) { return port.samsung.GeofenceRuntime.removeGeofence(a0); }
    public com.samsung.android.location.SemAddRemoveGeofenceResult removeGeofences(java.util.List a0) { return port.samsung.GeofenceRuntime.removeGeofences(a0); }
    public int removeLocationUpdates(com.samsung.android.location.SemLocationListener a0) { return port.samsung.GeofenceRuntime.removeLocationUpdates(a0); }
    public int removeMovingZoneTrigger(android.app.PendingIntent a0) { return 0; }
    public void removePassiveLocation(android.app.PendingIntent a0) {  }
    public int removeSingleLocation(com.samsung.android.location.SemLocationListener a0) { return 0; }
    public int requestLocationUpdates(boolean a0, com.samsung.android.location.SemLocationListener a1) { return port.samsung.GeofenceRuntime.requestLocationUpdates(this.mContext, a0, a1); }
    public int requestMovingZoneTrigger(float a0, long a1, android.app.PendingIntent a2) { return 0; }
    public void requestPassiveLocation(android.app.PendingIntent a0) {  }
    public int requestSingleLocation(int a0, int a1, boolean a2, android.app.PendingIntent a3) { return port.samsung.GeofenceRuntime.requestSingleLocation(this.mContext, a0, a1, a2, a3); }
    public int requestSingleLocation(int a0, int a1, boolean a2, com.samsung.android.location.SemLocationListener a3) { return port.samsung.GeofenceRuntime.requestSingleLocation(this.mContext, a0, a1, a2, a3); }
}
