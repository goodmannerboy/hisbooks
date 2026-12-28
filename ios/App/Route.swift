import Foundation

/// 설치 링크 하나(코드 · 누구 폰).
struct Invite: Equatable {
    let code: String
    /// "s" 학생 폰 · "p" 학부모님 폰 · nil 모름(웹이 물음)
    let who: String?
}

/// 주소를 풀고 어디로 보낼지 정하는 규칙. 화면과 상관없는 순수한 셈만 있음.
struct Route {
    let base: URL

    /// 웹 화면 안에서 여는 쪽
    static let pages: Set<String> = ["class.html", "class-app.html", "class-privacy.html"]

    enum Place: Equatable {
        /// 웹 화면 안
        case web
        /// 앱 안의 사파리 창
        case safari
        /// 아이폰이 정한 앱(전화 · 메일 · 앱스토어)
        case system
        /// 열지 않음
        case none
    }

    // MARK: 우리 주소인지

    /// 같은 서버(방식 · 이름 · 문)
    func sameServer(_ url: URL) -> Bool {
        url.scheme?.lowercased() == base.scheme && url.host?.lowercased() == base.host && url.port == base.port
            && url.user == nil && url.password == nil
    }

    /// 웹 화면 안에서 여는 쪽인지
    func isOurs(_ url: URL) -> Bool {
        guard sameServer(url) else { return false }
        let folder = base.path.hasSuffix("/") ? base.path : base.path + "/"
        return Route.pages.contains { url.path == folder + $0 }
    }

    /// 다리(앱 부르기)를 써도 되는 자리인지: 맨 위 틀 · 우리 서버 · 우리 폴더
    func mayTalk(mainFrame: Bool, scheme: String, host: String, port: Int, page: URL?) -> Bool {
        guard mainFrame, scheme.lowercased() == base.scheme, host.lowercased() == base.host, port == (base.port ?? 0) else { return false }
        guard let page = page else { return false }
        return isOurs(page)
    }

    // MARK: 어디로 보낼지

    func place(for url: URL, mainFrame: Bool) -> Place {
        let scheme = url.scheme?.lowercased() ?? ""
        switch scheme {
        case "https", "http":
            if !mainFrame { return .web }
            if isOurs(url) { return .web }
            if let h = url.host?.lowercased(), h == "apps.apple.com" || h == "itunes.apple.com" { return .system }
            return url.host == nil ? .none : .safari
        case "about":
            return .web
        case "blob", "data":
            return mainFrame ? .none : .web
        case "tel", "mailto", "sms", "itms-apps":
            return mainFrame ? .system : .none
        default:
            return .none
        }
    }

    // MARK: 여는 주소

    var start: URL { page("class.html") }

    func invite(_ i: Invite) -> URL {
        page("class-app.html?c=" + i.code + (i.who.map { "&w=" + $0 } ?? ""))
    }

    /// 앱이 꺼져 있을 때 알림을 누름(웹 일꾼과 같은 주소 꼴)
    func notice(_ ids: [String]) -> URL {
        if ids.count == 1 { return page("class.html?n=1#v=" + ids[0]) }
        return page("class.html?n=1" + (ids.isEmpty ? "" : "#n=" + ids.joined(separator: ",")))
    }

    func lecture(_ id: String) -> URL { page("class.html#v=" + id) }

    private func page(_ s: String) -> URL {
        URL(string: s, relativeTo: base)?.absoluteURL ?? base
    }

    // MARK: 코드 읽기

    /// `hisclass://i?c=…&w=…`
    func invite(fromScheme url: URL) -> Invite? {
        guard url.scheme?.lowercased() == "hisclass", url.host?.lowercased() == "i" else { return nil }
        return Route.invite(fromQuery: URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems)
    }

    /// 클립보드 글 → 우리 설치 링크일 때만. 그 밖의 글 · 주소는 nil.
    func invite(fromText text: String) -> Invite? {
        guard text.count <= 4000 else { return nil }
        for part in text.components(separatedBy: .whitespacesAndNewlines) where part.lowercased().hasPrefix("http") {
            guard let url = URL(string: part), isOurs(url), url.lastPathComponent != "class-privacy.html" else { continue }
            if let i = Route.invite(fromQuery: URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems) { return i }
        }
        return nil
    }

    enum Link: Equatable {
        case invite(Invite)
        case lecture(String)
        case notice([String])
    }

    /// 카톡이나 사파리에서 누른 우리 주소. 모르는 꼴이면 nil = 첫 화면
    func link(_ url: URL) -> Link? {
        guard isOurs(url), url.lastPathComponent != "class-privacy.html" else { return nil }
        let parts = URLComponents(url: url, resolvingAgainstBaseURL: false)
        if let i = Route.invite(fromQuery: parts?.queryItems) { return .invite(i) }
        let tail = parts?.fragment ?? ""
        if tail.hasPrefix("v=") {
            guard let id = Route.ids([String(tail.dropFirst(2))]).first else { return nil }
            let fromAlert = parts?.queryItems?.contains { $0.name == "n" && $0.value == "1" } ?? false
            return fromAlert ? .notice([id]) : .lecture(id)
        }
        if tail.hasPrefix("n=") {
            let ids = Route.ids(tail.dropFirst(2).split(separator: ",").map(String.init))
            return ids.isEmpty ? nil : .notice(ids)
        }
        return nil
    }

    private static func invite(fromQuery items: [URLQueryItem]?) -> Invite? {
        guard let items = items, let c = items.first(where: { $0.name == "c" })?.value?.lowercased(), isCode(c) else { return nil }
        let w = items.first(where: { $0.name == "w" })?.value
        return Invite(code: c, who: w == "s" || w == "p" ? w : nil)
    }

    private static func isCode(_ s: String) -> Bool {
        s.utf8.count == 32 && s.utf8.allSatisfy(isHex)
    }

    private static func isHex(_ b: UInt8) -> Bool {
        (b >= 48 && b <= 57) || (b >= 97 && b <= 102)
    }

    // MARK: 알림에 실린 강의 번호

    /// 웹 일꾼의 lecIds 와 같은 규칙: 소문자 UUID 꼴만 · 10개까지
    static func ids(_ value: Any?) -> [String] {
        guard let list = value as? [Any] else { return [] }
        var out: [String] = []
        for v in list {
            if out.count >= 10 { break }
            if let s = v as? String, isUUID(s) { out.append(s) }
        }
        return out
    }

    private static func isUUID(_ s: String) -> Bool {
        let b = Array(s.utf8)
        guard b.count == 36 else { return false }
        for (i, c) in b.enumerated() {
            if i == 8 || i == 13 || i == 18 || i == 23 {
                if c != 45 { return false }
            } else if !isHex(c) { return false }
        }
        return true
    }
}
