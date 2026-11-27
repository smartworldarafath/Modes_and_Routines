package port.samsung;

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
