import Network
import SafariServices
import UIKit
import WebKit

/// 화면 하나: 상태 줄 아래에 웹, 그 위에 «다시 열기»와 시작 덮개, 맨 위에 붙여넣기 화면.
final class WebScreen: UIViewController {
    private let route: Route
    private let bridge: Bridge
    private let scripts = WKUserContentController()
    private lazy var web = makeWeb()
    private let cover = CoverView()
    private let retryView = RetryView()
    /// 붙여넣기 화면(AskView · iOS 16 부터)
    private var askView: UIView?
    private let network = NWPathMonitor()
    private var online = true

    /// 첫 주소를 열었는지
    private(set) var started = false
    /// 마지막으로 열려던 쪽(못 열면 여기로 다시)
    private var wanted: URL?
    private var failed = false
    private var lifted = false
    /// 지금 여는 쪽의 첫 부분이 왔는지
    private var arrived = false
    private var round = 0
    /// 지금 여는 이동(쪽이 왔거나 그만두면 nil)
    private var going: WKNavigation?
    /// 웹에 지금 들어 있는 쪽: 없음(처음 · 웹이 꺼짐) · 덜 옴(오는 중이거나 오다 끊김) · 다 옴
    private enum Inside { case none, part, whole }
    private var inside = Inside.none
    /// 뒤에 있을 때 웹이 꺼짐 → 앞으로 오면 다시 엶
    private var reloadLater = false
    private var crashes: [Date] = []
    private var themeWatch: NSKeyValueObservation?
    /// 떠 있는 알림 상자를 닫을 때의 답(웹에는 꼭 한 번 답해야 함)
    private var closePanel: (() -> Void)?

    var everIn: Bool { bridge.everIn }
    var asking: Bool { askView != nil }

    init(route: Route, keeper: Keeper) {
        self.route = route
        bridge = Bridge(route: route, keeper: keeper)
        super.init(nibName: nil, bundle: nil)
        bridge.changed = { [weak self] in self?.putScript() }
        bridge.drawn = { [weak self] in self?.lift() }
        Push.shared.changed = { [weak self] again in self?.refresh(again: again) }
        scripts.addScriptMessageHandler(bridge, contentWorld: .page, name: Bridge.name)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError("init(coder:)") }

    deinit { network.cancel() }

    // MARK: 만들기

