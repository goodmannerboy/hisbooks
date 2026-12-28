import UIKit
import UserNotifications

/// 애플 알림: 허락 · 토큰 · 폰 안 알림.
@MainActor
final class Push {
    static let shared = Push()

    /// 'default' · 'granted' · 'denied'
    private(set) var permission = "default"
    /// 앱이 켜져 있는 동안 토큰이 바뀜(웹이 다시 저장하게)
    var tokenChanged: (() -> Void)?

    private static let onKey = "push.on"
    private static let tokenKey = "push.token"
    private let store = UserDefaults.standard
    /// 이번 실행에서 애플이 준 토큰
    private var fresh = ""
    private var waiting: [Int: (String) -> Void] = [:]
    private var ticket = 0

    /// 웹이 구독 중인지
    private var isOn: Bool {
        get { store.bool(forKey: Push.onKey) }
        set { store.set(newValue, forKey: Push.onKey) }
    }
    /// 웹에 마지막으로 알려 준 토큰
    private var told: String {
        get { store.string(forKey: Push.tokenKey) ?? "" }
        set { store.set(newValue, forKey: Push.tokenKey) }
    }

    /// 토큰이 어느 애플 서버 것인지. 스토어 · 테스트플라이트 판에는 embedded.mobileprovision 이 없거나 production 으로 적혀 있음.
    let env: String = {
#if DEBUG
        return "dev"
#else
        guard let url = Bundle.main.url(forResource: "embedded", withExtension: "mobileprovision"),
              let data = try? Data(contentsOf: url) else { return "prod" }
        return Push.isDevelopment(profile: String(decoding: data, as: UTF8.self)) ? "dev" : "prod"
#endif
    }()

    nonisolated static func isDevelopment(profile text: String) -> Bool {
        text.range(of: "<key>aps-environment</key>\\s*<string>development</string>", options: .regularExpression) != nil
    }

    // MARK: 허락

    nonisolated static func word(_ s: UNAuthorizationStatus) -> String {
        switch s {
        case .notDetermined: return "default"
        case .denied: return "denied"
        case .authorized, .provisional, .ephemeral: return "granted"
        @unknown default: return "default"
        }
    }

    func readPermission(_ done: @escaping (String) -> Void) {
        UNUserNotificationCenter.current().getNotificationSettings { settings in
            let p = Push.word(settings.authorizationStatus)
            DispatchQueue.main.async {
                self.permission = p
                done(p)
            }
        }
    }

    func ask(_ done: @escaping (String) -> Void) {
        UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound]) { _, _ in
            DispatchQueue.main.async { self.readPermission(done) }
        }
    }

    // MARK: 구독

    /// 앱을 켤 때: 구독 중이면 토큰을 새로 받아 둠(애플 권고)
    func wake() {
        if isOn && permission == "granted" { token(within: 15) { _ in } }
    }

    /// 웹이 «켜기»: 토큰을 받아 돌려줌 · 못 받으면 빈 글
    func subscribe(_ done: @escaping (String) -> Void) {
        readPermission { p in
            guard p == "granted" else { done(""); return }
            self.token(within: 15) { t in
                if !t.isEmpty { self.isOn = true; self.told = t }
                done(t)
            }
        }
    }

    /// 지금 구독: 새 토큰을 잠깐 기다리고, 늦으면 지난번 것(인터넷이 느려도 구독이 없는 것으로 보이지 않게)
    func current(_ done: @escaping (String) -> Void) {
        guard isOn else { done(""); return }
        readPermission { p in
            guard p == "granted", self.isOn else { done(""); return }
            self.token(within: 4) { t in
                guard self.isOn else { done(""); return }
                if !t.isEmpty { self.told = t }
                done(t.isEmpty ? self.told : t)
            }
        }
    }

    /// 웹이 구독을 거둠(나가기)
    func unsubscribe() {
        isOn = false
        told = ""
        fresh = ""
        UIApplication.shared.unregisterForRemoteNotifications()
    }

    /// 로그인이 없어짐: 구독이 남아 있으면 함께 거둠
    func left() {
        if isOn { unsubscribe() }
    }

    private func token(within seconds: Double, _ done: @escaping (String) -> Void) {
#if DEBUG
        if let fake = Config.fakeToken { done(fake); return }
#endif
        if !fresh.isEmpty { done(fresh); return }
        ticket += 1
        let mine = ticket
        waiting[mine] = done
        DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { self.waiting.removeValue(forKey: mine)?("") }
        UIApplication.shared.registerForRemoteNotifications()
    }

    private func answer(_ t: String) {
        let all = waiting.sorted { $0.key < $1.key }
        waiting = [:]
        for w in all { w.value(t) }
    }

    // MARK: 애플의 답(앱 대리자가 넘겨 줌)

    func got(_ data: Data) {
        fresh = data.map { String(format: "%02x", $0) }.joined()
        answer(fresh)
        if isOn && !told.isEmpty && told != fresh {
            told = fresh
            tokenChanged?()
        }
    }

    func failed() { answer("") }

    // MARK: 폰 안 알림

    func note(title: String, body: String, ids: [String], _ done: @escaping (Bool) -> Void) {
        let c = UNMutableNotificationContent()
        c.title = String(title.prefix(80))
        c.body = String(body.prefix(200))
        c.sound = .default
        c.userInfo = ["ids": ids]
        let r = UNNotificationRequest(identifier: "note-" + UUID().uuidString, content: c, trigger: nil)
        UNUserNotificationCenter.current().add(r) { error in
            let ok = error == nil
            DispatchQueue.main.async { done(ok) }
        }
    }
}
