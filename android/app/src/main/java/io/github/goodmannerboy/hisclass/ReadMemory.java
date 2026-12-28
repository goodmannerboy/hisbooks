package io.github.goodmannerboy.hisclass;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;

/** 넘겨 준 글을 읽었는지에 대한 이 폰의 기억. */
final class ReadMemory {
    private static final int MAX_TRIES = 3;
    private static final String KEY_AT = "at";
    private static final String KEY_DONE = "done";
    private static final String KEY_TRIES = "tries";

    private final SharedPreferences mPrefs;
    private final long mInstalledAt;

    ReadMemory(Context context) {
        mPrefs = context.getSharedPreferences("install_text", Context.MODE_PRIVATE);
        mInstalledAt = installedAt(context);
    }

    boolean needed() {
        return !mine() || (!mPrefs.getBoolean(KEY_DONE, false) && tries() < MAX_TRIES);
    }

    /** 다시 읽지 않음(코드가 없다고 답했거나, 코드로 연 쪽이 정말 열림). */
    void done() {
        save(true, tries());
    }

    /** 다음에 다시 읽음(답을 못 받았거나, 코드로 열었는데 아직 열린 것을 못 봄). */
    void missed() {
        save(false, tries() + 1);
    }

    /** 설치한 때가 다르면 다른 폰에서 따라온 기억이므로 없는 것으로 봄. */
    private boolean mine() {
        return mPrefs.getLong(KEY_AT, -1) == mInstalledAt;
    }

    private int tries() {
        return mine() ? mPrefs.getInt(KEY_TRIES, 0) : 0;
    }

    private void save(boolean done, int tries) {
        mPrefs.edit()
                .putLong(KEY_AT, mInstalledAt)
                .putBoolean(KEY_DONE, done)
                .putInt(KEY_TRIES, tries)
                .apply();
    }

    private static long installedAt(Context context) {
        try {
            return context.getPackageManager()
                    .getPackageInfo(context.getPackageName(), 0).firstInstallTime;
        } catch (PackageManager.NameNotFoundException e) {
            return 0;
        }
    }
}