    private func makeWeb() -> WKWebView {
        let c = WKWebViewConfiguration()
        c.userContentController = scripts
        c.applicationNameForUserAgent = WebScreen.agent(system: UIDevice.current.systemVersion, pad: UIDevice.current.userInterfaceIdiom == .pad)
        c.allowsInlineMediaPlayback = true
        c.mediaTypesRequiringUserActionForPlayback = []
        if #available(iOS 15.4, *) {
            // 아이폰 사파리에는 «아무 칸이나 전체 화면»이 없음(영상만 됨) → 아이패드에서만 켬
            c.preferences.isElementFullscreenEnabled = UIDevice.current.userInterfaceIdiom == .pad
        }
        let w = WKWebView(frame: .zero, configuration: c)
        w.navigationDelegate = self
        w.uiDelegate = self
        w.allowsBackForwardNavigationGestures = true
        w.allowsLinkPreview = false
        w.isOpaque = false
        w.backgroundColor = Look.paper
        w.scrollView.backgroundColor = .clear
        w.scrollView.contentInsetAdjustmentBehavior = .never
#if DEBUG
        if #available(iOS 16.4, *) { w.isInspectable = true }
#endif
        return w
    }

    /// WebKit 이 만드는 앞부분(기기 · 엔진) 뒤에 붙일 글 → 사파리와 같은 꼴 + HisClass/1.0
    nonisolated static func agent(system: String, pad: Bool) -> String {
        let v = system.split(separator: ".").prefix(2).joined(separator: ".")
        return "Version/" + v + (pad ? " Safari/605.1.15" : " Mobile/15E148 Safari/604.1") + " HisClass/" + Config.version
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = Look.paper
        for v in [web, retryView, cover] as [UIView] {
            v.translatesAutoresizingMaskIntoConstraints = false
            view.addSubview(v)
            NSLayoutConstraint.activate([
                v.leadingAnchor.constraint(equalTo: view.leadingAnchor),
                v.trailingAnchor.constraint(equalTo: view.trailingAnchor),
                v.bottomAnchor.constraint(equalTo: view.bottomAnchor),
                v.topAnchor.constraint(equalTo: v === web ? view.safeAreaLayoutGuide.topAnchor : view.topAnchor)
            ])
        }
        retryView.isHidden = true
        retryView.retry = { [weak self] in self?.reopen() }
        themeWatch = web.observe(\.themeColor) { [weak self] _, _ in
            DispatchQueue.main.async { [weak self] in self?.paintBar() }
        }
        network.pathUpdateHandler = { [weak self] path in
            let ok = path.status == .satisfied
            DispatchQueue.main.async { [weak self] in self?.networkChanged(ok) }
        }
        network.start(queue: .main)
    }

    // MARK: 상태 줄

    /// 상태 줄 바탕 = 웹의 theme-color
    private func paintBar() {
        view.backgroundColor = web.themeColor ?? Look.paper
        setNeedsStatusBarAppearanceUpdate()
    }

    override var preferredStatusBarStyle: UIStatusBarStyle {
        let c = (cover.superview == nil && retryView.isHidden && !asking ? view.backgroundColor : nil) ?? Look.paper
        return WebScreen.isDark(c.resolvedColor(with: traitCollection)) ? .lightContent : .darkContent
    }

    nonisolated static func isDark(_ c: UIColor) -> Bool {
        var r: CGFloat = 0, g: CGFloat = 0, b: CGFloat = 0, a: CGFloat = 0
        guard c.getRed(&r, green: &g, blue: &b, alpha: &a) else { return false }
        return 0.299 * r + 0.587 * g + 0.114 * b < 0.5
    }

    // MARK: 열기

    func open(_ url: URL) {
        loadViewIfNeeded()
        endAsk()
        if !started {
            started = true
            cover.wait()
            putScript()
            watch()
        }
        clearFront()
        wanted = url
        Config.step("엶 " + url.lastPathComponent)
        load(url)
    }

    private func reopen() {
        guard let u = wanted else { return }
        if !failed { watch() }   // 뒤에서 꺼진 웹
        load(u)
    }

    /// 웹은 보던 쪽과 `#` 뒤만 다른 주소를 새로 읽지 않고 그 자리에서 옮김(didStart · didCommit 이 오지 않음).
    /// «다시 열기»가 떠 있을 때 그런 주소면: 다 온 쪽은 여기서 걷고, 오다 끊긴 쪽은 주소만 바꿔 통째로 다시 읽음(안 그러면 빈 화면에 갇힘)
    private func load(_ url: URL) {
        guard failed else { web.load(URLRequest(url: url)); return }
        let now = web.isLoading ? web.backForwardList.currentItem?.url : web.url   // 여는 중의 web.url 은 가려는 주소
        let same = inside != .none && (now.map { WebScreen.samePage($0, url) } ?? false)
        if same && inside == .whole {
            if web.isLoading { web.stopLoading() }   // 같은 쪽을 새로 읽던 것은 저절로 안 그쳐, 늦게 오면 강의를 덮음
            round += 1
            shown()
        } else {
            retryView.trying = true
            watch()
            if same {
                web.callAsyncJavaScript("history.replaceState(null, '', u); location.reload()", arguments: ["u": url.absoluteString], in: nil, in: .page)
                return
            }
        }
        web.load(URLRequest(url: url))
    }

    /// 웹이 새로 읽지 않는 주소: `#` 이 있고 그 앞이 보던 쪽과 같음(통째로 같으면 새로 읽음)
    nonisolated static func samePage(_ now: URL, _ to: URL) -> Bool {
        guard to.fragment != nil, now.absoluteString != to.absoluteString else { return false }
        return now.absoluteString.prefix { $0 != "#" } == to.absoluteString.prefix { $0 != "#" }
    }

    /// 쪽이 왔음 → «다시 열기»를 걷음(round 는 올리지 않음: 10초 뒤 덮개 확인이 남아 있어야 함)
    private func shown() {
        failed = false
        retryView.isHidden = true
        retryView.trying = false
        setNeedsStatusBarAppearanceUpdate()
    }

    /// 덮개에 갇히지 않음: 10초 안에 쪽이 안 오면 «다시 열기»(늦게라도 오면 그 쪽이 보임) · 왔는데 그려지지 않으면 20초 더 기다렸다가 걷음
    private func watch() {
        arrived = false
        round += 1
        let mine = round
        DispatchQueue.main.asyncAfter(deadline: .now() + 10) { [weak self] in
            guard let self = self, self.round == mine else { return }
            if self.arrived { self.lift(after: 20); return }
            // 뒤에 가 있던 동안은 세지 않음
            guard UIApplication.shared.applicationState == .active else { self.watch(); return }
            self.fail(RetryView.broken)
        }
    }

    /// 앞으로 옴: 뒤에서 꺼졌거나 못 열었으면 다시
    func cameBack() {
        guard started else { return }
        if reloadLater { reloadLater = false; reopen() } else if failed && !web.isLoading { reopen() }
    }

    private func networkChanged(_ ok: Bool) {
        let back = ok && !online
        online = ok
        if back && failed { reopen() }
    }

    /// 웹이 그렸다고 알리지 않을 때를 위한 것
    private func lift(after s: Double) {
        DispatchQueue.main.asyncAfter(deadline: .now() + s) { [weak self] in self?.lift() }
    }

    /// 시작 덮개를 걷음(한 번만)
    private func lift() {
        guard !lifted, started else { return }
        lifted = true
        Config.step("덮개 걷음")
        cover.isUserInteractionEnabled = false
        UIView.animate(withDuration: 0.2, animations: { self.cover.alpha = 0 }, completion: { _ in
            self.cover.removeFromSuperview()
            self.setNeedsStatusBarAppearanceUpdate()
        })
    }

    private func fail(_ text: String) {
        Config.step("못 엶 " + text)
        failed = true
        round += 1
        retryView.show(text)
        lift()
        setNeedsStatusBarAppearanceUpdate()
    }

    // MARK: 웹에 알리기

    private func putScript() {
        scripts.removeAllUserScripts()
        scripts.addUserScript(bridge.script())
#if DEBUG
        // 시험 서버가 앱이 보는 밝기와 웹이 보는 밝기를 함께 적음
        let styles = [view.traitCollection, web.traitCollection].map { $0.userInterfaceStyle == .dark ? "dark" : "light" }.joined(separator: " ")
        scripts.addUserScript(WKUserScript(source: "window.__hcStyle = '" + styles + "';", injectionTime: .atDocumentStart, forMainFrameOnly: true, in: .page))
#endif
    }

    /// 허락 상태를 다시 알림 · again = 토큰이 바뀜(웹이 다시 저장)
    func refresh(again: Bool) {
        guard started else { return }
        putScript()
        web.evaluateJavaScript("window.__hcPerm && window.__hcPerm('" + Push.shared.permission + "', " + (again ? "true" : "false") + "); null", completionHandler: nil)
    }

    /// 앱이 켜져 있을 때 알림을 누름: 웹이 받으면 그대로 · 못 받으면 주소로 엶
    func notice(_ ids: [String]) {
        endAsk()
        clearFront()
        let url = route.notice(ids)
        guard !failed, !reloadLater, let now = web.url, route.isOurs(now) else { open(url); return }
        let list = ids.map { "'" + $0 + "'" }.joined(separator: ",")   // Route.ids 를 지난 값(0-9 a-f -)뿐
        web.evaluateJavaScript("window.__hcOpen ? window.__hcOpen([" + list + "]) === true : false") { [weak self] value, _ in
            if value as? Bool != true { self?.open(url) }
        }
    }

    // MARK: 붙여넣기 화면

    @available(iOS 16.0, *)
    func ask(ours: Bool, pasted: @escaping (String?) -> Void, skipped: @escaping () -> Void) {
        loadViewIfNeeded()
        if let v = askView as? AskView { v.ours = ours; return }
        clearFront()
        view.endEditing(true)
        let v = AskView(ours: ours, signedIn: bridge.signedIn)
        v.pasted = pasted
        v.skipped = skipped
        v.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(v)
        NSLayoutConstraint.activate([
            v.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            v.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            v.topAnchor.constraint(equalTo: view.topAnchor),
            v.bottomAnchor.constraint(equalTo: view.bottomAnchor)
        ])
        askView = v
        setNeedsStatusBarAppearanceUpdate()
        v.tell()
    }

    func endAsk() {
        guard let v = askView else { return }
        askView = nil
        v.removeFromSuperview()
        setNeedsStatusBarAppearanceUpdate()
        UIAccessibility.post(notification: .screenChanged, argument: nil)
    }

    // MARK: 웹 위에 뜨는 것

    private func clearFront() {
        closePanel?()
        if presentedViewController != nil { dismiss(animated: false) }
    }

    private func go(_ url: URL, _ place: Route.Place) {
        switch place {
        case .safari:
            let s = SFSafariViewController(url: url)
            s.dismissButtonStyle = .close
            s.preferredControlTintColor = Look.green
            if presentedViewController == nil { present(s, animated: true) }
        case .system:
            UIApplication.shared.open(url)
        case .web, .none:
            break
        }
    }

    /// 웹의 alert · confirm · prompt. `cancel` = 띄울 수 없거나 밖에서 닫을 때의 답.
    private func panel(_ text: String, input: String? = nil, asks: Bool, cancel: @escaping () -> Void, ok: @escaping (String?) -> Void) {
        guard closePanel == nil, presentedViewController == nil, view.window != nil else { cancel(); return }
        let a = UIAlertController(title: nil, message: text, preferredStyle: .alert)
        if let t = input { a.addTextField { $0.text = t } }
        closePanel = { [weak self] in
            self?.closePanel = nil
            cancel()
        }
        if asks {
            a.addAction(UIAlertAction(title: "취소", style: .cancel) { [weak self] _ in self?.closePanel?() })
        }
        a.addAction(UIAlertAction(title: "확인", style: .default) { [weak self, weak a] _ in
            guard let self = self, self.closePanel != nil else { return }
            self.closePanel = nil
            ok(a?.textFields?.first?.text)
        })
        present(a, animated: true)
    }
}

