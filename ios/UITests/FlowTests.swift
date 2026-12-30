import Network
import UIKit
import XCTest

/// 시뮬레이터에서 앱을 실제로 써 봄. 웹은 이 기계 안의 시험 서버(ci/serve.py)가 연습 자료로 내보냄.
/// 그림은 시험 서버로 보내 store-app-out 가지에 남김.
@MainActor
final class FlowTests: XCTestCase {
    private let base = "http://localhost:8977/hisbooks/"
    private let code = "0123456789abcdef0123456789abcdef"
    private let lecture = "5eed0000-0000-4000-8000-000000000001"
    private let token = String(repeating: "ab", count: 32)
    private var springboard: XCUIApplication { XCUIApplication(bundleIdentifier: "com.apple.springboard") }
    private var pad: Bool { UIDevice.current.userInterfaceIdiom == .pad }

    // MARK: 도구

    /// 시험 서버에 한 가지를 시킴. URLSession 은 http 를 막으므로 날 소켓으로 보냄.
    @discardableResult
    private func host(_ path: String, _ body: Data = Data()) -> String {
        var ask = Data("POST /__host/\(path) HTTP/1.0\r\nContent-Length: \(body.count)\r\n\r\n".utf8)
        ask.append(body)
        let call = Call(ask)
        _ = XCTWaiter().wait(for: [call.done], timeout: 70)
        return call.finish()
    }

    /// 답의 글만
    private func answer(_ path: String, _ body: String = "") -> String {
        let all = host(path, Data(body.utf8)).components(separatedBy: "\r\n\r\n")
        return all.dropFirst().joined(separator: "\r\n\r\n").trimmingCharacters(in: .whitespacesAndNewlines)
    }

    private var head: String { pad ? "ipad-" : "iphone-" }

    private func shoot(_ name: String) {
        let shot = XCUIScreen.main.screenshot()
        let a = XCTAttachment(screenshot: shot)
        a.name = name
        a.lifetime = .keepAlways
        add(a)
        host("shot/" + head + name + ".png", shot.pngRepresentation)
    }

    /// 시험마다 맨 앞에서: 앞 시험이 도중에 멈췄어도 웹 · 클립보드 · 떠 있는 창을 처음대로
    private func clean() {
        host("web", Data("ok".utf8))
        host("paste")
        for n in ["취소", "Cancel"] {
            let b = springboard.alerts.buttons[n].firstMatch
            if b.exists && b.isHittable { b.tap(); pause(1) }
        }
    }

    /// 앱 주소를 열고 «‘히즈클래스’에서 열겠습니까?»에 답함. 느린 기기에서는 창이 6초보다 늦게 뜨고(12-29 iOS 26 아이패드),
    /// 창 없이 바로 열리는 기기도 있어 기다리던 화면이 먼저 나오면 그만둠
    private func openInvite(until e: XCUIElement) {
        host("openurl", Data(("hisclass://i?c=" + code + "&w=s").utf8))
        let end = Date().addingTimeInterval(25)
        repeat {
            for n in ["열기", "Open"] {
                for b in [springboard.alerts.buttons[n].firstMatch, springboard.buttons[n].firstMatch] where b.exists { b.tap(); return }
            }
            if e.exists { return }
            pause(0.5)
        } while Date() < end
    }

    // 모든 기다림은 아래 둘로: 못 찾으면 그 자리의 그림(…-fail.png)과 나무(…-fail.txt)를 남김

    /// 없으면 적어 두고 이어 감(맨 끝의 finish 가 실패로 만듦)
    @discardableResult
    private func look(_ e: XCUIElement, _ name: String, _ what: String, within s: TimeInterval, _ app: XCUIApplication) -> Bool {
        if e.waitForExistence(timeout: s) { return true }
        miss(name, what, app)
        return false
    }

    /// 없으면 거기서 멈춤
    private func see(_ e: XCUIElement, _ name: String, _ what: String, within s: TimeInterval, _ app: XCUIApplication, line: UInt = #line) {
        if look(e, name, what, within: s, app) { return }
        XCTFail(missed.joined(separator: " · "), line: line)
    }

