import UIKit
import WebKit

/// 무엇을 먼저 열지 정함: 앱 주소(hisclass:// · 누른 우리 링크) → 누른 알림 → 클립보드의 설치 링크 → 첫 화면.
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
        Config.step("켜짐")
        prepare {
            Config.step("준비 끝 · 앞에 있음 \(scene.activationState == .foregroundActive)")
            let w = UIWindow(windowScene: scene)
            w.backgroundColor = Look.paper
#if DEBUG
            if Config.dark { w.overrideUserInterfaceStyle = .dark }
#endif
            w.rootViewController = self.screen
            self.window = w
            w.makeKeyAndVisible()
            if let r = connectionOptions.notificationResponse { AppDelegate.tapped(Tap(r)) }
            if let ids = AppDelegate.early { AppDelegate.early = nil; self.notice(ids) }
            self.take(connectionOptions.urlContexts)
            self.follow(connectionOptions.userActivities)
#if DEBUG
            if let u = Config.link { self.follow(u) }
#endif
            self.ready = true
            if scene.activationState == .foregroundActive { self.wake() }
            // 무슨 일이 있어도 덮개에 머물지 않음(살피는 중이면 2.5초 안에 답이 옴 · 붙여넣기 화면은 누를 때까지 둠)
            DispatchQueue.main.asyncAfter(deadline: .now() + 6) {
                if !self.clip.busy && !self.screen.asking { self.openStart() }
            }
        }
    }

    func scene(_ scene: UIScene, openURLContexts URLContexts: Set<UIOpenURLContext>) {
        take(URLContexts)
    }

    func scene(_ scene: UIScene, continue userActivity: NSUserActivity) {
        follow([userActivity])
    }

    func sceneDidBecomeActive(_ scene: UIScene) {
        if ready { wake() }
    }

    /// 알림을 누름(붙여넣기 화면이 떠 있었으면 걷음)
    func notice(_ ids: [String]) {
        let asking = screen.asking
        if asking { clip.skip() }
        if screen.started { screen.notice(ids) } else if asking { screen.open(route.notice(ids)) } else { first = route.notice(ids) }
    }

    /// `hisclass://i?c=…` 로 열림
    private func take(_ urls: Set<UIOpenURLContext>) {
        guard let i = urls.compactMap({ route.invite(fromScheme: $0.url) }).first else { return }
        clip.leave()
        go(route.invite(i))
    }

    /// 카톡이나 사파리에서 누른 우리 주소로 열림
    private func follow(_ acts: Set<NSUserActivity>) {
        if let u = acts.first(where: { $0.activityType == NSUserActivityTypeBrowsingWeb })?.webpageURL { follow(u) }
    }

    private func follow(_ url: URL) {
        switch route.link(url) {
        case .invite(let i): clip.leave(); go(route.invite(i))
        case .lecture(let id): go(route.lecture(id))
        case .notice(let ids): notice(ids)
        case nil: break
        }
    }

    private func go(_ url: URL) {
        if screen.asking { clip.skip() }
        if screen.started || screen.asking { screen.open(url) } else { first = url }
    }

    /// 앞으로 올 때마다: 허락 상태를 다시 읽고 · 클립보드에 설치 링크가 있는지 봄
    private func wake() {
        Push.shared.readPermission(within: 2) { p in
            Config.step("허락 " + p)
            self.screen.refresh(again: false)
            if !self.awake {
                self.awake = true
                Push.shared.wake()
            }
            if self.first != nil { self.openStart(); return }
            if self.clip.busy { return }
            self.clip.look(everIn: self.screen.everIn) { self.found($0) }
        }
        screen.cameBack()
    }

    private func found(_ f: Clip.Found) {
        Config.step("클립보드 \(f)")
        switch f {
        case .invite(let i):
            screen.open(route.invite(i))
        case .ask(let ours):
            ask(ours)
        case .nothing:
            screen.endAsk()
            openStart()
        case .unsure:
            if !screen.asking { openStart() }
        }
    }

    /// 읽지 않고 «붙여넣기» 단추를 보임
    private func ask(_ ours: Bool) {
        guard #available(iOS 16.0, *) else { openStart(); return }
        screen.ask(ours: ours, pasted: { [weak self] text in
            guard let self = self, self.screen.asking else { return }
            if let i = self.clip.took(text) {
                self.screen.open(self.route.invite(i))
            } else {
                self.screen.endAsk()
                self.openStart()
            }
        }, skipped: { [weak self] in
            guard let self = self else { return }
            self.clip.skip()
            self.screen.endAsk()
            self.openStart()
        })
    }

    private func openStart() {
        guard !screen.started else { return }
        let u = first ?? route.start
        first = nil
        screen.open(u)
    }

#if DEBUG
    private var cleared = false
#endif

    private func prepare(_ go: @escaping () -> Void) {
#if DEBUG
        if Config.reset {
            if let id = Bundle.main.bundleIdentifier { UserDefaults.standard.removePersistentDomain(forName: id) }
            Keeper.standard.wipe()
            // 끝났다는 답이 안 올 수 있어(iOS 27 가상 기기 · 스크린 타임 기록을 지우는 자리로 보임) 그것은 빼고, 길어도 8초만 기다림
            let types = WKWebsiteDataStore.allWebsiteDataTypes().filter { !$0.contains("ScreenTime") }
            let on = { (how: String) in
                if self.cleared { return }
                self.cleared = true
                Config.step(how)
                go()
            }
            WKWebsiteDataStore.default().removeData(ofTypes: types, modifiedSince: .distantPast) { on("지움") }
            DispatchQueue.main.asyncAfter(deadline: .now() + 8) { on("지우기 답 없음") }
            return
        }
#endif
        go()
    }
}