// MARK: - 이동

extension WebScreen: WKNavigationDelegate {
    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                 decisionHandler: @escaping @MainActor @Sendable (WKNavigationActionPolicy) -> Void) {
        guard let url = navigationAction.request.url else { decisionHandler(.cancel); return }
        // 새 창(target=_blank · window.open)은 아래 createWebViewWith 가 맡음
        guard let frame = navigationAction.targetFrame else { decisionHandler(.allow); return }
        let place = route.place(for: url, mainFrame: frame.isMainFrame)
        if place == .web {
            if frame.isMainFrame && route.isOurs(url) { wanted = url }
            decisionHandler(.allow)
        } else {
            decisionHandler(.cancel)
            go(url, place)
        }
    }

    /// 서버가 고장 쪽(400 이상)을 주면 그 쪽을 보이지 않고 «다시 열기»
    func webView(_ webView: WKWebView, decidePolicyFor navigationResponse: WKNavigationResponse,
                 decisionHandler: @escaping @MainActor @Sendable (WKNavigationResponsePolicy) -> Void) {
        let status = (navigationResponse.response as? HTTPURLResponse)?.statusCode
        if WebScreen.isBroken(status: status, mainFrame: navigationResponse.isForMainFrame) {
            decisionHandler(.cancel)
            fail(RetryView.broken)
            return
        }
        decisionHandler(navigationResponse.canShowMIMEType ? .allow : .cancel)
    }

    nonisolated static func isBroken(status: Int?, mainFrame: Bool) -> Bool {
        mainFrame && (status ?? 200) >= 400
    }

    func webView(_ webView: WKWebView, didStartProvisionalNavigation navigation: WKNavigation!) {
        going = navigation
        watch()
    }

    func webView(_ webView: WKWebView, didCommit navigation: WKNavigation!) {
        going = nil
        arrived = true
        inside = .part
        shown()
        UIApplication.shared.isIdleTimerDisabled = false
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        inside = .whole
        lift(after: 4)
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: any Error) {
        if WebScreen.isRealFailure(error) { fail(RetryView.offline); return }
        // 그만둔 이동: 보던 쪽은 그대로 있으니 10초 뒤의 «다시 열기»를 막음
        if navigation === going && lifted && !failed { going = nil; round += 1 }
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: any Error) {
        if WebScreen.isRealFailure(error) { fail(RetryView.offline) }
    }

    /// 다른 쪽을 열어 그만둔 것(-999)과 우리가 막은 것(WebKit 102 · 204)은 실패가 아님
    nonisolated static func isRealFailure(_ error: any Error) -> Bool {
        let e = error as NSError
        if e.domain == NSURLErrorDomain && e.code == NSURLErrorCancelled { return false }
        return !(e.domain == "WebKitErrorDomain" && (e.code == 102 || e.code == 204))
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        inside = .none
        if closePanel != nil { clearFront() }
        UIApplication.shared.isIdleTimerDisabled = false
        if let now = webView.url, route.isOurs(now) { wanted = now }   // 보던 자리로
        guard UIApplication.shared.applicationState != .background else { reloadLater = true; return }
        let at = Date()
        crashes = crashes.filter { at.timeIntervalSince($0) < 60 } + [at]
        if crashes.count > 3 { fail(RetryView.broken) } else { reopen() }
    }
}

