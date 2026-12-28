import XCTest
@testable import HisClass

final class RouteTests: XCTestCase {
    private let r = Route(base: URL(string: "https://goodmannerboy.github.io/hisbooks/")!)
    private let home = "https://goodmannerboy.github.io/hisbooks/"
    private let code = "0123456789abcdef0123456789abcdef"
    private let id1 = "5eed0000-0000-4000-8000-000000000001"
    private let id2 = "5eed0000-0000-4000-8000-000000000002"

    private func place(_ s: String, main: Bool = true) -> Route.Place { r.place(for: URL(string: s)!, mainFrame: main) }

    func testPlaces() {
        XCTAssertEqual(place(home + "class.html"), .web)
        XCTAssertEqual(place(home + "class.html?n=1#v=" + id1), .web)
        XCTAssertEqual(place(home + "class-app.html?c=" + code), .web)
        XCTAssertEqual(place(home + "class-privacy.html"), .web)
        XCTAssertEqual(place("about:blank"), .web)
        // 같은 서버라도 다른 쪽은 앱 안에서 열지 않음
        XCTAssertEqual(place(home), .safari)
        XCTAssertEqual(place(home + "class-admin.html"), .safari)
        XCTAssertEqual(place(home + "x/class.html"), .safari)
        XCTAssertEqual(place("https://goodmannerboy.github.io/other/class.html"), .safari)
        XCTAssertEqual(place("http://goodmannerboy.github.io/hisbooks/class.html"), .safari)
        XCTAssertEqual(place("https://goodmannerboy.github.io:444/hisbooks/class.html"), .safari)
        XCTAssertEqual(place("https://goodmannerboy.github.io@example.com/hisbooks/class.html"), .safari)
        XCTAssertEqual(place("https://example.com/hisbooks/class.html"), .safari)
        // 아이폰이 정한 앱
        XCTAssertEqual(place("tel:0541234567"), .system)
        XCTAssertEqual(place("mailto:a@example.com"), .system)
        XCTAssertEqual(place("https://apps.apple.com/kr/app/id1"), .system)
        XCTAssertEqual(place("tel:0541234567", main: false), Route.Place.none)
        // 그 밖
        XCTAssertEqual(place("kakaotalk://x"), Route.Place.none)
        XCTAssertEqual(place("javascript:1"), Route.Place.none)
        XCTAssertEqual(place("blob:https://goodmannerboy.github.io/1"), Route.Place.none)
        XCTAssertEqual(place("file:///etc/hosts"), Route.Place.none)
        // 끼운 틀
        XCTAssertEqual(place("https://www.youtube-nocookie.com/embed/x", main: false), .web)
        XCTAssertEqual(place("data:text/html,x", main: false), .web)
    }

    func testMayTalk() {
        let page = URL(string: home + "class.html#x")
        func t(_ p: URL?, main: Bool = true, scheme: String = "https", host: String = "goodmannerboy.github.io", port: Int = 0) -> Bool {
            r.mayTalk(mainFrame: main, scheme: scheme, host: host, port: port, page: p)
        }
        XCTAssertTrue(t(page))
        XCTAssertFalse(t(page, main: false))
        XCTAssertFalse(t(page, scheme: "http"))
        XCTAssertFalse(t(page, host: "www.youtube.com"))
        XCTAssertFalse(t(page, port: 8443))
        XCTAssertFalse(t(URL(string: "https://goodmannerboy.github.io/other/")))
        XCTAssertFalse(t(nil))
    }

