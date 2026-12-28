import Foundation

/// 앱에 정해 둔 값.
enum Config {
    /// 웹 주소의 뿌리. 여는 쪽은 `Route.pages` 뿐.
    static let home = URL(string: "https://goodmannerboy.github.io/hisbooks/")!

    /// UA 꼬리표와 `__hcInit.ver`.
    static let version = "1.0"

#if DEBUG
    // 시험 판에서만 있는 길: 여는 주소와 토큰을 실행 인자로 바꿈(-hcBase 주소 · -hcToken 글 · -hcReset 1 · -hcStyle dark · -hcLink 주소). 배포 판에는 이 부분이 들어가지 않음.
    // 알림이나 주소로 켜질 때는 인자가 없으므로, 시험 기계는 같은 이름을 Info.plist 에도 넣어 둠(저장소의 Info.plist 에는 없음).
    static func argument(_ name: String) -> String? {
        let all = ProcessInfo.processInfo.arguments
        if let i = all.firstIndex(of: "-" + name), i + 1 < all.count { return all[i + 1] }
        return Bundle.main.object(forInfoDictionaryKey: name) as? String
    }

    /// 단위 시험이 앱을 띄울 때는 아무 데도 닿지 않는 주소(바깥 서버를 부르지 않게).
    private static var underUnitTest: Bool {
        ProcessInfo.processInfo.environment["XCTestConfigurationFilePath"] != nil
    }

    static let base: URL = {
        if underUnitTest { return URL(string: "http://localhost:9/hisbooks/")! }
        if let s = argument("hcBase"), let u = URL(string: s) { return u }
        return home
    }()
    static let fakeToken: String? = argument("hcToken")
    static let reset: Bool = argument("hcReset") == "1"
    /// 어두운 모습으로 켬(명령줄로 돌리는 화면 시험에서는 기기를 어둡게 해도 앱에 전해지지 않음)
    static let dark: Bool = argument("hcStyle") == "dark"
    /// 카톡에서 누른 우리 링크로 켜진 것처럼(진짜 길은 서명한 앱과 진짜 폰에서만 됨)
    static let link: URL? = argument("hcLink").flatMap { URL(string: $0) }
#else
    static let base: URL = home
#endif

    /// 켜지는 차례를 한 줄씩 파일에 남김(시험 기계가 거둠). 배포 판에서는 아무 일도 안 함
    @inline(__always)
    static func step(_ text: @autoclosure () -> String) {
#if DEBUG
        let p = ProcessInfo.processInfo
        let line = Data((String(format: "%.1f %d ", p.systemUptime, p.processIdentifier) + text() + "\n").utf8)
        let file = FileManager.default.temporaryDirectory.appendingPathComponent("steps.txt")
        if let h = try? FileHandle(forWritingTo: file) {
            h.seekToEndOfFile()
            h.write(line)
            h.closeFile()
        } else {
            try? line.write(to: file)
        }
#endif
    }
}