// MARK: - 새 창 · 상자 · 마이크

extension WebScreen: WKUIDelegate {
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for navigationAction: WKNavigationAction,
                 windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = navigationAction.request.url {
            let place = route.place(for: url, mainFrame: true)
            go(url, place == .web && url.scheme != "about" ? .safari : place)
        }
        return nil
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo,
                 completionHandler: @escaping @MainActor @Sendable () -> Void) {
        panel(message, asks: false, cancel: { completionHandler() }, ok: { _ in completionHandler() })
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo,
                 completionHandler: @escaping @MainActor @Sendable (Bool) -> Void) {
        panel(message, asks: true, cancel: { completionHandler(false) }, ok: { _ in completionHandler(true) })
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?, initiatedByFrame frame: WKFrameInfo,
                 completionHandler: @escaping @MainActor @Sendable (String?) -> Void) {
        panel(prompt, input: defaultText ?? "", asks: true, cancel: { completionHandler(nil) }, ok: { completionHandler($0 ?? "") })
    }

    /// 우리 쪽의 마이크만 허락(아이폰의 마이크 허락 창은 따로 한 번 뜸)
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin, initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType,
                 decisionHandler: @escaping @MainActor @Sendable (WKPermissionDecision) -> Void) {
        let ours = route.mayTalk(mainFrame: frame.isMainFrame, scheme: origin.protocol, host: origin.host, port: origin.port, page: webView.url)
        decisionHandler(ours && type == .microphone ? .grant : .deny)
    }
}
