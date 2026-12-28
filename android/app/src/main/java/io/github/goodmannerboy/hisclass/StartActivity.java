package io.github.goodmannerboy.hisclass;

import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.content.pm.ShortcutManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Log;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.browser.customtabs.CustomTabsCallback;
import androidx.browser.customtabs.CustomTabsService;
import androidx.browser.trusted.TrustedWebActivityIntentBuilder;

import com.google.androidbrowserhelper.trusted.ChromeLegacyUtils;
import com.google.androidbrowserhelper.trusted.LauncherActivity;
import com.google.androidbrowserhelper.trusted.ManageDataLauncherActivity;
import com.google.androidbrowserhelper.trusted.SessionStore;
import com.google.androidbrowserhelper.trusted.SharedPreferencesTokenStore;
import com.google.androidbrowserhelper.trusted.TwaLauncher;
import com.google.androidbrowserhelper.trusted.splashscreens.SplashScreenStrategy;

import java.io.File;
import java.lang.ref.WeakReference;
import java.util.Collections;

/** 앱을 켜면 히즈클래스를 크롬 전체 화면으로 엶. 처음 켤 때만 스토어가 넘겨 준 글을 기다림. */
public class StartActivity extends LauncherActivity {
    private static final String TAG = "HisClass";
    private static final String CHROME = "com.android.chrome";

    private static final int NOT_ASKED = 0;
    private static final int ANSWERED = 1;
    private static final int MISSED = 2;

    /** 넘겨 준 글을 기다리는 화면. 그 사이에 링크가 오면 링크가 이김. */
    @Nullable private static WeakReference<StartActivity> sWaiting;

