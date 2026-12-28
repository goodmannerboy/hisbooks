import UIKit
import WebKit

/// 무엇을 먼저 열지 정함: 앱 주소(hisclass://) → 누른 알림 → 클립보드의 설치 링크 → 첫 화면.
final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    private let route = Route(base: Config.base)
    private lazy var clip = Clip(route: route)
    private lazy var screen = WebScreen(route: route, keeper: .standard)
    /// 첫 화면으로 열 주소
    private var first: URL?
    private var ready = false
    private var awake = false

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let scene = scene as? UIWindowScene else { return }
        prepare {
            let w = UIWindow(windowScene: scene)
            w.backgroundColor = Look.paper
            w.rootViewController = self.screen
            self.window = w
            w.makeKeyAndVisible()
            if let r = connectionOptions.notificationResponse { AppDelegate.tapped(Tap(r)) }
            if let ids = AppDelegate.early { AppDelegate.early = nil; self.notice(ids) }
            self.take(connectionOptions.urlContexts)
            self.ready = true
            if scene.activationState == .foregroundActive { self.wake() }
        }
    }

    func scene(_ scene: UIScene, openURLContexts URLContexts: Set<UIOpenURLContext>) {
        take(URLContexts)
    }

    func sceneDidBecomeActive(_ scene: UIScene) {
        if ready { wake() }
    }

    /// 알림을 누름
    func notice(_ ids: [String]) {
        if screen.started { screen.notice(ids) } else { first = route.notice(ids) }
    }

    /// `hisclass://i?c=…` 로 열림
    private func take(_ urls: Set<UIOpenURLContext>) {
        guard let i = urls.compactMap({ route.invite(fromScheme: $0.url) }).first else { return }
        clip.leave(.general)
        if screen.started { screen.open(route.invite(i)) } else { first = route.invite(i) }
    }

    /// 앞으로 올 때마다: 허락 상태를 다시 읽고 · 클립보드에 설치 링크가 있는지 봄
    private func wake() {
        Push.shared.readPermission { _ in
            self.screen.refresh(again: false)
            if !self.awake {
                self.awake = true
                Push.shared.wake()
                // 무슨 일이 있어도 빈 화면으로 두지 않음(붙여넣기 창에 답하는 중이면 그 답을 기다림)
                DispatchQueue.main.asyncAfter(deadline: .now() + 4) {
                    if !self.clip.busy { self.openStart() }
                }
            }
            if self.first != nil { self.openStart(); return }
            if self.clip.busy { return }
            self.clip.look(everIn: self.screen.everIn) { invite in
                if let i = invite { self.screen.open(self.route.invite(i)) } else { self.openStart() }
            }
        }
        screen.cameBack()
    }

    private func openStart() {
        guard !screen.started else { return }
        let u = first ?? route.start
        first = nil
        screen.open(u)
    }

    private func prepare(_ go: @escaping () -> Void) {
#if DEBUG
        if Config.reset {
            if let id = Bundle.main.bundleIdentifier { UserDefaults.standard.removePersistentDomain(forName: id) }
            Keeper.standard.wipe()
            WKWebsiteDataStore.default().removeData(ofTypes: WKWebsiteDataStore.allWebsiteDataTypes(), modifiedSince: .distantPast) { go() }
            return
        }
#endif
        go()
    }
}
