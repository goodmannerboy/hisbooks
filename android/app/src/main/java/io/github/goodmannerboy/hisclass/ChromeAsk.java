package io.github.goodmannerboy.hisclass;

import android.content.ComponentName;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Handler;
import android.os.Looper;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.browser.customtabs.CustomTabsClient;
import androidx.browser.customtabs.CustomTabsServiceConnection;

/**
 * 이 폰이 크롬을 한 번도 안 연 폰인지 크롬에 물음. 답은 화면 줄기에서 꼭 한 번만 줌.
 * 그런 폰에서는 크롬이 제 첫 화면(약관과 계정)부터 띄우고, 그것을 지나기 전에는 warmup 에 «아니요»라 답함.
 */
final class ChromeAsk extends CustomTabsServiceConnection {
    /** 크롬이 끝내 답하지 않을 때만 걸림. 라이브러리도 어차피 크롬이 이어지기를 기다리므로 넉넉히 둠. */
    private static final long LIMIT_MS = 6000;
    private static final String KEY_OPENED = "opened";

    interface Done {
        /** never = 크롬을 한 번도 안 연 폰. 답을 못 들으면 false. */
        void onDone(boolean never);
    }

    private final Handler mMain = new Handler(Looper.getMainLooper());
    private final Runnable mLate = () -> finish(false);
    private final Context mContext;

    private boolean mBound;
    @Nullable private Done mDone;

    ChromeAsk(Context context) {
        mContext = context.getApplicationContext();
    }

    /** 전에 «연 적 있음»이라 들은 폰은 다시 묻지 않음. */
    static boolean needed(Context context) {
        return !prefs(context).getBoolean(KEY_OPENED, false);
    }

    void start(String chrome, @NonNull Done done) {
        mDone = done;
        mMain.postDelayed(mLate, LIMIT_MS);
        try {
            mBound = CustomTabsClient.bindCustomTabsServicePreservePriority(
                    mContext, chrome, this);
        } catch (RuntimeException e) {
            // 크롬이 막힌 폰
        }
        if (!mBound) mMain.post(mLate);
    }

    /** 화면이 닫힘. 답을 주지 않고 끊기만 함. */
    void cancel() {
        mDone = null;
        mMain.removeCallbacks(mLate);
        if (!mBound) return;
        mBound = false;
        mContext.unbindService(this);
    }

    @Override
    public void onCustomTabsServiceConnected(@NonNull ComponentName name,
            @NonNull CustomTabsClient client) {
        if (mDone == null) return;
        boolean opened = client.warmup(0);
        if (opened) prefs(mContext).edit().putBoolean(KEY_OPENED, true).apply();
        finish(!opened);
    }

    @Override
    public void onServiceDisconnected(ComponentName name) {
        // 크롬이 꺼짐. 다시 이어지면 위로 옴
    }

    private void finish(boolean never) {
        mMain.removeCallbacks(mLate);
        Done done = mDone;
        mDone = null;
        if (done != null) done.onDone(never);
    }

    private static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences("chrome", Context.MODE_PRIVATE);
    }
}
