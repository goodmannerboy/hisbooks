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

    private func shoot(_ name: String) {
        let shot = XCUIScreen.main.screenshot()
        let a = XCTAttachment(screenshot: shot)
        a.name = name
        a.lifetime = .keepAlways
        add(a)
        host("shot/" + (pad ? "ipad-" : "iphone-") + name + ".png", shot.pngRepresentation)
    }

    private func tree(_ name: String, _ app: XCUIApplication) {
        host("shot/" + (pad ? "ipad-" : "iphone-") + name + ".txt", Data(app.debugDescription.utf8))
    }

    private func launch(_ base: String? = nil, reset: Bool = true) -> XCUIApplication {
        continueAfterFailure = false
        let app = XCUIApplication()
        app.launchArguments = ["-hcBase", base ?? self.base, "-hcToken", token] + (reset ? ["-hcReset", "1"] : [])
        app.launch()
        return app
    }

    private func web(_ app: XCUIApplication, _ text: String) -> XCUIElement {
        app.webViews.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", text)).firstMatch
    }

    private func button(_ app: XCUIApplication, _ text: String) -> XCUIElement {
        app.webViews.buttons.matching(NSPredicate(format: "label CONTAINS %@", text)).firstMatch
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

    func test1First() throws {
        host("paste")
        let app = launch()
        XCTAssertTrue(app.webViews.textFields.firstMatch.waitForExistence(timeout: 40), "로그인 칸")
        pause(1.5)
        shoot("01-first")
        XCTAssertFalse(app.otherElements["cover"].exists, "시작 덮개가 걷힘")
    }

    /// 설치 링크를 복사한 채 처음 켬 → 붙여넣기 → 초대 화면 → 허락 → 목록 → 배너 → 강의 → 꺼진 채 알림
    func test2PasteToLecture() throws {
        try XCTSkipIf(pad)
        host("paste", Data((base + "class-app.html?c=" + code + "&w=s").utf8))
        let app = launch()
        pause(3)
        shoot("02-paste-ask")
        let go = button(app, "시작하기")
        if let allow = first(["붙여넣기 허용", "Allow Paste"], in: [springboard, app], within: 10) {
            allow.tap()
        } else {
            tree("02-paste-tree", springboard)
        }
        var pasted = go.waitForExistence(timeout: 20)
        host("shot/result-paste.txt", Data((pasted ? "붙여넣기로 들어감" : "붙여넣기로 못 들어감: 앱 주소로 대신함").utf8))
        if !pasted {
            host("openurl", Data(("hisclass://i?c=" + code + "&w=s").utf8))
            first(["열기", "Open"], in: [springboard], within: 6)?.tap()
            pasted = go.waitForExistence(timeout: 30)
        }
        XCTAssertTrue(pasted, "초대 화면")
        pause(1)
        shoot("03-invite")
        for _ in 0..<6 where !go.isHittable { app.swipeUp() }
        go.tap()
        let allow = first(["허용", "Allow"], in: [springboard], within: 20)
        shoot("04-notification-ask")
        XCTAssertNotNil(allow, "알림 허락 창")
        allow?.tap()
        XCTAssertTrue(web(app, "김하늘").waitForExistence(timeout: 30), "목록")
        pause(3)
        shoot("05-list")

        // 앱을 보고 있을 때도 배너
        push([lecture])
        XCTAssertTrue(banner().waitForExistence(timeout: 15), "배너")
        shoot("06-banner")
        banner().tap()
        pause(5)
        shoot("07-lecture")
        XCTAssertEqual(app.state, .runningForeground)

        // 꺼진 채 알림을 누름
        app.terminate()
        pause(1)
        push([lecture])
        XCTAssertTrue(banner().waitForExistence(timeout: 15), "꺼진 채 배너")
        banner().tap()
        XCTAssertTrue(app.wait(for: .runningForeground, timeout: 20))
        pause(8)
        shoot("08-lecture-cold")

        // 다시 켜면 로그인 그대로
        app.terminate()
        let again = launch(reset: false)
        XCTAssertTrue(web(again, "김하늘").waitForExistence(timeout: 30), "로그인 그대로")
    }

    func test3Offline() throws {
        host("paste")
        let app = launch("http://localhost:9/hisbooks/")
        XCTAssertTrue(app.staticTexts["인터넷에 연결되지 않았어요"].waitForExistence(timeout: 30))
        pause(0.7)
        shoot("09-offline")
        let b = app.buttons["다시 열기"]
        XCTAssertTrue(b.isHittable)
        b.tap()
        XCTAssertTrue(app.staticTexts["인터넷에 연결되지 않았어요"].waitForExistence(timeout: 10))
    }

    func test4Dark() throws {
        host("paste")
        XCUIDevice.shared.appearance = .dark
        defer { XCUIDevice.shared.appearance = .light }
        let app = launch()
        XCTAssertTrue(app.webViews.textFields.firstMatch.waitForExistence(timeout: 40))
        pause(1.5)
        shoot("10-dark")
    }

    // MARK: 앱 주소(아이패드에서도)

    func test5OpenLink() throws {
        host("paste")
        let app = launch()
        XCTAssertTrue(app.webViews.textFields.firstMatch.waitForExistence(timeout: 40))
        XCTAssertTrue(host("openurl", Data(("hisclass://i?c=" + code + "&w=s").utf8)).contains(" 200 "))
        first(["열기", "Open"], in: [springboard], within: 6)?.tap()
        XCTAssertTrue(button(app, "시작하기").waitForExistence(timeout: 30), "초대 화면")
        pause(1)
        shoot("11-link")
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
