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
        XCTAssertTrue(Clip.worthLooking(hasText: true, types: ["public.utf8-plain-text", Clip.webMark], everIn: true))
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

    func testFailures() {
        XCTAssertFalse(WebScreen.isRealFailure(NSError(domain: NSURLErrorDomain, code: NSURLErrorCancelled)))
        XCTAssertFalse(WebScreen.isRealFailure(NSError(domain: "WebKitErrorDomain", code: 102)))
        XCTAssertTrue(WebScreen.isRealFailure(NSError(domain: NSURLErrorDomain, code: NSURLErrorNotConnectedToInternet)))
        XCTAssertTrue(WebScreen.isDark(UIColor(red: 14 / 255, green: 19 / 255, blue: 17 / 255, alpha: 1)))
        XCTAssertFalse(WebScreen.isDark(UIColor(red: 248 / 255, green: 244 / 255, blue: 229 / 255, alpha: 1)))
    }

    /// 골라 쓰는 대리자 메서드는 서명이 조금만 어긋나도 조용히 안 불림 → 애플이 부르는 이름으로 실제로 있는지 봄
    func testDelegatesAreWired() {
        for s in ["webView:decidePolicyForNavigationAction:decisionHandler:", "webView:didCommitNavigation:", "webView:didFinishNavigation:",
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
        for s in ["scene:willConnectToSession:options:", "scene:openURLContexts:", "sceneDidBecomeActive:"] {
            XCTAssertTrue(SceneDelegate.instancesRespond(to: NSSelectorFromString(s)), s)
        }
    }

    // MARK: 묶음에 든 것

    func testBundle() throws {
        let b = Bundle.main
        XCTAssertEqual(b.bundleIdentifier, "io.github.goodmannerboy.hisclass")
        XCTAssertEqual(b.developmentLocalization, "ko")
        XCTAssertEqual(b.object(forInfoDictionaryKey: "CFBundleDisplayName") as? String, "히즈클래스")
        XCTAssertNotNil(b.object(forInfoDictionaryKey: "NSMicrophoneUsageDescription"))
        XCTAssertNotNil(b.url(forResource: "shim", withExtension: "js"))
        XCTAssertNotNil(b.url(forResource: "PrivacyInfo", withExtension: "xcprivacy"))
        XCTAssertEqual(UIImage(named: "LaunchLogo")?.size, CGSize(width: 160, height: 80))
        for c in ["Paper", "Ink", "Green"] { XCTAssertNotNil(UIColor(named: c), c) }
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
