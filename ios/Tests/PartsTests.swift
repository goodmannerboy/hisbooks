import Network
import UserNotifications
import WebKit
import XCTest
@testable import HisClass

@MainActor
final class PartsTests: XCTestCase {
    // MARK: 지킴이

    func testKeeper() throws {
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent("keeper-" + UUID().uuidString, isDirectory: true)
        defer { try? FileManager.default.removeItem(at: folder) }
        let k = Keeper(folder: folder)
        XCTAssertEqual(k.read(), [:])
        XCTAssertTrue(k.write(["lec-key": "\"abc\"", "lec-kids": "[]", "lec-inv-x": NSNull(), "other": "x"]))
        XCTAssertEqual(k.read(), ["lec-key": "\"abc\"", "lec-kids": "[]"])
        let file = folder.appendingPathComponent("keep.json")
        XCTAssertEqual(try file.resourceValues(forKeys: [.isExcludedFromBackupKey]).isExcludedFromBackup, true)
        XCTAssertEqual(try folder.resourceValues(forKeys: [.isExcludedFromBackupKey]).isExcludedFromBackup, true)
        // 나가기 = 파일째 없음
        XCTAssertFalse(k.write(["lec-key": NSNull(), "lec-kids": "[]"]))
        XCTAssertFalse(FileManager.default.fileExists(atPath: file.path))
        XCTAssertEqual(k.read(), [:])
        // 빈 열쇠 · 깨진 글은 로그인이 아님
        XCTAssertFalse(Keeper.hasLogin(["lec-key": "\"\""]))
        XCTAssertFalse(Keeper.hasLogin(["lec-key": "null"]))
        XCTAssertFalse(Keeper.hasLogin(["lec-key": "abc"]))
    }

    // MARK: 클립보드

    func testClipLooksOnlyWhenWorth() {
        XCTAssertFalse(Clip.worthLooking(hasText: false, types: [], everIn: false))
        XCTAssertTrue(Clip.worthLooking(hasText: true, types: ["public.utf8-plain-text"], everIn: false))
        XCTAssertFalse(Clip.worthLooking(hasText: true, types: ["public.utf8-plain-text"], everIn: true))
        XCTAssertFalse(Clip.worthLooking(hasText: true, types: ["public.utf8-plain-text", Clip.webMark], everIn: true))
        XCTAssertTrue(Clip.worthLooking(hasText: true, types: ["public.utf8-plain-text", "public.url", Clip.webMark], everIn: true))
        XCTAssertFalse(Clip.fromOurs(["public.utf8-plain-text", "public.url", "public.html", Clip.webMark]))
        XCTAssertFalse(Clip.fromOurs(["public.utf8-plain-text", "public.url", "com.apple.webarchive", Clip.webMark]))
        XCTAssertFalse(Clip.fromOurs(["public.utf8-plain-text", "public.url"]))
    }

