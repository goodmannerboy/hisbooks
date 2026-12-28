package io.github.goodmannerboy.hisclass;

import androidx.browser.customtabs.CustomTabsCallback;

/** 크롬이 알려 주는 신호로 첫 쪽이 정말 열렸는지 가림. 인터넷이 끊겨 «인터넷 없음» 쪽이 뜬 것은 세지 않음. */
final class FirstPage {
    private boolean mFailed;
    private boolean mOpened;

    /** 처음으로 제대로 열린 그때만 true. */
    boolean opened(int event) {
        if (event == CustomTabsCallback.NAVIGATION_STARTED) mFailed = false;
        if (event == CustomTabsCallback.NAVIGATION_FAILED) mFailed = true;
        if (event != CustomTabsCallback.NAVIGATION_FINISHED || mFailed || mOpened) return false;
        mOpened = true;
        return true;
    }
}
