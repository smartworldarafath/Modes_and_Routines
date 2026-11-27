package com.samsung.android.wifi;

public class SemWifiManager {
    public static java.lang.String ACTION_AUTO_WIFI_BUBBLE_TIP = "com.samsung.android.wifi.ACTION_AUTO_WIFI_BUBBLE_TIP";
    public static java.lang.String ACTION_AUTO_WIFI_SCAN_STATE_CHANGED = "com.samsung.android.wifi.AUTO_WIFI_SCAN_STATE_CHANGED";
    public static java.lang.String ACTION_DIAGNOSIS_RESULT_AVAILABLE = "com.samsung.android.net.wifi.wifiguider.DIAGNOSIS_RESULT_AVAILABLE";
    public static java.lang.String ACTION_ISSUE_DETECTED = "com.samsung.android.net.wifi.ISSUE_DETECTED";
    public static java.lang.String ACTION_NETWORK_CONNECT_FAILED = "com.samsung.android.net.wifi.NETWORK_CONNECT_FAILED";
    public static java.lang.String ACTION_WIFI_AP_STATE_CHANGED = "android.net.wifi.WIFI_AP_STATE_CHANGED";
    public static java.lang.String ACTION_WIFI_AP_STA_STATE_CHANGED = "com.samsung.android.net.wifi.WIFI_AP_STA_STATE_CHANGED";
    public static int BAND_2GHZ = 0x2;
    public static int BAND_5GHZ = 0x5;
    public static int BAND_6GHZ = 0x6;
    public static int BASE_ASSOC_REJECT_REASON = 0x2710;
    public static int BUSY = 0x2;
    public static int DEFAULT_PROVISION_VALUE = 0x0;
    public static int ERROR = 0x0;
    public static int ERROR_AUTH_FAILURE_EAP_CA_CERTIFICATION = 0x4;
    public static int ERROR_AUTH_FAILURE_EAP_DOMAIN_MISMATCH = 0x5;
    public static int ERROR_AUTH_FAILURE_EAP_FAILURE = 0x3;
    public static int ERROR_AUTH_FAILURE_NONE = 0x0;
    public static int ERROR_AUTH_FAILURE_TIMEOUT = 0x1;
    public static int ERROR_AUTH_FAILURE_WRONG_PSWD = 0x2;
    public static int ERROR_DHCP = 0x4e20;
    public static java.lang.String EXTRA_AUTO_WIFI_SCAN_AVAILABLE = "autoWifiScanAvailable";
    public static java.lang.String EXTRA_BIGDATA_FEATURE = "bigdataFeature";
    public static java.lang.String EXTRA_BSSID = "bssid";
    public static java.lang.String EXTRA_CALLED_DIALOG = "called_dialog";
    public static java.lang.String EXTRA_CATEGORY_ID = "categoryId";
    public static java.lang.String EXTRA_NET_ID = "networkId";
    public static java.lang.String EXTRA_PATTERN_ID = "patternId";
    public static java.lang.String EXTRA_REASON_CODE = "reason_code";
    public static java.lang.String EXTRA_WIFI_AP_STATE = "wifi_state";
    public static java.lang.String EXTRA_WIFI_AP_STA_COUNT = "STA_COUNT";
    public static int HOTSPOT_MODE_MIMO = 0x1;
    public static int HOTSPOT_MODE_SISO = 0x2;
    public static int INTERWORKING_DISABLED_BY_DEVICE = 0x2;
    public static int INTERWORKING_DISABLED_BY_USER = 0x0;
    public static int INTERWORKING_ENABLED_BY_DEVICE = 0x3;
    public static int INTERWORKING_ENABLED_BY_USER = 0x1;
    public static int INTERWORKING_INVALID_VALUE = 0xffffffff;
    public static int IN_PROGRESS = 0x1;
    public static java.lang.String KEY_GEO_LOCATION_LATITUDE = "latitude";
    public static java.lang.String KEY_GEO_LOCATION_LONGITUDE = "longitude";
    public static int MAX_CLIENT = 0xa;
    public static boolean MHSDBG = false;
    public static int OPTIMIZER_MODE_DEFAULT = 0x0;
    public static int OPTIMIZER_MODE_FORCE_DISABLE = 0x2;
    public static int OPTIMIZER_MODE_FORCE_ENABLE = 0x1;
    public static int PROVISION_FAILED = 0x2;
    public static int PROVISION_SUCCESS = 0x1;
    public static int STATUS_WIFI_UWB_COEX_ERROR_INVALID = 0x2;
    public static int STATUS_WIFI_UWB_COEX_ERROR_REJECT = 0x1;
    public static int STATUS_WIFI_UWB_COEX_SUCCESS = 0x0;
    public static java.lang.String TAG = "SemWifiManager";
    public static int TAS_POLICY_HIGH = 0x2;
    public static int TAS_POLICY_LOW = 0x0;
    public static int TAS_POLICY_MID = 0x1;
    public static int TAS_POLICY_UNDER_HIGH = 0x5;
    public static int TAS_POLICY_UNDER_LOW = 0x3;
    public static int TAS_POLICY_UNDER_MID = 0x4;
    public static int TAS_POLICY_UNKNOWN = 0xffffffff;
    public static int TEST_MODULE_ID_AUTO_WIFI = 0x1;
    public static int TEST_MODULE_ID_BACK_OFF_CONTROLLER = 0x6;
    public static int TEST_MODULE_ID_HAL_MONKEY_TEST = 0x7;
    public static int TEST_MODULE_ID_MAX = 0x8;
    public static int TEST_MODULE_ID_QOS_PROFILE_SHARE = 0x2;
    public static int TEST_MODULE_ID_SCPM_MONITOR = 0x4;
    public static int TEST_MODULE_ID_SILENT_ROAMING_TEST = 0x5;
    public static int TEST_MODULE_ID_WLAN_AUTO_TEST = 0x3;
    public static java.lang.String WIFI_AP_DRIVER_STATE_HANGED = "com.samsung.android.net.wifi.WIFI_AP_DRIVER_STATE_HANGED";
    public static int WIFI_AP_STATE_DISABLED = 0xb;
    public static int WIFI_AP_STATE_DISABLING = 0xa;
    public static int WIFI_AP_STATE_ENABLED = 0xd;
    public static int WIFI_AP_STATE_ENABLING = 0xc;
    public static int WIFI_AP_STATE_FAILED = 0xe;
    public static java.lang.String WIFI_AP_STA_DHCPACK_EVENT = "com.samsung.android.net.wifi.WIFI_AP_STA_DHCPACK_EVENT";
    public static java.lang.String WIFI_CONNECTIVITY_HIDE_ICON_ACTION = "com.sec.android.WIFI_ICON_HIDE_ACTION";
    public static java.lang.String WIFI_CONNECTIVITY_TEST_REPORT_ACTION = "com.sec.android.WIFI_CONNECTIVITY_ACTION";
    public static java.lang.String WIFI_DIALOG_CANCEL_ACTION = "com.samsung.android.net.wifi.WIFI_DIALOG_CANCEL_ACTION";
    public static int WIFI_DIALOG_ENABLING_HOTSPOT = 0x2;
    public static java.lang.String WIFI_TCP_MONITOR_ACTION_SETTINGS = "com.samsung.android.net.wifi.WIFI_TCP_MONITOR_ACTION_SETTINGS";
    public static java.lang.String WIFI_TCP_MONITOR_ACTION_USE_MOBILE_DATA = "com.samsung.android.net.wifi.TCP_MONITOR_ACTION_USE_MOBILE_DATA";
    public static java.lang.String WIFI_TCP_MONITOR_DELETE_NOTIFICATION = "com.samsung.android.net.wifi.WIFI_TCP_MONITOR_DELETE_NOTIFICATION";
    public static java.lang.String WIFI_TCP_MONITOR_SWITCHABLE_APP_LIST_CHANGED = "com.samsung.android.net.wifi.WIFI_TCP_MONITOR_SWITCHABLE_APP_LIST_CHANGED";
    public static java.lang.String WIFI_WCM_CONFIGURATION_CHANGED = "com.sec.android.WIFI_WCM_CONFIGURATION_CHANGED";
    public static int WIFI_WCM_ICON_INVALID_FORCED = 0x0;
    public static int WIFI_WCM_ICON_NOT_FORCED = 0xffffffff;
    public static int WIFI_WCM_ICON_VALID_FORCED = 0x1;
    public static java.lang.String WIFI_WCM_STATE_CHANGED_ACTION = "com.sec.android.WIFI_WCM_STATE_CHANGED_ACTION";
    public android.content.Context mContext = null;
    public java.lang.Object mService = null;
    public static android.util.SparseArray sSemAbTestConfigurationUpdateObserverMap = null;
    public static android.util.SparseArray sSemCcncPolicyUpdateObserverMap = null;
    public SemWifiManager() {  }
    public void insertHotSpotEnabledHistory(java.lang.String a0) {  }
    public void allowAutojoinPasspoint(java.lang.String a0, boolean a1) {  }
    public void allowWifiScanBeforeSoftApEnable(boolean a0) {  }
    public void blockFccChannelBackoff(boolean a0) {  }
    public boolean canAutoHotspotBeEnabled() { return false; }
    public int canSmartMHSLocked() { return 0; }
    public java.util.List checkAndGetUnauthorizedRro() { return new java.util.ArrayList(); }
    public java.util.List checkAndGetUnauthorizedRroWithoutToast() { return new java.util.ArrayList(); }
    public void checkAppForWiFiOffloading(java.lang.String a0) {  }
    public boolean checkUnauthorizedRro() { return false; }
    public boolean checkUnauthorizedRroWithoutToast() { return false; }
    public void clearAutoHotspotLists() {  }
    public int connectToMcfMHS(java.lang.String a0, int a1, int a2, int a3, java.lang.String a4, java.lang.String a5, int a6, boolean a7, boolean a8) { return 0; }
    public boolean connectToSmartMHS(java.lang.String a0, int a1, int a2, int a3, java.lang.String a4, java.lang.String a5, int a6, boolean a7) { return false; }
    public void disableRandomMac() {  }
    public boolean disconnectApBlockAutojoin(boolean a0) { return false; }
    public void enableHotspotTsfInfo(boolean a0) {  }
    public void enableTxPowerLogging(boolean a0, int a1) {  }
    public void externalTwtInterface(int a0, java.lang.String a1) {  }
    public void factoryReset() {  }
    public java.util.List getAbTestConfigs() { return new java.util.ArrayList(); }
    public int getAdvancedAutohotspotConnectSettings() { return 0; }
    public int getAdvancedAutohotspotLCDSettings() { return 0; }
    public java.lang.String getAntInfo() { return ""; }
    public int getAutoHotspotMdeFamilyMemberCount() { return 0; }
    public java.lang.String getAutoShareDump() { return ""; }
    public int getAutoWifiAutoOffDefaultValue() { return 0; }
    public int getAutoWifiDefaultValue() { return 0; }
    public java.lang.String getAutoWifiDump() { return ""; }
    public java.lang.String getCandidateNetworkScores() { return ""; }
    public boolean getCcncBooleanValue(java.lang.String a0, java.lang.String a1, boolean a2) { return false; }
    public boolean getCcncBooleanValue(java.lang.String a0, boolean a1) { return false; }
    public float getCcncFloatValue(java.lang.String a0, float a1) { return 0; }
    public float getCcncFloatValue(java.lang.String a0, java.lang.String a1, float a2) { return 0; }
    public int getCcncIntValue(java.lang.String a0, int a1) { return 0; }
    public int getCcncIntValue(java.lang.String a0, java.lang.String a1, int a2) { return 0; }
    public long getCcncLongValue(java.lang.String a0, long a1) { return 0; }
    public long getCcncLongValue(java.lang.String a0, java.lang.String a1, long a2) { return 0; }
    public java.util.Map getCcncPolicy(java.lang.String a0) { return new java.util.HashMap(); }
    public java.lang.String getCcncStringValue(java.lang.String a0, java.lang.String a1) { return ""; }
    public java.lang.String getCcncStringValue(java.lang.String a0, java.lang.String a1, java.lang.String a2) { return ""; }
    public int getChannelUtilization() { return 0; }
    public java.util.Map getChannelUtilizationExtended() { return new java.util.HashMap(); }
    public java.util.Map getConfiguredNetworkLocations() { return new java.util.HashMap(); }
    public java.util.List getConfiguredNetworks() { return new java.util.ArrayList(); }
    public java.lang.String getConnectivityLog(java.lang.String a0) { return ""; }
    public java.lang.String getCountryCode() { return ""; }
    public java.lang.String getCountryRev() { return ""; }
    public java.util.Map getCtlFeatureState() { return new java.util.HashMap(); }
    public int getCurrentL2TransitionMode() { return 0; }
    public java.lang.String getCurrentStateAndEnterTime() { return ""; }
    public int getCurrentStatusMode() { return 0; }
    public android.os.Bundle getCurrentWifiRouterInfo() { return null; }
    public java.lang.String getDailyUsageInfo(int a0) { return ""; }
    public long[] getDataConsumedValues() { return new long[0]; }
    public java.lang.String getDcxoCalibrationData() { return ""; }
    public java.util.List getDiagnosisResults() { return new java.util.ArrayList(); }
    public java.util.List getDualPi2Stats() { return new java.util.ArrayList(); }
    public java.lang.String getDynamicFeatureStatus() { return ""; }
    public java.util.Map getEasySetupScanSettings() { return new java.util.HashMap(); }
    public java.lang.String getFactoryMacAddress() { return ""; }
    public java.lang.String getFrameburstInfo() { return ""; }
    public int getHotspotAntMode() { return 0; }
    public java.lang.String getIWCQTables() { return ""; }
    public int getIndoorStatus() { return 0; }
    public boolean getIsPacketCaptureSupportedByDriver() { return false; }
    public java.lang.String getIssueDetectorDump(int a0) { return ""; }
    public java.lang.String getIwhState() { return ""; }
    public java.lang.String getL2TransitionLog() { return ""; }
    public int getLastSelectedNetworkIdForSilentRoaming() { return 0; }
    public long getLastSelectedTimeStampForSilentRoaming() { return 0; }
    public java.util.List getMHSClientTrafficDetails() { return new java.util.ArrayList(); }
    public org.json.JSONObject getMHSConfig(org.json.JSONObject a0) { return null; }
    public java.lang.String getMHSMacFromInterface() { return ""; }
    public int getMaxChipsetLogSize() { return 0; }
    public int getMaxTdlsSession() { return 0; }
    public int getMcfConnectedStatus(java.lang.String a0) { return 0; }
    public int getMcfConnectedStatusFromScanResult(java.lang.String a0) { return 0; }
    public java.util.List getMcfScanDetail() { return new java.util.ArrayList(); }
    public java.util.List getMonthlyDataUsage() { return new java.util.ArrayList(); }
    public int getNRTTrafficbandwidth() { return 0; }
    public java.util.Map getNetworkLastUpdatedTimeMap() { return new java.util.HashMap(); }
    public long[] getNetworkUsageInfo(java.lang.String a0) { return new long[0]; }
    public int getNumOfTdlsSession() { return 0; }
    public int getNumOfWifiAnt() { return 0; }
    public java.lang.String getNumberOfDataInEachRssiLevel() { return ""; }
    public int getOptimizerForceControlMode() { return 0; }
    public int[] getOptimizerState() { return new int[0]; }
    public java.util.List getPasspointConfigurations() { return new java.util.ArrayList(); }
    public java.lang.String getProfileShareDump() { return ""; }
    public int getProvisionSuccess() { return 0; }
    public java.lang.String getPsmInfo() { return ""; }
    public java.util.Map getQoSScores(java.util.List a0) { return new java.util.HashMap(); }
    public int getRVFModeStatus() { return 0; }
    public int getRoamBand() { return 0; }
    public int getRoamDelta() { return 0; }
    public int getRoamScanPeriod() { return 0; }
    public int getRoamTrigger() { return 0; }
    public int getRssi(java.lang.String a0) { return 0; }
    public boolean getSamsungIwhCtrl() { return false; }
    public boolean getSamsungMloCtrl() { return false; }
    public int[] getServiceDetectionResult() { return new int[0]; }
    public java.lang.String getSilentRoamingDump(int a0) { return ""; }
    public int getSmartApConnectedStatus(java.lang.String a0) { return 0; }
    public int getSmartApConnectedStatusFromScanResult(java.lang.String a0) { return 0; }
    public int getSmartD2DClientConnectedStatus(java.lang.String a0) { return 0; }
    public int getSmartMHSLockStatus() { return 0; }
    public int[] getSoftApBands() { return new int[0]; }
    public android.net.wifi.SoftApConfiguration getSoftApConfiguration() { return null; }
    public java.lang.String getStationInfo(java.lang.String a0) { return ""; }
    public int[] getTWTParams() { return new int[0]; }
    public java.util.Map getTasAverage() { return new java.util.HashMap(); }
    public java.lang.String getTasEnable() { return ""; }
    public java.lang.String getTasMode() { return ""; }
    public java.lang.String getTcpMonitorAllSocketHistory(int a0) { return ""; }
    public java.lang.String getTcpMonitorDnsHistory(int a0) { return ""; }
    public java.lang.String getTcpMonitorSocketForegroundHistory(int a0) { return ""; }
    public java.util.List getTopHotspotClientsToday(int a0, int a1) { return new java.util.ArrayList(); }
    public java.lang.String getTopHotspotClientsTodayAsString(int a0, int a1) { return ""; }
    public java.util.List getTotalAndTop3ClientsDataUsageBetweenGivenDates(long a0, long a1) { return new java.util.ArrayList(); }
    public java.lang.String getTxPower() { return ""; }
    public int getValidState() { return 0; }
    public java.lang.String getVendorWlanDriverProp(java.lang.String a0) { return ""; }
    public int getWcmEverQualityTested() { return 0; }
    public java.lang.String getWifi7DisabledCountry() { return ""; }
    public java.util.List getWifiApBleD2DScanDetail() { return new java.util.ArrayList(); }
    public java.util.List getWifiApBleScanDetail() { return new java.util.ArrayList(); }
    public int getWifiApChannel() { return 0; }
    public int getWifiApConnectedStationCount() { return 0; }
    public long getWifiApDailyDataLimit() { return 0; }
    public int getWifiApFreq() { return 0; }
    public java.lang.String getWifiApGuestPassword() { return ""; }
    public java.lang.String getWifiApHostapdFreq() { return ""; }
    public java.lang.String getWifiApHostapdSecurtiy() { return ""; }
    public java.lang.String getWifiApInterfaceName() { return ""; }
    public java.util.List getWifiApInterfaceNames() { return new java.util.ArrayList(); }
    public boolean getWifiApIsolate() { return false; }
    public int getWifiApLOHSState() { return 0; }
    public int getWifiApMacAclMode() { return 0; }
    public int getWifiApMaxClient() { return 0; }
    public int getWifiApMaxClientFromFramework() { return 0; }
    public java.lang.String getWifiApStaList() { return ""; }
    public java.util.List getWifiApStaListDetail() { return new java.util.ArrayList(); }
    public int getWifiApState() { return 0; }
    public int getWifiApThroughputValue() { return 0; }
    public long getWifiApTodaysTotalDataUsage() { return 0; }
    public int getWifiApWarningActivityRunningState() { return 0; }
    public boolean getWifiApWpsPbc() { return false; }
    public java.lang.String getWifiCid() { return ""; }
    public java.lang.String getWifiEnableHistory() { return ""; }
    public java.lang.String getWifiFirmwareVersion() { return ""; }
    public int getWifiIconVisibility() { return 0; }
    public android.os.Bundle getWifiRouterInfo(java.lang.String a0) { return null; }
    public java.lang.String getWifiRouterInfoBestEffort(java.lang.String a0) { return ""; }
    public java.lang.String getWifiRouterInfoBestEffortByBssid(java.lang.String a0) { return ""; }
    public android.os.Bundle getWifiRouterInfoByBssid(java.lang.String a0) { return null; }
    public java.lang.String getWifiRouterInfoPresentable(java.lang.String a0) { return ""; }
    public java.lang.String getWifiRouterInfoPresentableByBssid(java.lang.String a0) { return ""; }
    public java.lang.String getWifiStaInfo() { return ""; }
    public java.lang.String getWifiSupportedFeatureSet() { return ""; }
    public java.lang.String getWifiUsabilityStatsEntry(int a0) { return ""; }
    public java.lang.String getWifiVersions() { return ""; }
    public java.lang.String getWlanSPFValues() { return ""; }
    public boolean hasAutoHotspotMdeFamilyGroup() { return false; }
    public boolean hasConfiguredNetworkLocations(java.lang.String a0) { return false; }
    public boolean isAirdropInterfaceActive() { return false; }
    public boolean isAutoHotspotMdeFamilySupportedBasedOnCountry() { return false; }
    public boolean isAutoWifiEnabled() { return false; }
    public boolean isAvailableAutoWifiScan() { return false; }
    public boolean isAvailableTdls() { return false; }
    public int isCaptureRunning() { return 0; }
    public void isClientAcceptedWifiProfileSharing(boolean a0) {  }
    public boolean isGripSensorMonitorEnabled() { return false; }
    public boolean isIndividualAppSupported() { return false; }
    public boolean isInsInferEnabled() { return false; }
    public boolean isInsTrainEnabled() { return false; }
    public boolean isMCFClientAutohotspotSupported() { return false; }
    public boolean isMCfClientMHSDiscoveryGoingon() { return false; }
    public boolean isNCHOModeEnabled() { return false; }
    public boolean isNeededToShowWifiApDatalimitReachedDialog() { return false; }
    public boolean isOverAllMhsDataLimitReached() { return false; }
    public boolean isOverAllMhsDataLimitSet() { return false; }
    public boolean isP2pConnected() { return false; }
    public boolean isSAFamilySupportedBasedOnCountry() { return false; }
    public boolean isScanningEnabled() { return false; }
    public int isSoftAp6ENetwork() { return 0; }
    public int isSoftap11axEnabled() { return 0; }
    public boolean isSupportedAutoWifi() { return false; }
    public boolean isSupportedProfileRequest() { return false; }
    public boolean isSupportedQoSProvider() { return false; }
    public boolean isSwitchToMobileDataDefaultOff() { return false; }
    public boolean isThisSoftApFeatureSupported(int a0) { return false; }
    public boolean isUploadModeEnabled() { return false; }
    public boolean isUsingNonTerrestrialNetwork() { return false; }
    public boolean isWesModeEnabled() { return false; }
    public boolean isWiderBandwidthTdlsSupported() { return false; }
    public boolean isWifiApConcurrentSupported() { return false; }
    public boolean isWifiApEnabled() { return false; }
    public boolean isWifiApEnabledWithDualBand() { return false; }
    public boolean isWifiApGuestClient(java.lang.String a0) { return false; }
    public boolean isWifiApGuestModeEnabled() { return false; }
    public boolean isWifiApGuestModeIsolationEnabled() { return false; }
    public boolean isWifiApMacAclEnabled() { return false; }
    public boolean isWifiApWpa3Supported() { return false; }
    public boolean isWifiDeveloperModeEnabled() { return false; }
    public boolean isWifiSharingEnabled() { return false; }
    public boolean isWifiSharingLiteSupported() { return false; }
    public boolean isWifiSharingSupported() { return false; }
    public boolean iwhIntendedDisconnection() { return false; }
    public void launchWifiApWarningForMcfMHS(int a0, int a1, boolean a2) {  }
    public boolean linkQosQuery(long a0, long a1, long a2, int a3, java.lang.Long a4) { return false; }
    public void logWifiAp(java.lang.String a0, java.lang.String a1, java.lang.String a2) {  }
    public int manageWifiApMacAclList(java.lang.String a0, java.lang.String a1, int a2, int a3) { return 0; }
    public void notifyConnect(int a0, java.lang.String a1) {  }
    public void notifyReachabilityLost() {  }
    public java.util.List readWifiApMacAclList(int a0) { return new java.util.ArrayList(); }
    public void removeExcludedNetwork(int a0) {  }
    public boolean removeFactoryMacAddress() { return false; }
    public boolean removeNetwork(java.lang.String a0) { return false; }
    public boolean removePktlogFilter(java.lang.String a0, java.lang.String a1) { return false; }
    public void reportAbTestResult(java.lang.String a0, java.lang.String a1, java.lang.String a2) {  }
    public void reportHotspotDumpLogs(java.lang.String a0) {  }
    public void reportIssue(int a0, android.os.Bundle a1) {  }
    public void reportMHSBigData(java.lang.String a0, java.lang.String a1) {  }
    public void reportRttStartRangingCallEvent(java.lang.String a0) {  }
    public void reportWifiOnOffEvent(boolean a0, java.lang.String a1) {  }
    public void requestPassword(boolean a0) {  }
    public void requestStopAutohotspotAdvertisement(boolean a0) {  }
    public void resetCallbackCondition(int a0) {  }
    public void resetComebackCondition() {  }
    public void resetDeveloperOptionsSettings() {  }
    public void resetSoftAp(android.os.Message a0) {  }
    public void resetTotalPriorityDataConsumedValues() {  }
    public void restoreIWCSettingsValue(int a0, int a1) {  }
    public void restoreSemConfigurationsBackupData(java.lang.String a0) {  }
    public java.lang.String retrieveSemWifiConfigsBackupData() { return ""; }
    public void runAutoShareForCurrent(java.util.List a0) {  }
    public java.lang.String runIptablesRulesCommand(java.lang.String a0) { return ""; }
    public boolean saveFwDump() { return false; }
    public boolean sendReassociationFrequencyRequestFrame(java.lang.String a0, int a1) { return false; }
    public boolean sendReassociationRequestFrame(java.lang.String a0, int a1) { return false; }
    public boolean sendVendorSpecificActionFrame(java.lang.String a0, int a1, int a2, java.lang.String a3) { return false; }
    public void set5GmmWaveSarBackoffEnabled(boolean a0) {  }
    public void setAdvancedAutohotspotConnectSettings(int a0) {  }
    public void setAdvancedAutohotspotLCDSettings(int a0) {  }
    public void setAllowWifiScan(boolean a0) {  }
    public boolean setAntInfo(java.lang.String a0) { return false; }
    public void setAntMode(int a0) {  }
    public java.lang.String setApfMode() { return ""; }
    public void setArdkPowerSaveMode(boolean a0) {  }
    public void setAutohotspotToastMessage(int a0) {  }
    public void setBtmOptionUserDisabled(java.lang.String a0) {  }
    public void setBtmOptionUserEnabled(java.lang.String a0) {  }
    public void setCarrierNetworkOffloadEnabled(int a0, boolean a1, boolean a2) {  }
    public void setConnectionAttemptInfo(int a0, boolean a1) {  }
    public void setConnectionAttemptInfo(int a0, boolean a1, java.lang.String a2) {  }
    public void setConnectivityCheckDisabled(boolean a0) {  }
    public boolean setCountryRev(java.lang.String a0) { return false; }
    public boolean setDcxoCalibrationData(java.lang.String a0) { return false; }
    public void setDtimInSuspendMode(int a0) {  }
    public void setEasySetupScanSettings(java.util.List a0, android.app.PendingIntent a1, android.app.PendingIntent a2) {  }
    public void setEasySetupScanSettings(java.util.List a0, android.app.PendingIntent a1, android.app.PendingIntent a2, int a3) {  }
    public boolean setFactoryMacAddress(java.lang.String a0) { return false; }
    public void setFccChannelBackoffEnabled(java.lang.String a0, boolean a1) {  }
    public boolean setFrameburstInfo(java.lang.String a0) { return false; }
    public void setGripSensorMonitorEnabled(boolean a0) {  }
    public void setHotspotAntMode(int a0) {  }
    public void setIWCMockAction(int a0) {  }
    public void setIWCQTables(java.lang.String a0) {  }
    public void setImsCallEstablished(boolean a0) {  }
    public void setInsEnableInfer(boolean a0) {  }
    public void setInsEnableTrain(boolean a0) {  }
    public void setKeepConnection(boolean a0) {  }
    public void setKeepConnection(boolean a0, boolean a1) {  }
    public void setKeepConnectionBigData(int a0) {  }
    public void setLastSelectedNetworkIdForSilentRoaming(int a0) {  }
    public void setLastSelectedTimeStampForSilentRoaming() {  }
    public boolean setLatencyCritical(java.lang.String a0, int a1) { return false; }
    public boolean setLocalOnlyHotspotEnabled(boolean a0, java.lang.String a1, java.lang.String a2, int a3) { return false; }
    public org.json.JSONObject setMHSConfig(org.json.JSONObject a0) { return null; }
    public boolean setMaxChipsetLogSize(int a0) { return false; }
    public void setMaxDtimInSuspendMode(boolean a0) {  }
    public void setMcfMultiControlMode(boolean a0) {  }
    public void setMhsAiServiceNsdResult(int[] a0, java.lang.String[] a1) {  }
    public void setMhsAiServiceState(boolean a0, int[] a1, int[] a2) {  }
    public boolean setNCHOModeEnabled(boolean a0) { return false; }
    public boolean setOptimizerForceControlMode(int a0) { return false; }
    public boolean setPktlogFilter(java.lang.String a0, java.lang.String a1) { return false; }
    public void setPowerSavingTime(int a0) {  }
    public boolean setProvisionSuccess(boolean a0) { return false; }
    public boolean setPsmInfo(java.lang.String a0) { return false; }
    public void setRVFmodeStatus(int a0) {  }
    public boolean setRoamBand(int a0) { return false; }
    public boolean setRoamDelta(int a0) { return false; }
    public boolean setRoamScanChannels(java.lang.String[] a0) { return false; }
    public boolean setRoamScanEnabled(boolean a0) { return false; }
    public boolean setRoamScanPeriod(int a0) { return false; }
    public boolean setRoamTrigger(int a0) { return false; }
    public void setSamsungIwhCtrl(boolean a0) {  }
    public void setSamsungMloCtrl(boolean a0) {  }
    public int setSmartMHSLocked(int a0) { return 0; }
    public void setSoftApConfiguration(android.net.wifi.SoftApConfiguration a0) {  }
    public void setTCRule(boolean a0, java.lang.String a1, int a2) {  }
    public boolean setTasEnable(java.lang.String a0) { return false; }
    public java.util.Map setTasPolicy(int a0) { return new java.util.HashMap(); }
    public java.util.Map setTasPolicy(int a0, int a1) { return new java.util.HashMap(); }
    public boolean setTdlsEnabled(boolean a0) { return false; }
    public void setTestMode(java.lang.Boolean a0) {  }
    public void setTestSettings(int a0, android.os.Bundle a1) {  }
    public void setTrafficPatternTestSettings(android.os.Bundle a0) {  }
    public boolean setUploadModeEnabled(boolean a0) { return false; }
    public void setUserConfirmForSharingPassword(boolean a0, java.lang.String a1) {  }
    public boolean setVendorWlanDriverProp(java.lang.String a0, java.lang.String a1) { return false; }
    public void setVerboseLoggingEnabled(boolean a0) {  }
    public boolean setWesModeEnabled(boolean a0) { return false; }
    public void setWifiAiIwhInferenceResult(boolean[] a0) {  }
    public void setWifiAiIwhTrainingResult(java.lang.String a0, int a1, int a2, int a3) {  }
    public void setWifiAiServiceNsdResult(int[] a0, int[] a1, int[] a2, java.lang.String[] a3) {  }
    public void setWifiAiServiceState(boolean a0, int[] a1, int[] a2) {  }
    public void setWifiApClientDataPaused(java.lang.String a0, boolean a1) {  }
    public void setWifiApClientEditedName(java.lang.String a0, java.lang.String a1) {  }
    public void setWifiApClientMobileDataLimit(java.lang.String a0, long a1) {  }
    public void setWifiApClientTimeLimit(java.lang.String a0, long a1) {  }
    public boolean setWifiApConfigurationToDefault() { return false; }
    public void setWifiApDailyDataLimit(long a0) {  }
    public boolean setWifiApEnabled(android.net.wifi.SoftApConfiguration a0, boolean a1) { return false; }
    public void setWifiApGuestModeEnabled(boolean a0) {  }
    public void setWifiApGuestModeIsolationEnabled(boolean a0) {  }
    public void setWifiApGuestPassword(java.lang.String a0) {  }
    public void setWifiApIsolate(boolean a0) {  }
    public void setWifiApMacAclEnable(boolean a0) {  }
    public void setWifiApMacAclMode(int a0) {  }
    public void setWifiApMaxClient(int a0) {  }
    public void setWifiApMaxClientToFramework(int a0) {  }
    public void setWifiApWarningActivityRunning(int a0) {  }
    public void setWifiApWpsPbc(boolean a0) {  }
    public void setWifiDeveloperModeEnabled(boolean a0) {  }
    public void setWifiSettingsForegroundState(int a0) {  }
    public boolean setWifiSharingEnabled(boolean a0) { return false; }
    public boolean setWifiSharingMenuState(boolean a0) { return false; }
    public int setWifiUwbCoexEnabled(int a0, boolean a1) { return 0; }
    public boolean shouldShowAutoWifiBubbleTip() { return false; }
    public int startCapture(int a0) { return 0; }
    public void startIssueMonitoring(android.os.Bundle a0) {  }
    public int startMcfClientMHSDiscovery(boolean a0) { return 0; }
    public int startMcfMHSAdvertisement(boolean a0) { return 0; }
    public boolean startScan() { return false; }
    public void startTimerForWifiOffload() {  }
    public int stopCapture() { return 0; }
    public boolean supportWifiAp5GBasedOnCountry() { return false; }
    public boolean supportWifiAp6GBasedOnCountry() { return false; }
    public void triggerBackoffRoutine(boolean a0) {  }
    public void updateGuiderFeature(android.os.Bundle a0) {  }
    public void updateHostapdMacList(int a0) {  }
    public void updateIWCHintCard(long a0) {  }
    public java.lang.String wifiApBackUpClientDataUsageSettingsInfo() { return ""; }
    public boolean wifiApBleClientRole(boolean a0) { return false; }
    public boolean wifiApBleD2DClientRole(boolean a0) { return false; }
    public boolean wifiApBleD2DMhsRole(boolean a0) { return false; }
    public boolean wifiApBleMhsRole(boolean a0) { return false; }
    public void wifiApDisassocSta(java.lang.String a0) {  }
    public void wifiApRestoreClientDataUsageSettingsInfo(java.lang.String a0) {  }
    public void wifiApRestoreDailyHotspotDataLimit(long a0) {  }
}
