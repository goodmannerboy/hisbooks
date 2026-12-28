package io.github.goodmannerboy.hisclass;

import android.Manifest;
import android.app.Notification;
import android.os.Bundle;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.annotation.RequiresPermission;
import androidx.browser.trusted.TrustedWebActivityCallbackRemote;

import com.google.androidbrowserhelper.trusted.DelegationService;

/** 크롬이 받은 알림을 히즈클래스 이름과 아이콘으로 띄움. 갈래 이름만 우리 것으로 바꿈. */
public class NotifyService extends DelegationService {
    /** 라이브러리와 크롬이 허락을 물을 때 갈래 이름을 담는 칸. */
    private static final String KEY_CHANNEL = "notificationChannelName";

    @Override
    @RequiresPermission(Manifest.permission.POST_NOTIFICATIONS)
    public boolean onNotifyNotificationWithChannel(@NonNull String platformTag, int platformId,
            @NonNull Notification notification, @NonNull String channelName) {
        return super.onNotifyNotificationWithChannel(platformTag, platformId, notification,
                getString(R.string.notify_channel));
    }

    @Override
    @RequiresPermission(Manifest.permission.POST_NOTIFICATIONS)
    public boolean onAreNotificationsEnabled(@NonNull String channelName) {
        return super.onAreNotificationsEnabled(getString(R.string.notify_channel));
    }

    @Nullable
    @Override
    public Bundle onExtraCommand(@NonNull String commandName, @NonNull Bundle args,
            @Nullable TrustedWebActivityCallbackRemote callback) {
        Bundle ours = new Bundle(args);
        if (ours.containsKey(KEY_CHANNEL)) {
            ours.putString(KEY_CHANNEL, getString(R.string.notify_channel));
        }
        return super.onExtraCommand(commandName, ours, callback);
    }
}