    private var missed: [String] = []

    private func miss(_ name: String, _ what: String, _ app: XCUIApplication) {
        missed.append(what)
        shoot(name + "-fail")
        let tree = app.state == .runningForeground ? app.debugDescription : "앱이 앞에 없음"
        host("shot/" + head + name + "-fail.txt", Data((what + "\n\n" + tree + "\n\n" + springboard.debugDescription).utf8))
    }

    private func finish(line: UInt = #line) {
        if !missed.isEmpty { XCTFail(missed.joined(separator: " · "), line: line) }
    }

    /// 그림이 다 그려져 누를 수 있을 때까지
    private func settle(_ e: XCUIElement) {
        let end = Date().addingTimeInterval(10)
        while !e.isHittable && Date() < end { pause(0.5) }
        pause(2.5)
    }

    /// 지금 화면을 32×32 로 줄인 점들(0~255 · 왼쪽 위부터)
    private func dots() -> [(r: Double, g: Double, b: Double)] {
        guard let image = XCUIScreen.main.screenshot().image.cgImage else { return [] }
        let n = 32
        var raw = [UInt8](repeating: 0, count: n * n * 4)
        raw.withUnsafeMutableBytes { p in
            let c = CGContext(data: p.baseAddress, width: n, height: n, bitsPerComponent: 8, bytesPerRow: n * 4,
                              space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)
            c?.draw(image, in: CGRect(x: 0, y: 0, width: n, height: n))
        }
        return stride(from: 0, to: raw.count, by: 4).map { (r: Double(raw[$0]), g: Double(raw[$0 + 1]), b: Double(raw[$0 + 2])) }
    }

    /// 그 점들의 밝기(0 검정 · 1 하양)
    private func shades() -> [Double] { dots().map { (0.299 * $0.r + 0.587 * $0.g + 0.114 * $0.b) / 255 } }

    /// 바탕의 밝기 = 가운데 값(글자가 아니라 바탕)
    private func brightness() -> Double {
        let all = shades().sorted()
        return all.isEmpty ? -1 : all[all.count / 2]
    }

    /// 바탕만 있는 빈 화면이 아니라 무엇이 그려질 때까지(상태 줄은 빼고 봄)
    private func painted(within s: TimeInterval = 15) -> Bool {
        let end = Date().addingTimeInterval(s)
        repeat {
            let mid = shades().dropFirst(32 * 3).dropLast(32 * 3)
            if let low = mid.min(), let high = mid.max(), high - low > 0.2 { return true }
            pause(1)
        } while Date() < end
        return false
    }

    /// 밝아질 때까지 기다린 밝기(바탕 #F8F4E5 = 0.95 · 아직 안 그려진 까만 화면은 0)
    private func light() -> Double {
        let end = Date().addingTimeInterval(8)
        var b = brightness()
        while b < 0.6 && Date() < end { pause(0.5); b = brightness() }
        return b
    }

    /// 시계 줄이 새 첫 화면의 머리와 같은 초록(#1A6646 둘레)인가 = 글자가 없는 왼쪽 위 구석
    private func greenBar() -> Bool {
        guard let d = dots().first else { return false }
        return d.r < 60 && d.g > 80 && d.g < 125 && d.b < 95
    }

    private func launch(_ base: String? = nil, reset: Bool = true, more: [String] = []) -> XCUIApplication {
        continueAfterFailure = false
        let app = XCUIApplication()
        app.launchArguments = ["-hcBase", base ?? self.base, "-hcToken", token] + (reset ? ["-hcReset", "1"] : []) + more
        app.launch()
        return app
    }

    private func button(_ app: XCUIApplication, _ text: String) -> XCUIElement {
        app.webViews.buttons.matching(NSPredicate(format: "label CONTAINS %@", text)).firstMatch
    }

