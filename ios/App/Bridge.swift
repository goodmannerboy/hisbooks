import UIKit
import WebKit

/// 웹(shim.js)이 앱을 부르는 다리: `webkit.messageHandlers.hc.postMessage({f: …})` → 약속으로 답함.
/// 유튜브 틀 같은 남의 화면도 부를 수 있으므로, 맨 위 틀 · 우리 서버 · 우리 쪽인지 앱에서 먼저 봄.
@MainActor
final class Bridge: NSObject, WKScriptMessageHandlerWithReply {
    static let name = "hc"

    private let route: Route
    private let keeper: Keeper
    /// 로그인한 적이 있음(클립보드를 덜 보게)
    private static let everKey = "ever.in"

    /// 앞으로 열 쪽에 넣을 값(허락 · 지킴이)이 바뀜
    var changed: (() -> Void)?
    /// 웹이 첫 그림을 그림
    var drawn: (() -> Void)?

    init(route: Route, keeper: Keeper) {
        self.route = route
        self.keeper = keeper
        super.init()
        if Keeper.hasLogin(keeper.read()) { UserDefaults.standard.set(true, forKey: Bridge.everKey) }
    }

    var everIn: Bool { UserDefaults.standard.bool(forKey: Bridge.everKey) }
    /// 지금 로그인되어 있음
    var signedIn: Bool { Keeper.hasLogin(keeper.read()) }

    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage,
                               replyHandler: @escaping @MainActor @Sendable (Any?, String?) -> Void) {
        let frame = message.frameInfo, from = frame.securityOrigin
        guard route.mayTalk(mainFrame: frame.isMainFrame, scheme: from.protocol, host: from.host, port: from.port, page: message.webView?.url),
              let body = message.body as? [String: Any], let f = body["f"] as? String else {
            replyHandler(nil, "no")
            return
        }
        let push = Push.shared
        switch f {
        case "perm":
            push.readPermission { replyHandler($0, nil) }
        case "ask":
            push.ask { p in
                self.changed?()
                replyHandler(p, nil)
            }
        case "sub":
            push.subscribe { replyHandler(["tok": $0, "env": push.env], nil) }
        case "cur":
            push.current { replyHandler(["tok": $0, "env": push.env], nil) }
        case "unsub":
            push.unsubscribe()
            replyHandler(true, nil)
        case "note":
            push.note(title: body["t"] as? String ?? "", body: body["b"] as? String ?? "", ids: Route.ids(body["ids"])) { replyHandler($0, nil) }
        case "keep":
            if keeper.write(body["v"] as? [String: Any] ?? [:]) {
                UserDefaults.standard.set(true, forKey: Bridge.everKey)
            } else {
                push.left()
            }
            changed?()
            replyHandler(true, nil)
        case "awake":
            UIApplication.shared.isIdleTimerDisabled = body["on"] as? Bool ?? false
            replyHandler(true, nil)
        case "up":
            drawn?()
            replyHandler(true, nil)
        default:
            replyHandler(nil, "no")
        }
    }

    // MARK: 문서 시작 때 넣는 글

    /// `window.__hcInit = {perm, keep, env, ver}` + shim.js. 우리 폴더의 쪽에서만 값이 들어감.
    func script() -> WKUserScript {
        WKUserScript(source: Bridge.source(base: route.base, permission: Push.shared.permission, keep: keeper.read(), env: Push.shared.env, shim: Bridge.shim),
                     injectionTime: .atDocumentStart, forMainFrameOnly: true, in: .page)
    }

    static func source(base: URL, permission: String, keep: [String: String], env: String, shim: String) -> String {
        let value: [String: Any] = ["perm": permission, "keep": keep, "env": env, "ver": Config.version]
        guard let data = try? JSONSerialization.data(withJSONObject: value, options: [.sortedKeys]),
              let where_ = try? JSONSerialization.data(withJSONObject: base.absoluteString, options: [.fragmentsAllowed]) else { return "" }
        return "if (String(location.href).indexOf(" + String(decoding: where_, as: UTF8.self) + ") === 0) { window.__hcInit = "
            + String(decoding: data, as: UTF8.self) + "; }\n" + shim
    }

    private static let shim: String = {
        guard let url = Bundle.main.url(forResource: "shim", withExtension: "js"),
              let s = try? String(contentsOf: url, encoding: .utf8) else { return "" }
        return s
    }()
}
