package io.github.goodmannerboy.hisclass;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

import com.android.installreferrer.api.InstallReferrerClient;
import com.android.installreferrer.api.InstallReferrerStateListener;

/** 스토어가 설치할 때 넘겨 준 글을 한 번 읽음. 답은 화면 줄기에서 꼭 한 번만 줌. */
final class InstallTextReader {
    static final long LIMIT_MS = 2500;

    interface Done {
        /** answered = 스토어가 답함. text 는 비어 있을 수 있음. */
        void onDone(boolean answered, @Nullable String text);
    }

    private final Handler mMain = new Handler(Looper.getMainLooper());
    private final Runnable mLate = () -> finish(false, null);

    @Nullable private InstallReferrerClient mClient;
    @Nullable private Done mDone;

    void start(@NonNull Context context, @NonNull Done done) {
        mDone = done;
        mMain.postDelayed(mLate, LIMIT_MS);
        try {
            InstallReferrerClient client =
                    InstallReferrerClient.newBuilder(context.getApplicationContext()).build();
            mClient = client;
            client.startConnection(new InstallReferrerStateListener() {
                @Override
                public void onInstallReferrerSetupFinished(int responseCode) {
                    if (responseCode == InstallReferrerClient.InstallReferrerResponse.OK) {
                        read(client);
                    } else {
                        mMain.post(() -> finish(false, null));
                    }
                }

                @Override
                public void onInstallReferrerServiceDisconnected() {
                    mMain.post(() -> finish(false, null));
                }
            });
        } catch (RuntimeException e) {
            // 스토어가 없거나 막힌 폰
            mMain.post(mLate);
        }
    }

    /** 화면이 닫힘. 답을 주지 않고 끊기만 함. */
    void cancel() {
        mDone = null;
        close();
    }

    /** 스토어가 늦게 답해도 화면이 멈추지 않게 따로 읽음. */
    private void read(InstallReferrerClient client) {
        new Thread(() -> {
            boolean answered = false;
            String text = null;
            try {
                text = client.getInstallReferrer().getInstallReferrer();
                answered = true;
            } catch (Exception e) {
                // 그 사이에 끊김
            }
            boolean ok = answered;
            String got = text;
            mMain.post(() -> finish(ok, got));
        }, "install-text").start();
    }

    private void finish(boolean answered, @Nullable String text) {
        Done done = mDone;
        if (done == null) return;
        mDone = null;
        close();
        done.onDone(answered, text);
    }

    private void close() {
        mMain.removeCallbacks(mLate);
        InstallReferrerClient client = mClient;
        mClient = null;
        if (client == null) return;
        try {
            client.endConnection();
        } catch (RuntimeException e) {
            // 이어진 적이 없음
        }
    }
}