    /// 웹 안의 무엇이든(누르면 창이 뜨는 단추는 «단추»가 아닌 갈래로 나옴)
    private func thing(_ app: XCUIApplication, _ text: String) -> XCUIElement {
        app.webViews.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", text)).firstMatch
    }

    /// 목록에만 있는 단추(초대 화면 · 로그인 화면에는 없음)
    private func list(_ app: XCUIApplication) -> XCUIElement { thing(app, "내 메뉴") }

    /// 강의 화면에만 있는 단추
    private func player(_ app: XCUIApplication) -> XCUIElement { thing(app, "10초 뒤로") }

    private func login(_ app: XCUIApplication) -> XCUIElement { app.webViews.textFields.firstMatch }

    /// 붙여넣기 화면
    private func ask(_ app: XCUIApplication) -> XCUIElement {
        app.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", "‘붙여넣기’")).firstMatch
    }
    private func other(_ app: XCUIApplication) -> XCUIElement { app.buttons["이름과 번호로 들어가기"].firstMatch }

    /// 우리 웹이 복사한 것처럼(표시까지) 둠 · 안 되면 글만 둠
    private func copyLikeWeb(_ text: String) -> Bool {
        UIPasteboard.general.items = [["public.utf8-plain-text": text, "public.url": URL(string: text)!, "com.apple.WebKit.custom-pasteboard-data": Data("x".utf8)]]
        if answer("board").contains(text) { return true }
        host("paste", Data(text.utf8))
        return false
    }