    private ReadMemory mMemory;
    @Nullable private Uri mLink;
    @Nullable private Invite mInvite;
    @Nullable private InstallTextReader mReader;
    private int mAsked = NOT_ASKED;
    private long mWaitFrom;
    private boolean mMustWait;
    private boolean mOnlyFront;
    private boolean mReady;
    private boolean mVisible;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        mMemory = new ReadMemory(this);
        mLink = linkOf(getIntent());
        setIntent(cleanIntent(getIntent().getFlags()));
        super.onCreate(savedInstanceState);
        if (isFinishing()) return;
        if (mOnlyFront) {
            finish();
            return;
        }
        if (mMustWait) waitForInstallText();
    }

    /** super.onCreate() 가 «지금 열어도 되는지» 물음. */
    @Override
    protected boolean shouldLaunchImmediately() {
        if (mLink != null) {
            stopWaitingOne();
            return true;
        }
        if (!isTaskRoot()) {
            // 이미 떠 있음 = 보던 화면을 그대로 앞으로
            mOnlyFront = true;
            return false;
        }
        mMustWait = mMemory.needed();
        return !mMustWait;
    }

    @Override
    protected void onStart() {
        super.onStart();
        mVisible = true;
        openIfReady();
    }

    @Override
    protected void onStop() {
        mVisible = false;
        super.onStop();
    }

    @Override
    protected void onDestroy() {
        if (mReader != null) mReader.cancel();
        if (sWaiting != null && sWaiting.get() == this) sWaiting = null;
        super.onDestroy();
    }

    private void waitForInstallText() {
        sWaiting = new WeakReference<>(this);
        mWaitFrom = SystemClock.elapsedRealtime();
        mReader = new InstallTextReader();
        mReader.start(this, (answered, text) -> {
            if (isFinishing() || isDestroyed()) return;
            mAsked = answered ? ANSWERED : MISSED;
            mInvite = Invite.find(text);
            mReady = true;
            openIfReady();
        });
    }

    /** 기다리는 사이 다른 앱으로 갔으면 돌아왔을 때 엶. */
    private void openIfReady() {
        if (!mReady || !mVisible || isFinishing()) return;
        mReady = false;
        launchTwa();
    }

    private void stopWaitingOne() {
        StartActivity other = sWaiting == null ? null : sWaiting.get();
        sWaiting = null;
        if (other == null || other == this) return;
        if (other.mReader != null) other.mReader.cancel();
        other.mReady = false;
        other.finish();
    }

    @Override
    protected void launchTwa() {
        // 코드는 기록에 남기지 않음
        Log.i(TAG, "open kind=" + (mLink != null ? "link" : mInvite != null ? "code"
                : mAsked == ANSWERED ? "none" : mAsked == MISSED ? "missed" : "plain")
                + " waited=" + (mWaitFrom == 0 ? 0 : SystemClock.elapsedRealtime() - mWaitFrom));
        dropOldSplash();
        super.launchTwa();
        removeEnglishShortcut();
    }

    @Nullable
    @Override
    protected Uri getUrlForIntent(Intent intent) {
        return mLink;
    }

    @Override
    protected Uri getLaunchingUrl() {
        if (mLink != null) return mLink;
        return Uri.parse(mInvite != null ? mInvite.url() : ClassLinks.HOME);
    }

    @Override
    protected TwaLauncher createTwaLauncher() {
        // 번호가 일감마다 같아서, 떠 있는 앱에 온 링크는 새 창 없이 그 창의 주소를 바꿈
        return new TwaLauncher(this, chromeOrNull(), SessionStore.makeSessionId(getTaskId()),
                new SharedPreferencesTokenStore(this)) {
            @Override
            public void launch(TrustedWebActivityIntentBuilder twaBuilder,
                    CustomTabsCallback customTabsCallback,
                    @Nullable SplashScreenStrategy splashScreenStrategy,
                    @Nullable Runnable completionCallback,
                    TwaLauncher.FallbackStrategy fallbackStrategy) {
                super.launch(twaBuilder, customTabsCallback, splashScreenStrategy, () -> {
                    rememberAsked();
                    if (completionCallback != null) completionCallback.run();
                }, fallbackStrategy);
            }
        };
    }

    /**
     * 브라우저에 넘긴 뒤에야 적음. 그 전에 죽으면 다음에 다시 읽음.
     * 코드가 있으면 그 쪽이 정말 열린 뒤에 done 으로 바뀜({@link Signals}).
     */
    private void rememberAsked() {
        if (mAsked == ANSWERED && mInvite == null) mMemory.done();
        else if (mAsked != NOT_ASKED) mMemory.missed();
        mAsked = NOT_ASKED;
    }

    /** 라이브러리는 시작 그림을 앱이 갱신될 때만 다시 씀. 밝은 · 어두운 화면이 바뀌면 옛 그림이 남으므로 늘 새로 쓰게 함. */
    private void dropOldSplash() {
        File old = new File(getFilesDir(), "twa_splash/splash_image.png");
        if (old.exists() && !old.delete()) Log.w(TAG, "splash");
    }

    @Override
    protected CustomTabsCallback getCustomTabsCallback() {
        return new Signals(mInvite == null ? null : mMemory);
    }

    /** 크롬이 보내는 신호. 이 화면이 닫힌 뒤에도 오므로 화면을 붙잡지 않음. */
    private static final class Signals extends CustomTabsCallback {
        private final FirstPage mPage = new FirstPage();
        @Nullable private final ReadMemory mMemory;

        /** memory = 코드로 열 때만. 그 쪽이 열리면 «읽음»으로 적음. */
        Signals(@Nullable ReadMemory memory) {
            mMemory = memory;
        }

        @Override
        public void onNavigationEvent(int event, @Nullable Bundle extras) {
            if (mMemory != null && mPage.opened(event)) mMemory.done();
        }

        /** 라이브러리 기본은 인터넷이 끊기거나 쪽이 없을 때 앱을 일부러 죽임. 그러지 않게 함. */
        @Nullable
        @Override
        public Bundle extraCallbackWithResult(@NonNull String callbackName,
                @Nullable Bundle args) {
            return Bundle.EMPTY;
        }
    }

    /** 크롬이 깔려 있고 켜져 있으면 크롬, 아니면 null(라이브러리가 고름). */
    @Nullable
    private String chromeOrNull() {
        PackageManager pm = getPackageManager();
        Intent service = new Intent(CustomTabsService.ACTION_CUSTOM_TABS_CONNECTION)
                .setPackage(CHROME);
        ResolveInfo info = pm.resolveService(service, PackageManager.GET_RESOLVED_FILTER);
        if (info == null) return null;
        boolean fits = ChromeLegacyUtils.supportsTrustedWebActivities(pm, CHROME)
                || (info.filter != null && info.filter.hasCategory(
                        CustomTabsService.TRUSTED_WEB_ACTIVITY_CATEGORY));
        return fits ? CHROME : null;
    }

    /** 라이브러리가 아이콘 길게 누르기에 넣는 영어 줄(Site Settings)을 뺌. */
    private void removeEnglishShortcut() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.N_MR1) return;
        ShortcutManager shortcuts = getSystemService(ShortcutManager.class);
        if (shortcuts == null) return;
        try {
            shortcuts.removeDynamicShortcuts(Collections.singletonList(
                    ManageDataLauncherActivity.SITE_SETTINGS_SHORTCUT_ID));
        } catch (RuntimeException e) {
            Log.w(TAG, "shortcut", e);
        }
    }

    @Nullable
    private static Uri linkOf(Intent intent) {
        if (!Intent.ACTION_VIEW.equals(intent.getAction())) return null;
        String url = ClassLinks.accept(intent.getDataString());
        return url == null ? null : Uri.parse(url);
    }

    /** 밖에서 온 것 가운데 우리 주소와 깃발만 남김. */
    private Intent cleanIntent(int flags) {
        Intent clean = mLink != null
                ? new Intent(Intent.ACTION_VIEW, mLink)
                : new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        return clean.setComponent(getComponentName()).setFlags(flags);
    }
}
