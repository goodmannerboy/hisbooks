import Foundation

/// 로그인 지킴이: 웹 저장이 지워져도 다시 이름과 번호를 묻지 않게, 우리 칸 셋만 앱 안 파일에 한 벌 둠.
/// 백업에 넣지 않음 · 첫 잠금 해제 뒤에만 읽힘 · 앱을 지우면 함께 지워짐(키체인을 쓰지 않는 까닭).
struct Keeper {
    static let keys = ["lec-key", "lec-kids", "lec-inv-x"]
    private static let limit = 20_000

    let folder: URL
    private var file: URL { folder.appendingPathComponent("keep.json") }

    static let standard = Keeper(folder: FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
        .appendingPathComponent("HisClass", isDirectory: true))

    func read() -> [String: String] {
        guard let data = try? Data(contentsOf: file),
              let all = (try? JSONSerialization.jsonObject(with: data)) as? [String: String] else { return [:] }
        return Keeper.clean(all)
    }

    /// 웹이 준 값 그대로 바꿔 씀. 로그인 열쇠가 없으면(나가기) 파일을 지움. 돌려줌 = 로그인 열쇠가 있음.
    @discardableResult
    func write(_ value: [String: Any]) -> Bool {
        let v = Keeper.clean(value)
        guard Keeper.hasLogin(v) else { wipe(); return false }
        do {
            try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
            let data = try JSONSerialization.data(withJSONObject: v)
            try data.write(to: file, options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])
            Keeper.skipBackup(folder)
            Keeper.skipBackup(file)
        } catch {
            // 못 적으면 지킴이만 없는 것 · 웹 저장은 그대로
        }
        return true
    }

    func wipe() {
        try? FileManager.default.removeItem(at: file)
    }

    static func hasLogin(_ v: [String: String]) -> Bool {
        guard let raw = v["lec-key"], let data = raw.data(using: .utf8),
              let s = (try? JSONSerialization.jsonObject(with: data, options: [.fragmentsAllowed])) as? String else { return false }
        return !s.isEmpty
    }

    private static func clean(_ v: [String: Any]) -> [String: String] {
        var out: [String: String] = [:]
        for k in keys {
            if let s = v[k] as? String, s.utf8.count <= limit { out[k] = s }
        }
        return out
    }

    private static func skipBackup(_ url: URL) {
        var u = url
        var r = URLResourceValues()
        r.isExcludedFromBackup = true
        try? u.setResourceValues(r)
    }
}