    /// 아이폰의 붙여넣기 단추를 누름 · 돌려줌 = 그래도 허용 창이 떴는지
    private func tapPaste(_ app: XCUIApplication) -> Bool {
        let mine = app.descendants(matching: .any).matching(identifier: "paste").firstMatch
        let named = app.buttons.matching(NSPredicate(format: "label == %@ OR label == %@", "붙여넣기", "Paste")).firstMatch
        if mine.exists && mine.isHittable {
            mine.tap()
        } else if named.exists && named.isHittable {
            named.tap()
        } else {
            // 나무에 안 나오면 «이름과 번호로 들어가기» 바로 위 자리를 누름
            other(app).coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: -0.75)).tap()
        }
        guard let allow = first(["붙여넣기 허용", "Allow Paste"], in: [springboard], within: 4) else { return false }
        shoot("02-paste-system")
        allow.tap()
        return true
    }

    private func pause(_ s: TimeInterval) { _ = XCTWaiter().wait(for: [XCTestExpectation(description: "pause")], timeout: s) }

    /// 여러 이름 가운데 먼저 나오는 단추(기계 언어가 바뀌어도)
    private func first(_ names: [String], in apps: [XCUIApplication], within s: TimeInterval) -> XCUIElement? {
        let end = Date().addingTimeInterval(s)
        repeat {
            for a in apps {
                for n in names {
                    let b = a.buttons[n].firstMatch
                    if b.exists { return b }
                }
            }
            pause(0.5)
        } while Date() < end
        return nil
    }

    private func push(_ ids: [String]) {
        let list = ids.map { "\"" + $0 + "\"" }.joined(separator: ",")
        let body = "{\"aps\":{\"alert\":{\"title\":\"새 수업 영상이 올라왔어요\",\"body\":\"3과 본문 강의\"},\"sound\":\"default\"},\"ids\":[" + list + "]}"
        XCTAssertTrue(host("push", Data(body.utf8)).contains(" 200 "), "알림 보내기")
    }

    private func banner() -> XCUIElement {
        springboard.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", "새 수업 영상이 올라왔어요")).firstMatch
    }

    // MARK: 아이폰

    private var link: String { base + "class-app.html?c=" + code + "&w=s" }

    func test1First() throws {
        clean()
        let app = launch()
        see(login(app), "01-first", "로그인 칸", within: 40, app)
        let from = Date()
        let seen = painted(within: 40)
        let line = (seen ? "통과" : "실패") + String(format: " · 첫 화면: 로그인 칸이 생긴 뒤 %.1f초에 그려진 것을 봄", Date().timeIntervalSince(from))
        host("shot/" + head + "first.txt", Data(line.utf8))
        pause(1.5)
        shoot("01-first")
        XCTAssertTrue(seen, line)
        XCTAssertGreaterThan(brightness(), 0.6, "밝은 화면")
        XCTAssertFalse(app.otherElements["cover"].exists, "시작 덮개가 걷힘")
    }

    /// 설치 링크를 복사한 채 처음 켬 → 붙여넣기 단추 → 초대 화면 → 허락 → 목록 → 배너 → 강의 → 꺼진 채 알림.
    /// 한 곳에서 걸려도 다음을 이어 보고 맨 끝에 실패로 남김
    func test2PasteToLecture() throws {
        try XCTSkipIf(pad)
        clean()
        let marked = copyLikeWeb(link)
        var app = launch()
        let go = button(app, "시작하기")
        var system = false
        if look(ask(app), "02-paste-ask", "붙여넣기 화면", within: 25, app) {
            pause(1)
            shoot("02-paste-ask")
            if marked && !ask(app).label.contains("바로 들어가요") { missed.append("우리 웹이 복사한 것인데 글이 다름") }
            system = tapPaste(app)
        }
        let pasted = go.waitForExistence(timeout: 25)
        var note = (pasted ? "통과" : "실패") + " · 붙여넣기 단추 → 초대 화면" + (marked ? "" : "\n확인 · 웹이 복사한 표시는 못 넣어 글만으로 봄")
        if system { note += "\n확인 · 붙여넣기 단추 뒤 허용 창이 뜸" }
        if pasted {
            let left = answer("board").contains(code)
            note += "\n" + (left ? "실패" : "통과") + " · 들어간 뒤 클립보드를 비움"
            if left { missed.append("클립보드에 링크가 남음") }
        }
        host("shot/result-paste.txt", Data(note.utf8))
        if !pasted {
            // 앱 주소로 들어가 뒤 시험은 이어 감
            miss("03-paste", "붙여넣기 단추로 들어가지 못함", app)
            openInvite(until: go)
        }
        see(go, "03-invite", "초대 화면", within: 30, app)
        settle(go)
        shoot("03-invite")
        for _ in 0..<6 where !go.isHittable { app.swipeUp() }
        go.tap()
        let allow = first(["허용", "Allow"], in: [springboard], within: 20)
        shoot("04-notification-ask")
        if allow == nil { miss("04-notification", "알림 허락 창", app) }
        allow?.tap()
        if !look(list(app), "05-list", "허용 뒤 목록", within: 30, app) {
            // 로그인은 되어 있으므로 다시 켜서 이어 봄
            app.terminate()
            app = launch(reset: false)
            see(list(app), "05-list-again", "다시 켠 목록", within: 40, app)
        }
        pause(3)
        shoot("05-list")
        if !greenBar() { missed.append("시계 줄이 첫 화면의 머리와 다른 색") }

        // 앱을 보고 있을 때도 배너
        push([lecture])
        if look(banner(), "06-banner", "배너", within: 15, app) {
            shoot("06-banner")
            banner().tap()
            if look(player(app), "07-lecture", "알림을 누르면 강의 화면", within: 25, app) {
                pause(3)
                shoot("07-lecture")
            }
        }

        // 꺼진 채 알림을 누름
        app.terminate()
        pause(6)
        push([lecture])
        if look(banner(), "08-banner-cold", "꺼진 채 배너", within: 15, app) {
            banner().tap()
            _ = app.wait(for: .runningForeground, timeout: 20)
            // 막 켜지는 앱을 바로 들여다보면 시험 도구가 멈춤(kAXErrorServerNotFound)
            pause(10)
            if look(player(app), "08-lecture-cold", "꺼진 채 알림을 눌러도 강의 화면", within: 40, app) {
                pause(3)
                shoot("08-lecture-cold")
            }
        }

        // 다시 켜면 로그인 그대로
        app.terminate()
        app = launch(reset: false)
        if look(list(app), "12-again", "다시 켜면 로그인 그대로", within: 40, app) {
            shoot("12-again")
            if login(app).exists { missed.append("로그인 칸이 다시 나옴") }
        }

        // 카톡에서 강의 링크를 눌러 켜짐
        app.terminate()
        app = launch(reset: false, more: ["-hcLink", base + "class.html#v=" + lecture])
        if look(player(app), "17-link-lecture", "강의 링크로 켜면 강의 화면", within: 40, app) {
            pause(3)
            shoot("17-link-lecture")
        }
        finish()
    }

    func test3Offline() throws {
        clean()
        // 아무도 듣지 않는 문(웹킷이 스스로 막는 번호가 아닌 것)
        let app = launch("http://localhost:47111/hisbooks/")
        let text = app.staticTexts["인터넷에 연결되지 않았어요"].firstMatch
        see(text, "09-offline", "인터넷에 연결되지 않았어요", within: 30, app)
        pause(0.7)
        shoot("09-offline")
        let b = app.buttons["다시 열기"].firstMatch
        XCTAssertTrue(b.isHittable)
        b.tap()
        see(text, "09-offline-again", "다시 열기 뒤에도 그대로", within: 10, app)
        let end = Date().addingTimeInterval(12)
        while !b.isEnabled && Date() < end { pause(0.5) }
        XCTAssertTrue(b.isEnabled, "못 열면 다시 누를 수 있음")
    }

    /// 폰이 어두운 모드여도(시험 판의 -hcStyle dark) 덮개 · 붙여넣기 화면 · 웹이 모두 밝음.
    /// 이 도구로 켠 앱에는 기기를 어둡게 해도 밝음이 전해져(developer.apple.com/forums/thread/812656) 진짜 어두운 기기는 ci/run.sh 의 night 가 따로 켜서 봄
    func test4Dark() throws {
        try XCTSkipIf(pad)
        clean()
        defer { host("web", Data("ok".utf8)) }
        let dark = ["-hcStyle", "dark"]
        // 웹이 늦게 오게 해 두고 덮개를 찍음(지우고 켜면 그동안 창이 없어 까맘)
        host("web", Data("slow".utf8))
        let slow = launch(reset: false, more: dark)
        let cover = light()
        shoot("10-dark-cover")
        slow.terminate()
        host("web", Data("ok".utf8))

        host("paste", Data(link.utf8))
        let app = launch(more: dark)
        see(ask(app), "10-dark-ask", "붙여넣기 화면", within: 25, app)
        let paper = light()
        shoot("10-dark-ask")
        other(app).tap()
        see(login(app), "10-dark", "로그인 칸", within: 40, app)
        pause(3)
        let web = light()
        shoot("10-dark")
        let seen = answer("read/scheme-web.txt")
        let right = [cover, paper, web].allSatisfy { $0 > 0.6 } && seen.contains("\"web\":\"dark\"")
        let line = (right ? "통과" : "실패") + String(format: " · 어두운 폰에서도 밝음: 덮개 %.2f · 붙여넣기 %.2f · 웹 %.2f · ", cover, paper, web) + seen
        host("shot/result-dark.txt", Data(line.utf8))
        XCTAssertTrue(right, line)
    }

    /// 서버가 고장 쪽을 주거나 답이 없음 → «다시 열기» → 나으면 열림
    func test6Broken() throws {
        try XCTSkipIf(pad)
        clean()
        defer { host("web", Data("ok".utf8)) }
        let text = "화면을 열지 못했어요"
        host("web", Data("503".utf8))
        let app = launch()
        see(app.staticTexts[text].firstMatch, "13-broken", "503", within: 30, app)
        pause(0.7)
        shoot("13-broken")
        host("web", Data("ok".utf8))
        app.buttons["다시 열기"].firstMatch.tap()
        see(login(app), "13-mended", "나으면 열림", within: 40, app)
        app.terminate()
        host("web", Data("slow".utf8))
        // 덮개에 도는 표시가 나왔다가 «다시 열기»로
        let late = launch(reset: false)
        pause(3)
        shoot("13-late-cover")
        see(late.staticTexts[text].firstMatch, "13-late", "답이 없음", within: 30, late)
    }

    /// 설치 링크를 눌러 켜짐: 같은 링크를 복사해 둔 채여도 붙여넣기 화면 없이 바로 초대 화면
    func test8Link() throws {
        try XCTSkipIf(pad)
        clean()
        host("paste", Data(link.utf8))
        let app = launch(more: ["-hcLink", link])
        let go = button(app, "동의하고 시작하기")
        see(go, "17-link", "초대 화면", within: 40, app)
        XCTAssertFalse(ask(app).exists, "붙여넣기 화면이 없음")
        settle(go)
        shoot("17-link")
    }

    // MARK: 아이패드에서도

    func test5OpenLink() throws {
        clean()
        let app = launch()
        see(login(app), "11-first", "로그인 칸", within: 40, app)
        let go = button(app, "동의하고 시작하기")
        openInvite(until: go)
        see(go, "11-link", "초대 화면", within: 30, app)
        settle(go)
        shoot("11-link")
    }

    /// 붙여넣기 화면: 가장 큰 글씨 · 우리 링크가 아닌 주소 · 한 번 답하면 다시 묻지 않음
    func test7Ask() throws {
        let words = "https://example.com/board"
        clean()
        host("paste", Data(words.utf8))
        let big = launch(more: ["-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityXXXL"])
        see(ask(big), "14-ask-big", "큰 글씨의 붙여넣기 화면", within: 25, big)
        pause(1)
        shoot("14-ask-big")
        for e in [ask(big), other(big)] {
            XCTAssertGreaterThanOrEqual(e.frame.minX, 20, "큰 글씨가 왼쪽으로 넘치지 않음")
            XCTAssertLessThanOrEqual(e.frame.maxX, big.frame.width - 20, "큰 글씨가 오른쪽으로 넘치지 않음")
        }
        big.swipeUp()
        pause(1)
        shoot("14-ask-big-end")
        XCTAssertTrue(other(big).isHittable, "큰 글씨에서도 누를 수 있음")
        big.terminate()

        let app = launch()
        see(ask(app), "15-ask", "붙여넣기 화면", within: 25, app)
        XCTAssertFalse(ask(app).label.contains("바로 들어가요"), "어디서 온 주소인지 모르면 바로 들어간다고 말하지 않음")
        pause(1)
        shoot("15-ask")
        // 다른 앱에 다녀와도 화면과 단추가 그대로
        XCUIDevice.shared.press(.home)
        pause(2)
        app.activate()
        see(ask(app), "15-back", "다녀온 뒤 붙여넣기 화면", within: 25, app)
        pause(1)
        shoot("15-back")
        _ = tapPaste(app)
        see(login(app), "15-login", "우리 링크가 아니면 로그인 화면", within: 40, app)
        XCTAssertTrue(answer("board").contains(words), "다른 글은 클립보드에 그대로")
        app.terminate()
        let again = launch(reset: false)
        see(login(again), "15-again", "다시 켜면 바로 로그인 화면", within: 40, again)
        XCTAssertFalse(ask(again).exists, "다시 묻지 않음")
    }
}

/// 시험 서버에 보내는 부름 하나(답은 메인 줄에서만 모음)
private final class Call: @unchecked Sendable {
    let done = XCTestExpectation(description: "host")
    private let line = NWConnection(host: "127.0.0.1", port: 8977, using: .tcp)
    private var got = Data()

    init(_ ask: Data) {
        done.assertForOverFulfill = false
        line.start(queue: .main)
        line.send(content: ask, completion: .contentProcessed { _ in })
        read()
    }

    private func read() {
        line.receive(minimumIncompleteLength: 1, maximumLength: 65536) { data, _, end, error in
            if let d = data { self.got.append(d) }
            if end || error != nil { self.done.fulfill() } else { self.read() }
        }
    }

    func finish() -> String {
        line.cancel()
        return String(decoding: got, as: UTF8.self)
    }
}
