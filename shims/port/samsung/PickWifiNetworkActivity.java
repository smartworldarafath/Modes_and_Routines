package port.samsung;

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