    /// 진짜 웹 화면에서: 우리 웹이 복사한 것과 사람이 글을 골라 복사한 것이 갈래만으로 갈리는지
    func testClipTellsOursFromSelection() async throws {
        let (web, _) = try await page(Config.base.absoluteString + "class-app.html")
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first)
        let w = UIWindow(windowScene: scene)
        w.addSubview(web)
        w.isHidden = false
        defer { w.isHidden = true; UIPasteboard.general.items = [] }
        let ours = """
            const x = document.createElement('textarea');
            function on(e) { for (const k of ['text/plain', 'text/x-hisclass', 'text/uri-list']) e.clipboardData.setData(k, t); e.preventDefault(); }
            x.value = t; document.body.appendChild(x);
            document.addEventListener('copy', on, true);
            x.select(); x.setSelectionRange(0, t.length);
            const ok = document.execCommand('copy');
            document.removeEventListener('copy', on, true); x.remove();
            return ok;
            """
        let picked = """
            const p = document.querySelector('p'), r = document.createRange(), s = getSelection();
            p.textContent = t; r.selectNodeContents(p); s.removeAllRanges(); s.addRange(r);
            return document.execCommand('copy');
            """
        for (name, js, want) in [("웹", ours, true), ("골라서", picked, false)] {
            UIPasteboard.general.items = []
            let ok = try await web.callAsyncJavaScript(js, arguments: ["t": link], in: nil, contentWorld: .page) as? Bool
            let types = UIPasteboard.general.types
            Config.step("복사 \(name) \(String(describing: ok)) \(types)")
            guard ok == true, !types.isEmpty else { throw XCTSkip("이 기계에서는 복사가 안 됨: " + name) }
            XCTAssertEqual(Clip.fromOurs(types), want, name + " " + types.joined(separator: " "))
            XCTAssertTrue(UIPasteboard.general.hasStrings, name)
        }
    }

    /// 앱 주소로 열리면 우리 웹이 복사한 설치 링크만 비움
    func testClipLeavesOthersAlone() async {
        let rows: [(String, Bool, Bool)] = [(link, true, true), (link, false, false), ("장보기 목록", true, false)]
        for (text, marked, cleared) in rows {
            let board = UIPasteboard.withUniqueName()
            let clip = Clip(route: Route(base: Config.base), store: spare(), board: { board })
            var item: [String: Any] = ["public.utf8-plain-text": text]
            if marked { item[Clip.webMark] = Data("x".utf8) }
            if text == link { item["public.url"] = URL(string: link)! }
            board.items = [item]
            let done = XCTestExpectation(description: text)
            var gone = false
            clip.leave { gone = $0; done.fulfill() }
            await fulfillment(of: [done], timeout: 5)
            XCTAssertEqual(gone, cleared, text)
            XCTAssertEqual(board.hasStrings, !cleared, text)
            UIPasteboard.remove(withName: board.name)
        }
    }

    private var link: String { Config.home.absoluteString + "class-app.html?c=0123456789abcdef0123456789abcdef&w=s" }

    /// 비어 있는 저장 칸(앱의 것을 건드리지 않게)
    private func spare() -> UserDefaults {
        UserDefaults(suiteName: "test-" + UUID().uuidString) ?? .standard
    }

    /// 느린 기계에서는 첫 꼴 찾기가 늦어 «이번에는 모름»이 올 수 있음 → 앱이 다음에 앞으로 올 때처럼 다시 봄
    private func look(_ clip: Clip, everIn: Bool = false) async -> Clip.Found? {
        var got: Clip.Found?
        for _ in 1...5 {
            let done = XCTestExpectation(description: "look")
            clip.look(everIn: everIn) { got = $0; done.fulfill() }
            await fulfillment(of: [done], timeout: 5)
            if got != .unsure { break }
        }
        return got
    }

    /// 주소가 있으면 읽지 않고 «붙여넣기» 화면을 보이게 함 · 답하기 전에는 다시 켜도 또 보임
    func testClipAsksWithoutReading() async {
        let board = UIPasteboard.withUniqueName()
        defer { UIPasteboard.remove(withName: board.name) }
        let clip = Clip(route: Route(base: Config.home), store: spare(), asks: true, board: { board })
        board.string = "장보기 목록"
        let words = await look(clip)
        XCTAssertEqual(words, .nothing, "주소가 아님")
        board.string = link
        let known = await look(clip, everIn: true)
        XCTAssertEqual(known, .nothing, "로그인한 적이 있으면 우리 웹이 복사한 것에만")
        board.string = link
        let one = await look(clip)
        XCTAssertEqual(one, .ask(ours: false))
        let two = await look(clip)
        XCTAssertEqual(two, .ask(ours: false), "답하기 전")
        XCTAssertTrue(board.hasStrings, "비우지 않음")
        clip.skip()
        let three = await look(clip)
        XCTAssertEqual(three, .nothing, "그냥 들어간 뒤")
        board.items = [["public.utf8-plain-text": link, "public.url": URL(string: link)!, Clip.webMark: Data("x".utf8)]]
        for ever in [true, false] {
            var now: Clip.Found?
            clip.look(everIn: ever) { now = $0 }
            XCTAssertEqual(now, .ask(ours: true), "우리 웹이 복사한 것 = 기다리지 않고 바로")
            XCTAssertFalse(clip.busy)
        }
    }

    /// 붙여넣기 단추가 없는 iOS 15 의 길
    func testClipReadsOnOldSystem() async {
        let board = UIPasteboard.withUniqueName()
        defer { UIPasteboard.remove(withName: board.name) }
        let clip = Clip(route: Route(base: Config.home), store: spare(), asks: false, board: { board })
        board.string = link
        let one = await look(clip)
        XCTAssertEqual(one, .invite(Invite(code: "0123456789abcdef0123456789abcdef", who: "s")))
        XCTAssertFalse(board.hasStrings, "우리 링크는 비움")
        XCTAssertFalse(clip.busy)
        board.items = [["public.utf8-plain-text": link, "public.url": URL(string: link)!, Clip.webMark: Data("x".utf8)]]
        let two = await look(clip)
        XCTAssertEqual(two, .invite(Invite(code: "0123456789abcdef0123456789abcdef", who: "s")), "우리 웹이 복사한 것")
        XCTAssertFalse(clip.busy)
    }

    /// 붙여넣기 단추로 받은 글
    func testClipTakesPastedText() {
        let board = UIPasteboard.withUniqueName()
        defer { UIPasteboard.remove(withName: board.name) }
        let clip = Clip(route: Route(base: Config.home), store: spare(), asks: true, board: { board })
        board.string = "https://example.com/a?c=0123456789abcdef0123456789abcdef"
        XCTAssertNil(clip.took(board.string))
        XCTAssertTrue(board.hasStrings, "다른 글은 그대로")
        XCTAssertNil(clip.took(nil))
        board.string = link
        XCTAssertEqual(clip.took(board.string), Invite(code: "0123456789abcdef0123456789abcdef", who: "s"))
        XCTAssertFalse(board.hasStrings, "우리 링크는 비움")
    }

    /// 붙여넣기 단추가 글을 못 가져옴: 한 번은 다시 물음 · 같은 클립보드에서 두 번이면 그만
    func testClipStopsAfterTwoMisses() async {
        let board = UIPasteboard.withUniqueName()
        defer { UIPasteboard.remove(withName: board.name) }
        let clip = Clip(route: Route(base: Config.home), store: spare(), asks: true, board: { board })
        board.string = link
        XCTAssertNil(clip.took(nil))
        let one = await look(clip)
        XCTAssertEqual(one, .ask(ours: false), "한 번")
        XCTAssertNil(clip.took(nil))
        let two = await look(clip)
        XCTAssertEqual(two, .nothing, "두 번")
        board.string = link + "&x=1"
        let three = await look(clip)
        XCTAssertEqual(three, .ask(ours: false), "새로 복사하면 다시 물음")
    }

    func testAskView() async throws {
        guard #available(iOS 16.0, *) else { throw XCTSkip("iOS 16 부터") }
        XCTAssertEqual(AskView.other(signedIn: false), "이름과 번호로 들어가기")
        XCTAssertEqual(AskView.other(signedIn: true), "그대로 열기")
        let v = AskView(ours: true, signedIn: false)
        v.frame = CGRect(x: 0, y: 0, width: 320, height: 568)
        v.layoutIfNeeded()
        let button = try XCTUnwrap(pasteControl(in: v))
        XCTAssertTrue(button.target === v)
        XCTAssertGreaterThanOrEqual(button.bounds.height, 52)
        XCTAssertGreaterThanOrEqual(button.bounds.width, 200)
        let done = XCTestExpectation(description: "pasted")
        var got: String?
        v.pasted = { got = $0; done.fulfill() }
        v.paste(itemProviders: [NSItemProvider(object: link as NSString)])
        await fulfillment(of: [done], timeout: 5)
        XCTAssertEqual(got, link)
    }

    /// 글씨를 가장 크게 쓰는 작은 폰에서도 글과 단추가 옆으로 넘치지 않음
    func testAskViewWithBigText() throws {
        guard #available(iOS 17.0, *) else { throw XCTSkip("iOS 17 부터") }
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first)
        for width in [320, 375, 402] as [CGFloat] {
            let w = UIWindow(windowScene: scene)
            w.frame = CGRect(x: 0, y: 0, width: width, height: 568)
            let v = AskView(ours: false, signedIn: false)
            v.traitOverrides.preferredContentSizeCategory = .accessibilityExtraExtraExtraLarge
            v.frame = w.bounds
            w.addSubview(v)
            w.isHidden = false
            v.updateTraitsIfNeeded()
            w.layoutIfNeeded()
            let all = shown(in: v)
            XCTAssertEqual(all.count, 4, "글 둘 · 단추 둘")
            XCTAssertGreaterThan(all.map(\.bounds.height).max() ?? 0, 120, "글씨가 커졌음")
            for s in all {
                let r = s.convert(s.bounds, to: v)
                XCTAssertGreaterThanOrEqual(r.minX, 23, "\(width) \(type(of: s))")
                XCTAssertLessThanOrEqual(r.maxX, width - 23, "\(width) \(type(of: s))")
            }
            w.isHidden = true
        }
    }

    /// 화면에 보이는 글과 단추
    @available(iOS 16.0, *)
    private func shown(in v: UIView) -> [UIView] {
        v.subviews.flatMap { s -> [UIView] in
            s is UILabel || s is UIButton || s is UIPasteControl ? [s] : shown(in: s)
        }
    }

    @available(iOS 16.0, *)
    private func pasteControl(in v: UIView) -> UIPasteControl? {
        for s in v.subviews {
            if let p = s as? UIPasteControl { return p }
            if let p = pasteControl(in: s) { return p }
        }
        return nil
    }

    // MARK: 알림

    func testPushWords() {
        XCTAssertEqual(Push.word(.notDetermined), "default")
        XCTAssertEqual(Push.word(.denied), "denied")
        XCTAssertEqual(Push.word(.authorized), "granted")
        XCTAssertTrue(Push.isDevelopment(profile: "<key>aps-environment</key>\n\t\t<string>development</string>"))
        XCTAssertFalse(Push.isDevelopment(profile: "<key>aps-environment</key>\n\t\t<string>production</string>"))
        XCTAssertFalse(Push.isDevelopment(profile: ""))
    }

    // MARK: 화면

    func testAgentLooksLikeSafari() {
        XCTAssertEqual(WebScreen.agent(system: "26.5.1", pad: false), "Version/26.5 Mobile/15E148 Safari/604.1 HisClass/1.0")
        XCTAssertEqual(WebScreen.agent(system: "15.8", pad: true), "Version/15.8 Safari/605.1.15 HisClass/1.0")
    }

    /// `#` 뒤만 다르면 웹이 새로 읽지 않음
    func testSamePage() {
        func same(_ a: String, _ b: String) -> Bool {
            WebScreen.samePage(URL(string: Config.home.absoluteString + a)!, URL(string: Config.home.absoluteString + b)!)
        }
        XCTAssertTrue(same("class.html", "class.html#v=1"))
        XCTAssertTrue(same("class.html?n=1#v=1", "class.html?n=1#v=2"))
        XCTAssertFalse(same("class.html#v=1", "class.html"), "가려는 주소에 # 이 없으면 새로 읽음")
        XCTAssertFalse(same("class.html#v=1", "class.html#v=1"), "똑같은 주소도 새로 읽음")
        XCTAssertFalse(same("class.html", "class.html"))
        XCTAssertFalse(same("class.html", "class.html?n=1#v=1"))
        XCTAssertFalse(same("class-app.html#x", "class.html#x"))
    }

    /// 진짜 웹 화면으로: «다시 열기»가 떠 있을 때 `#` 뒤만 다른 링크를 열어도 빈 화면이나 «다시 열기»에 갇히지 않음
    func testLinkWhileRetryIsUp() async throws {
        let pages = try Pages()
        defer { pages.stop() }
        let route = Route(base: try await pages.start())
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent("screen-" + UUID().uuidString, isDirectory: true)
        let screen = WebScreen(route: route, keeper: Keeper(folder: folder))
        let w = UIWindow(windowScene: try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first))
        w.rootViewController = screen
        w.isHidden = false
        defer { w.isHidden = true }
        let web = try XCTUnwrap(find(WKWebView.self, in: screen.view)), again = try XCTUnwrap(find(RetryView.self, in: screen.view))
        let button = try XCTUnwrap(find(UIButton.self, in: again)), words = try XCTUnwrap(find(UILabel.self, in: again))
        func at(_ u: URL) -> Bool { !web.isLoading && web.url?.absoluteString == u.absoluteString }
        // 끝까지 온 쪽인지(맨 끝의 스크립트가 돌았는지)와 지금 자리
        func seen() async throws -> [String]? {
            try await web.callAsyncJavaScript("return [document.body.id, location.hash]", arguments: [:], in: nil, contentWorld: .page) as? [String]
        }

        // 1 오다 끊긴 쪽: 통째로 다시 읽음
        pages.how = { _ in .cut }
        screen.open(route.start)
        await until("오다 끊김") { !again.isHidden && words.text == RetryView.offline }
        XCTAssertEqual(web.url?.absoluteString, route.start.absoluteString, "쪽이 오기 시작한 뒤에 끊김")
        pages.how = { _ in .whole }
        screen.open(route.lecture("1"))
        XCTAssertFalse(again.isHidden || button.isEnabled, "여는 중임이 보임")
        await until("끊긴 뒤에 연 링크") { again.isHidden && at(route.lecture("1")) }
        let one = try await seen()
        XCTAssertEqual(one, ["end", "#v=1"])

        // 2 멀쩡한 쪽에서 새로 읽기가 고장(똑같은 주소 = 새로 읽음) → 다른 링크는 바로, 새로 읽지 않고
        pages.how = { _ in .broken }
        screen.open(route.lecture("1"))
        await until("고장 쪽") { !again.isHidden }
        XCTAssertEqual(words.text, RetryView.broken)
        pages.how = { _ in .whole }
        let asked = pages.asked.count
        screen.open(route.lecture("2"))
        XCTAssertTrue(again.isHidden, "멀쩡한 쪽이면 바로 걷음")
        await until("그 자리에서 옮김") { at(route.lecture("2")) }
        XCTAssertEqual(pages.asked.count, asked, "새로 읽지 않음")

        // 3 답이 없는 이동이 매달려 있을 때
        pages.how = { $0.contains("class-app") ? .silent : .whole }
        screen.open(route.invite(Invite(code: "0123456789abcdef0123456789abcdef", who: "s")))
        await until("답이 없음") { !again.isHidden }
        screen.open(route.lecture("3"))
        XCTAssertTrue(again.isHidden, "매달린 이동은 그만둠")
        await until("그만두고 옮김") { at(route.lecture("3")) }
        try await Task.sleep(nanoseconds: 11_000_000_000)
        XCTAssertTrue(again.isHidden, "10초 뒤에 다시 뜨지 않음")
        let three = try await seen()
        XCTAssertEqual(three, ["end", "#v=3"])

        // 4 같은 쪽을 새로 읽던 것이 매달렸다가 늦게 와도 강의를 덮지 않음
        _ = try await web.callAsyncJavaScript("document.body.id = 'mine'; return 1", arguments: [:], in: nil, contentWorld: .page)
        pages.how = { _ in .late }
        screen.open(route.lecture("3"))
        await until("새로 읽기가 매달림") { !again.isHidden }
        screen.open(route.lecture("4"))
        XCTAssertTrue(again.isHidden, "새로 읽던 것은 그만둠")
        await until("그만두고 그 자리에서 옮김") { at(route.lecture("4")) }
        try await Task.sleep(nanoseconds: 6_000_000_000)
        XCTAssertTrue(again.isHidden)
        let four = try await seen()
        XCTAssertEqual(four, ["mine", "#v=4"])
    }

    private func until(_ what: String, line: UInt = #line, _ done: () -> Bool) async {
        let end = Date().addingTimeInterval(40)
        while !done() {
            if Date() > end { XCTFail(what, line: line); return }
            try? await Task.sleep(nanoseconds: 100_000_000)
        }
    }

    /// «다시 열기»를 누르면 여는 중임이 보이고, 못 열면 다시 누를 수 있음
    func testRetryShowsItIsTrying() throws {
        let v = RetryView()
        v.frame = CGRect(x: 0, y: 0, width: 320, height: 568)
        v.layoutIfNeeded()
        let b = try XCTUnwrap(find(UIButton.self, in: v)), wheel = try XCTUnwrap(find(UIActivityIndicatorView.self, in: v))
        v.show(RetryView.offline)
        XCTAssertTrue(b.isEnabled)
        XCTAssertFalse(wheel.isAnimating)
        v.trying = true
        XCTAssertFalse(b.isEnabled)
        XCTAssertTrue(wheel.isAnimating)
        XCTAssertEqual(wheel.center.x, b.bounds.midX, accuracy: 1)
        XCTAssertEqual(wheel.center.y, b.bounds.midY, accuracy: 1)
        v.show(RetryView.broken)
        XCTAssertTrue(b.isEnabled)
        XCTAssertFalse(wheel.isAnimating)
    }

    private func find<T: UIView>(_ kind: T.Type, in v: UIView) -> T? {
        for s in v.subviews {
            if let t = s as? T { return t }
            if let t = find(kind, in: s) { return t }
        }
        return nil
    }

    func testFailures() {
        XCTAssertFalse(WebScreen.isRealFailure(NSError(domain: NSURLErrorDomain, code: NSURLErrorCancelled)))
        XCTAssertFalse(WebScreen.isRealFailure(NSError(domain: "WebKitErrorDomain", code: 102)))
        XCTAssertTrue(WebScreen.isRealFailure(NSError(domain: NSURLErrorDomain, code: NSURLErrorNotConnectedToInternet)))
        XCTAssertTrue(WebScreen.isBroken(status: 503, mainFrame: true))
        XCTAssertTrue(WebScreen.isBroken(status: 404, mainFrame: true))
        XCTAssertFalse(WebScreen.isBroken(status: 503, mainFrame: false))
        XCTAssertFalse(WebScreen.isBroken(status: 200, mainFrame: true))
        XCTAssertFalse(WebScreen.isBroken(status: nil, mainFrame: true))
        XCTAssertTrue(WebScreen.isDark(UIColor(red: 14 / 255, green: 19 / 255, blue: 17 / 255, alpha: 1)))
        XCTAssertFalse(WebScreen.isDark(UIColor(red: 248 / 255, green: 244 / 255, blue: 229 / 255, alpha: 1)))
    }

    /// 골라 쓰는 대리자 메서드는 서명이 조금만 어긋나도 조용히 안 불림 → 애플이 부르는 이름으로 실제로 있는지 봄
    func testDelegatesAreWired() {
        for s in ["webView:decidePolicyForNavigationAction:decisionHandler:", "webView:decidePolicyForNavigationResponse:decisionHandler:",
                  "webView:didStartProvisionalNavigation:", "webView:didCommitNavigation:", "webView:didFinishNavigation:",
                  "webView:didFailProvisionalNavigation:withError:", "webView:didFailNavigation:withError:", "webViewWebContentProcessDidTerminate:",
                  "webView:createWebViewWithConfiguration:forNavigationAction:windowFeatures:",
                  "webView:runJavaScriptAlertPanelWithMessage:initiatedByFrame:completionHandler:",
                  "webView:runJavaScriptConfirmPanelWithMessage:initiatedByFrame:completionHandler:",
                  "webView:runJavaScriptTextInputPanelWithPrompt:defaultText:initiatedByFrame:completionHandler:",
                  "webView:requestMediaCapturePermissionForOrigin:initiatedByFrame:type:decisionHandler:"] {
            XCTAssertTrue(WebScreen.instancesRespond(to: NSSelectorFromString(s)), s)
        }
        XCTAssertTrue(Bridge.instancesRespond(to: NSSelectorFromString("userContentController:didReceiveScriptMessage:replyHandler:")))
        for s in ["userNotificationCenter:willPresentNotification:withCompletionHandler:",
                  "userNotificationCenter:didReceiveNotificationResponse:withCompletionHandler:",
                  "application:didRegisterForRemoteNotificationsWithDeviceToken:", "application:didFailToRegisterForRemoteNotificationsWithError:"] {
            XCTAssertTrue(AppDelegate.instancesRespond(to: NSSelectorFromString(s)), s)
        }
        for s in ["scene:willConnectToSession:options:", "scene:openURLContexts:", "scene:continueUserActivity:", "sceneDidBecomeActive:"] {
            XCTAssertTrue(SceneDelegate.instancesRespond(to: NSSelectorFromString(s)), s)
        }
    }

    // MARK: 묶음에 든 것

    func testBundle() throws {
        let b = Bundle.main
        XCTAssertEqual(b.bundleIdentifier, "io.github.goodmannerboy.hisclass")
        XCTAssertEqual(b.developmentLocalization, "ko")
        XCTAssertEqual(b.object(forInfoDictionaryKey: "CFBundleDisplayName") as? String, "히즈클래스")
        for k in ["NSMicrophoneUsageDescription", "NSSpeechRecognitionUsageDescription", "NSPhotoLibraryAddUsageDescription"] {
            XCTAssertNotNil(b.object(forInfoDictionaryKey: k), k)
        }
        XCTAssertNotNil(b.url(forResource: "shim", withExtension: "js"))
        XCTAssertNotNil(b.url(forResource: "PrivacyInfo", withExtension: "xcprivacy"))
        XCTAssertEqual(UIImage(named: "LaunchLogo")?.size, CGSize(width: 160, height: 80))
        for c in ["Paper", "Ink", "Green"] { XCTAssertNotNil(UIColor(named: c), c) }
    }

    /// 콘솔에 적을 App Privacy 답과 같은 아홉 갈래(모두 연결됨 · 추적 아님)
    func testPrivacyManifest() throws {
        let url = try XCTUnwrap(Bundle.main.url(forResource: "PrivacyInfo", withExtension: "xcprivacy"))
        let root = try XCTUnwrap(try PropertyListSerialization.propertyList(from: Data(contentsOf: url), format: nil) as? [String: Any])
        let rows = try XCTUnwrap(root["NSPrivacyCollectedDataTypes"] as? [[String: Any]])
        let head = "NSPrivacyCollectedDataType"
        XCTAssertEqual(rows.compactMap { $0[head] as? String }.sorted(),
                       ["AdvertisingData", "AudioData", "DeviceID", "EmailsOrTextMessages", "Name", "OtherDataTypes", "OtherUserContent", "ProductInteraction", "UserID"].map { head + $0 })
        for r in rows {
            XCTAssertEqual(r[head + "Linked"] as? Bool, true)
            XCTAssertEqual(r[head + "Tracking"] as? Bool, false)
            let kind = (r[head] as? String ?? "").replacingOccurrences(of: head, with: "")
            let app = head + "PurposeAppFunctionality", ads = head + "PurposeThirdPartyAdvertising"
            let want = kind == "AdvertisingData" ? [ads] : ["DeviceID", "ProductInteraction"].contains(kind) ? [app, ads] : [app]
            XCTAssertEqual(r[head + "Purposes"] as? [String], want, kind)
        }
        XCTAssertEqual(root["NSPrivacyTracking"] as? Bool, false)
    }

    // MARK: 다리(진짜 웹 화면 + shim.js · 인터넷 없이)

    private func page(_ address: String) async throws -> (WKWebView, Bridge) {
        let route = Route(base: Config.base)
        XCTAssertEqual(route.base.host, "localhost", "단위 시험은 바깥 주소를 쓰지 않음")
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent("bridge-" + UUID().uuidString, isDirectory: true)
        let bridge = Bridge(route: route, keeper: Keeper(folder: folder))
        let c = WKWebViewConfiguration()
        c.websiteDataStore = .nonPersistent()
        c.userContentController.addScriptMessageHandler(bridge, contentWorld: .page, name: Bridge.name)
        c.userContentController.addUserScript(bridge.script())
        let web = WKWebView(frame: CGRect(x: 0, y: 0, width: 390, height: 700), configuration: c)
        web.loadHTMLString("<!doctype html><title>x</title><div id=app><p>x</p></div>", baseURL: URL(string: address))
        for _ in 0..<100 {
            try await Task.sleep(nanoseconds: 100_000_000)
            if !web.isLoading, (try? await web.evaluateJavaScript("document.readyState")) as? String == "complete" { break }
        }
        return (web, bridge)
    }

    func testBridgeAnswersOurPage() async throws {
        let (web, bridge) = try await page(Config.base.absoluteString + "class.html")
        let r = try await web.callAsyncJavaScript("""
            const reg = await navigator.serviceWorker.getRegistration('./class.html');
            const sub = await reg.pushManager.getSubscription();
            localStorage.setItem('lec-key', JSON.stringify('k1'));
            await new Promise(r => setTimeout(r, 300));
            return [navigator.standalone, Notification.permission, sub === null, typeof PushManager, 'keep' in window.__hcInit];
            """, arguments: [:], in: nil, contentWorld: .page)
        let a = try XCTUnwrap(r as? [Any])
        XCTAssertEqual(a[0] as? Bool, true)
        XCTAssertEqual(a[1] as? String, Push.shared.permission)
        XCTAssertEqual(a[2] as? Bool, true)
        XCTAssertEqual(a[3] as? String, "function")
        XCTAssertEqual(a[4] as? Bool, false)
        XCTAssertTrue(bridge.everIn, "로그인 열쇠가 앱에 닿음")
    }

    func testBridgeRefusesOthers() async throws {
        let (web, _) = try await page("https://example.com/hisbooks/class.html")
        let r = try await web.callAsyncJavaScript("""
            try { await webkit.messageHandlers.hc.postMessage({f: 'perm'}); return 'answered'; } catch (e) { return typeof window.__hcOpen; }
            """, arguments: [:], in: nil, contentWorld: .page)
        XCTAssertEqual(r as? String, "undefined")
    }

    func testScriptEscapes() {
        let s = Bridge.source(base: Config.base, permission: "default", keep: ["lec-key": "\"a\\b'</script>\""], env: "dev", shim: "SHIM")
        XCTAssertTrue(s.hasPrefix("if (String(location.href).indexOf(\"http:"))
        XCTAssertTrue(s.hasSuffix("\nSHIM"))
        XCTAssertFalse(s.contains("</script>"))
    }
}

