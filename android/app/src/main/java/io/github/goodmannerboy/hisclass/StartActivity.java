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
import android.widget.TextView;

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

import java.util.Collections;

/** 앱을 켜면 히즈클래스를 크롬 전체 화면으로 엶. 처음 켤 때만 스토어가 넘겨 준 글을 기다림. */
public class StartActivity extends LauncherActivity {
    private static final String TAG = "HisClass";
    private static final String CHROME = "com.android.chrome";
    private static final String WAIT_PAGE = "wait_page";

    private static final int NOT_ASKED = 0;
    private static final int ANSWERED = 1;
    private static final int MISSED = 2;

    private ReadMemory mMemory;
    @Nullable private Uri mLink;
    @Nullable private Invite mInvite;
    @Nullable private InstallTextReader mReader;
    @Nullable private ChromeAsk mChromeAsk;
    @Nullable private Signals mSignals;
    @Nullable private TwaLauncher mLauncher;
    private int mAsked = NOT_ASKED;
    private long mWaitFrom;
    private boolean mMustWait;
    private boolean mOnlyFront;
    private boolean mStartOver;
    private boolean mReady;
    private boolean mVisible;
    private boolean mChromeKnown;
    private boolean mChromeNew;
    private boolean mTold;
    /** 크롬 첫 화면을 띄워 두고 쪽이 열리기를 기다리는 중 */
    private boolean mWaitPage;
    /** 그렇게 기다리다 앱이 꺼졌다 살아남 */
    private boolean mWaitedBefore;
    /** 크롬에 넘긴 뒤 이 화면을 닫는 일. 크롬이 다 그려 이 화면을 덮은 뒤({@link #onStop})에 함 */
    @Nullable private Runnable mClose;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        mMemory = new ReadMemory(this);
        mLink = linkOf(getIntent());
        mWaitedBefore = savedInstanceState != null && savedInstanceState.getBoolean(WAIT_PAGE);
        setIntent(cleanIntent(getIntent().getFlags()));
        super.onCreate(savedInstanceState);
        if (isFinishing()) return;
        if (mStartOver) {
            startActivity(cleanIntent(
                    Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK));
        }
        if (mStartOver || mOnlyFront) {
            finish();
            return;
        }
        if (mMustWait) waitForInstallText();
    }

    /** super.onCreate() 가 «지금 열어도 되는지» 물음. */
    @Override
    protected boolean shouldLaunchImmediately() {
        if (mLink != null) {
            // 이미 떠 있거나 글을 기다리는 중 = 우리 일감을 비우고 링크로 새로 엶.
            // 떠 있는 창의 주소를 바꾸는 일은 크롬 판마다 달라서 맡기지 않음.
            // 비우고 온 것이면 다시 비우지 않음
            mStartOver = !isTaskRoot()
                    && (getIntent().getFlags() & Intent.FLAG_ACTIVITY_CLEAR_TASK) == 0;
            return !mStartOver;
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
        if (!mChromeKnown && mChromeAsk == null) askChrome();
        openIfReady();
    }

    /** 쪽이 열렸으면 이 화면은 이미 닫혔음. 그러니 크롬 첫 화면에서 «뒤로»를 누른 것 = 안내부터 다시. */
    @Override
    protected void onRestart() {
        super.onRestart();
        if (!mWaitPage) return;
        mWaitPage = false;
        mReady = true;
        mTold = false;
        // 그사이 크롬을 따로 열어 봤을 수도 있어 다시 물음
        mChromeKnown = false;
        if (mChromeAsk != null) mChromeAsk.cancel();
        mChromeAsk = null;
    }

    @Override
    protected void onSaveInstanceState(@NonNull Bundle outState) {
        super.onSaveInstanceState(outState);
        outState.putBoolean(WAIT_PAGE, mWaitPage);
    }

    @Override
    protected void onResume() {
        super.onResume();
        // 크롬이 이 화면을 덮기 전에 «뒤로»로 돌아옴 = 앱을 닫는 것
        close();
    }

    @Override
    protected void onStop() {
        mVisible = false;
        super.onStop();
        close();
    }

    private void close() {
        Runnable close = mClose;
        mClose = null;
        if (close != null) close.run();
    }

    @Override
    protected void onDestroy() {
        if (mReader != null) mReader.cancel();
        if (mChromeAsk != null) mChromeAsk.cancel();
        if (mSignals != null) mSignals.mOnPage = null;
        super.onDestroy();
    }

    private void waitForInstallText() {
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

    /** 크롬을 한 번도 안 연 폰이면 크롬이 제 첫 화면부터 띄움. 놀라지 않게 먼저 알려 주려고 물어봄. */
    private void askChrome() {
        String chrome = ChromeAsk.needed(this) ? chromeOrNull() : null;
        if (chrome == null) {
            chromeIs(false);
            return;
        }
        mChromeAsk = new ChromeAsk(this);
        mChromeAsk.start(chrome, never -> {
            chromeIs(never);
            openIfReady();
        });
    }

    private void chromeIs(boolean never) {
        mChromeKnown = true;
        mChromeNew = never;
        // 크롬 첫 화면은 지났고 히즈클래스를 보다가 나온 것이었음
        if (mWaitedBefore && !never) finish();
        mWaitedBefore = false;
    }

    /** 기다리는 사이 다른 앱으로 갔으면 돌아왔을 때 엶. */
    private void openIfReady() {
        if (!mReady || !mChromeKnown || !mVisible || isFinishing()) return;
        if (mChromeNew && !mTold) {
            tellAboutChrome();
            return;
        }
        mReady = false;
        openChrome();
    }

    private void tellAboutChrome() {
        if (findViewById(R.id.first_chrome) != null) return;
        setContentView(R.layout.first_chrome);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            findViewById(R.id.first_chrome_title).setAccessibilityHeading(true);
        }
        keepWords(findViewById(R.id.first_chrome_title));
        keepWords(findViewById(R.id.first_chrome_line));
        findViewById(R.id.first_chrome_go).setOnClickListener(v -> {
            mTold = true;
            openIfReady();
        });
    }

    /** 한국어는 글자마다 줄이 끊길 수 있음 → 큰 글자에서도 낱말 사이에서만 끊기게 함. 읽어 주는 글은 그대로. */
    private static void keepWords(TextView view) {
        CharSequence plain = view.getText();
        view.setContentDescription(plain);
        view.setText(plain.toString().replaceAll("(?<=[가-힣)])(?=[가-힣(])", "\uFEFF"));
    }

    /** 기다릴 글이 없을 때 라이브러리가 부름. 여는 때는 {@link #openIfReady} 가 정함. */
    @Override
    protected void launchTwa() {
        mReady = true;
        openIfReady();
    }

    private void openChrome() {
        // 코드는 기록에 남기지 않음
        Log.i(TAG, "open kind=" + (mLink != null ? "link" : mInvite != null ? "code"
                : mAsked == ANSWERED ? "none" : mAsked == MISSED ? "missed" : "plain")
                + " waited=" + (mWaitFrom == 0 ? 0 : SystemClock.elapsedRealtime() - mWaitFrom)
                + (mChromeNew ? " chrome=new" : ""));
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
        return Uri.parse(ClassLinks.inApp(mInvite != null ? mInvite.url() : ClassLinks.HOME));
    }

    @Override
    protected TwaLauncher createTwaLauncher() {
        // 라이브러리 기본과 같고, 고르는 크롬과 넘긴 뒤에 할 일만 다름
        if (mLauncher != null) mLauncher.destroy();
        mLauncher = new TwaLauncher(this, chromeOrNull(), SessionStore.makeSessionId(getTaskId()),
                new SharedPreferencesTokenStore(this)) {
            @Override
            public void launch(TrustedWebActivityIntentBuilder twaBuilder,
                    CustomTabsCallback customTabsCallback,
                    @Nullable SplashScreenStrategy splashScreenStrategy,
                    @Nullable Runnable completionCallback,
                    TwaLauncher.FallbackStrategy fallbackStrategy) {
                super.launch(twaBuilder, customTabsCallback, splashScreenStrategy, () -> {
                    rememberAsked();
                    // 라이브러리가 준 일 = 이 화면을 바로 닫기. 크롬 첫 화면이 뜨는 폰에서는 «뒤로»로 돌아올 자리라서
                    // 남겨 두고, 쪽이 열리면 닫음
                    // 여느 때도 바로 닫으면 크롬이 그리기 전까지 폰의 바탕화면이 비침 → 크롬이 덮은 뒤에 닫음
                    if (mChromeNew) mWaitPage = true;
                    else if (mVisible) mClose = completionCallback;
                    else if (completionCallback != null) completionCallback.run();
                }, fallbackStrategy);
            }
        };
        return mLauncher;
    }

    /**
     * 브라우저에 넘긴 뒤에야 적음. 그 전에 죽으면 다음에 다시 읽음.
     * 코드가 있으면 그 쪽이 정말 열린 뒤에 done 으로 바뀜({@link Signals}).
     * 크롬 첫 화면에서 그만둔 것은 읽어 본 번수에 넣지 않음.
     */
    private void rememberAsked() {
        if (mAsked == ANSWERED && mInvite == null) mMemory.done();
        else if (mAsked != NOT_ASKED && !mChromeNew) mMemory.missed();
        mAsked = NOT_ASKED;
    }

    @Override
    protected CustomTabsCallback getCustomTabsCallback() {
        mSignals = new Signals(mInvite == null ? null : mMemory);
        if (mChromeNew) mSignals.mOnPage = this::finish;
        return mSignals;
    }

    /** 크롬이 보내는 신호. 이 화면이 닫힌 뒤에도 오므로 화면을 붙잡지 않음. */
    private static final class Signals extends CustomTabsCallback {
        private final FirstPage mPage = new FirstPage();
        @Nullable private final ReadMemory mMemory;
        /** 쪽을 열기 시작할 때(= 크롬 첫 화면을 지남) 한 번 */
        @Nullable private Runnable mOnPage;

        /** memory = 코드로 열 때만. 그 쪽이 열리면 «읽음»으로 적음. */
        Signals(@Nullable ReadMemory memory) {
            mMemory = memory;
        }

        @Override
        public void onNavigationEvent(int event, @Nullable Bundle extras) {
            if (mMemory != null && mPage.opened(event)) mMemory.done();
            Runnable onPage = mOnPage;
            mOnPage = null;
            if (onPage != null) onPage.run();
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
        return url == null ? null : Uri.parse(ClassLinks.inApp(url));
    }

    /** 밖에서 온 것 가운데 우리 주소와 깃발만 남김. */
    private Intent cleanIntent(int flags) {
        Intent clean = mLink != null
                ? new Intent(Intent.ACTION_VIEW, mLink)
                : new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        return clean.setComponent(getComponentName()).setFlags(flags);
    }
}