    func testInviteFromText() {
        XCTAssertEqual(r.invite(fromText: home + "class-app.html?c=" + code + "&w=s"), Invite(code: code, who: "s"))
        XCTAssertEqual(r.invite(fromText: "김하늘 학생 링크예요\n" + home + "class-app.html?c=" + code + "&w=p\n"), Invite(code: code, who: "p"))
        XCTAssertEqual(r.invite(fromText: home + "class.html?c=" + code), Invite(code: code, who: nil))
        XCTAssertEqual(r.invite(fromText: home + "class.html?w=x&c=" + code), Invite(code: code, who: nil))
        for bad in ["", "안녕하세요", code, "hisclass://i?c=" + code, home + "class.html", home + "class.html?c=123",
                    home + "class.html?c=" + code + "0", home + "class.html?c=" + String(repeating: "g", count: 32),
                    "https://example.com/hisbooks/class-app.html?c=" + code, home + "class-admin.html?c=" + code,
                    String(repeating: "가", count: 5000) + " " + home + "class.html?c=" + code] {
            XCTAssertNil(r.invite(fromText: bad), String(bad.prefix(80)))
        }
    }

    func testInviteFromScheme() {
        XCTAssertEqual(r.invite(fromScheme: URL(string: "hisclass://i?c=" + code + "&w=p")!), Invite(code: code, who: "p"))
        XCTAssertEqual(r.invite(fromScheme: URL(string: "HISCLASS://i?c=" + code.uppercased())!), Invite(code: code, who: nil))
        XCTAssertNil(r.invite(fromScheme: URL(string: "hisclass://x?c=" + code)!))
        XCTAssertNil(r.invite(fromScheme: URL(string: "hisclass://i")!))
        XCTAssertNil(r.invite(fromScheme: URL(string: home + "class.html?c=" + code)!))
    }

    func testLinks() {
        func l(_ s: String) -> Route.Link? { r.link(URL(string: s)!) }
        XCTAssertEqual(l(home + "class-app.html?c=" + code + "&w=p"), .invite(Invite(code: code, who: "p")))
        XCTAssertEqual(l(home + "class.html?c=" + code), .invite(Invite(code: code, who: nil)))
        XCTAssertEqual(l(home + "class.html#v=" + id1), .lecture(id1))
        XCTAssertEqual(l(home + "class.html?n=1#v=" + id1), .notice([id1]))
        XCTAssertEqual(l(home + "class.html?n=1#n=" + id1 + "," + id2), .notice([id1, id2]))
        // 나머지는 첫 화면
        for s in ["class.html", "class.html?n=1", "class.html#k=abc", "class.html#v=x", "class.html#v=" + id1 + "'", "class.html#n=x", "class.html#rec",
                  "class-app.html", "class-app.html?c=123", "class-privacy.html?c=" + code, "class-admin.html?c=" + code, ""] {
            XCTAssertNil(l(home + s), s)
        }
        XCTAssertNil(l("https://example.com/hisbooks/class.html#v=" + id1))
        XCTAssertNil(l("http://goodmannerboy.github.io/hisbooks/class.html#v=" + id1))
        XCTAssertEqual(r.lecture(id1).absoluteString, home + "class.html#v=" + id1)
    }

    func testAddresses() {
        XCTAssertEqual(r.start.absoluteString, home + "class.html")
        XCTAssertEqual(r.invite(Invite(code: code, who: "s")).absoluteString, home + "class-app.html?c=" + code + "&w=s")
        XCTAssertEqual(r.invite(Invite(code: code, who: nil)).absoluteString, home + "class-app.html?c=" + code)
        XCTAssertEqual(r.notice([]).absoluteString, home + "class.html?n=1")
        XCTAssertEqual(r.notice([id1]).absoluteString, home + "class.html?n=1#v=" + id1)
        XCTAssertEqual(r.notice([id1, id2]).absoluteString, home + "class.html?n=1#n=" + id1 + "," + id2)
    }

    func testIds() {
        XCTAssertEqual(Route.ids([id1, id2]), [id1, id2])
        XCTAssertEqual(Route.ids([id1.uppercased(), "x", 3, id1 + "0", id1.replacingOccurrences(of: "-", with: "0"), id2]), [id2])
        XCTAssertEqual(Route.ids(Array(repeating: id1, count: 14)).count, 10)
        XCTAssertEqual(Route.ids(nil), [])
        XCTAssertEqual(Route.ids(id1), [])
    }
}