/// 시험 안에서만 도는 작은 웹 서버(이 기계 안): 쪽마다 멀쩡함 · 오다 끊김 · 고장 쪽 · 답 없음 · 14초 늦음
private final class Pages {
    enum How { case whole, cut, broken, silent, late }

    var how: (String) -> How = { _ in .whole }
    /// 지금까지 달라고 한 쪽
    private(set) var asked: [String] = []
    private let listener: NWListener
    private var lines: [NWConnection] = []

    init() throws {
        listener = try NWListener(using: .tcp)
        listener.newConnectionHandler = { [weak self] line in
            self?.lines.append(line)
            line.start(queue: .main)
            self?.hear(line, Data())
        }
    }

    /// 열고 뿌리 주소를 돌려줌
    func start() async throws -> URL {
        listener.start(queue: .main)
        for _ in 0..<100 where listener.state != .ready { try await Task.sleep(nanoseconds: 100_000_000) }
        let port = try XCTUnwrap(listener.port).rawValue
        return try XCTUnwrap(URL(string: "http://localhost:\(port)/hisbooks/"))
    }

    func stop() {
        listener.cancel()
        lines.forEach { $0.cancel() }
    }

    private func hear(_ line: NWConnection, _ got: Data) {
        line.receive(minimumIncompleteLength: 1, maximumLength: 65_536) { [weak self] data, _, done, error in
            let all = got + (data ?? Data())
            if let end = all.range(of: Data("\r\n\r\n".utf8)) {
                self?.answer(line, String(decoding: all[..<end.lowerBound], as: UTF8.self))
            } else if !done && error == nil {
                self?.hear(line, all)
            }
        }
    }

    private func answer(_ line: NWConnection, _ head: String) {
        let path = head.split(separator: " ").dropFirst().first.map(String.init) ?? ""
        asked.append(path)
        let kind = how(path)
        if kind == .silent { return }
        let filler = String(repeating: "x", count: 9000)
        let body = Data(("<!doctype html><html><head><meta charset=utf-8><title>x</title></head><body><div id=app><p>x</p></div><!--"
            + filler + "--><script>document.body.id = 'end'</script></body></html>").utf8)
        let top = "HTTP/1.1 " + (kind == .broken ? "503 x" : "200 OK") + "\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: \(body.count)"
            + "\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n"
        let part: Data = kind == .cut ? body.prefix(4000) : body
        DispatchQueue.main.asyncAfter(deadline: .now() + (kind == .late ? 14 : 0)) {
            // 앞부분이 그려진 뒤에 끊음
            line.send(content: Data(top.utf8) + part, completion: .contentProcessed { _ in
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { line.cancel() }
            })
        }
    }
}
