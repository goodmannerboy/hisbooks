import UIKit
import UserNotifications

@main
final class AppDelegate: UIResponder, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    /// 화면이 생기기 전에 온 알림 누름(강의 번호)
    static var early: [String]?
    /// 마지막으로 다룬 누름(켜질 때 두 길로 함께 올 수 있어 한 번만 다룸)
    private static var handled = ""

    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        UNUserNotificationCenter.current().delegate = self
        return true
    }

    // MARK: 애플 알림 토큰

    func application(_ application: UIApplication, didRegisterForRemoteNotificationsWithDeviceToken deviceToken: Data) {
        Push.shared.got(deviceToken)
    }

    func application(_ application: UIApplication, didFailToRegisterForRemoteNotificationsWithError error: any Error) {
        Push.shared.failed()
    }

    // MARK: 알림

    /// 앱을 보고 있을 때도 배너로 보임
    nonisolated func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                            withCompletionHandler completionHandler: @escaping @Sendable (UNNotificationPresentationOptions) -> Void) {
        completionHandler([.banner, .list, .sound])
    }

    nonisolated func userNotificationCenter(_ center: UNUserNotificationCenter, didReceive response: UNNotificationResponse,
                                            withCompletionHandler completionHandler: @escaping @Sendable () -> Void) {
        let tap = Tap(response)
        DispatchQueue.main.async {
            AppDelegate.tapped(tap)
            completionHandler()
        }
    }

    static func tapped(_ tap: Tap) {
        guard tap.opens, tap.mark != handled else { return }
        handled = tap.mark
        let scenes = UIApplication.shared.connectedScenes.compactMap { $0.delegate as? SceneDelegate }
        if let s = scenes.first(where: { $0.window != nil }) { s.notice(tap.ids) } else { early = tap.ids }
    }
}

/// 알림을 누른 일 하나
struct Tap: Sendable {
    let mark: String
    let ids: [String]
    /// 알림을 눌러 연 것(지우기가 아님)
    let opens: Bool

    init(_ r: UNNotificationResponse) {
        let n = r.notification
        mark = n.request.identifier + "|" + String(n.date.timeIntervalSince1970)
        ids = Route.ids(n.request.content.userInfo["ids"])
        opens = r.actionIdentifier == UNNotificationDefaultActionIdentifier
    }
}
