import UIKit

/// 클립보드에서 설치 링크 찾기.
/// 먼저 알림 없이 볼 수 있는 것(글이 있나 · 갈래 · 주소 꼴인가)만 보고, 주소가 있을 때만 읽음(이때 «붙여넣기 허용» 창이 한 번 뜸).
@MainActor
final class Clip {
    /// 사파리에서 웹이 복사 이벤트로 넣은 우리 갈래 값이 담겨 오는 형
    nonisolated static let webMark = "com.apple.WebKit.custom-pasteboard-data"

    private static let seenKey = "clip.seen"
    private let store = UserDefaults.standard
    private let route: Route
    /// 살피는 중(붙여넣기 창이 떠 있는 동안도)
    private(set) var busy = false
    private var round = 0
    private var waiting = 0

    init(route: Route) { self.route = route }

    /// 읽어 볼 만한지: 로그인한 적이 없으면 글이면 됨 · 있으면 우리 웹이 복사한 표시까지 있어야 함(다른 앱에서 복사한 주소에는 묻지 않음)
    nonisolated static func worthLooking(hasText: Bool, types: [String], everIn: Bool) -> Bool {
        hasText && (!everIn || types.contains(webMark))
    }

    /// 지금 클립보드는 보지 않기로(링크로 바로 열린 때)
    func skip() { store.set(UIPasteboard.general.changeCount, forKey: Clip.seenKey) }

    /// 앱 주소로 바로 열림: 남아 있는 설치 링크를 비움. 읽지 않음(붙여넣기 창이 안 뜸).
    /// 웹이 복사한 표시가 있고 주소 꼴일 때만 · 그 밖의 글은 그대로 둠
    func leave(_ board: UIPasteboard, _ done: ((Bool) -> Void)? = nil) {
        skip()
        let count = board.changeCount
        guard board.types.contains(Clip.webMark) else { done?(false); return }
        let want: Set<PartialKeyPath<UIPasteboard.DetectedValues>> = [\.probableWebURL]
        board.detectPatterns(for: want) { result in
            let found = (try? result.get()).map { !$0.isEmpty } ?? false
            DispatchQueue.main.async { [weak self] in
                guard let self = self, found, board.changeCount == count else { done?(false); return }
                board.items = []
                self.skip()
                done?(true)
            }
        }
    }

    func look(everIn: Bool, _ done: @escaping (Invite?) -> Void) {
        let board = UIPasteboard.general
        let count = board.changeCount
        guard !busy, store.object(forKey: Clip.seenKey) as? Int != count else { done(nil); return }
        guard Clip.worthLooking(hasText: board.hasStrings, types: board.types, everIn: everIn) else {
            store.set(count, forKey: Clip.seenKey)
            done(nil)
            return
        }
        busy = true
        round += 1
        let mine = round
        waiting = mine
        // 꼴 찾기가 늦으면 기다리지 않음(다음에 앞으로 올 때 다시 봄)
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { [weak self] in
            guard let self = self, self.waiting == mine else { return }
            self.waiting = 0
            self.busy = false
            done(nil)
        }
        let want: Set<PartialKeyPath<UIPasteboard.DetectedValues>> = [\.probableWebURL]
        board.detectPatterns(for: want) { result in
            let found = (try? result.get()).map { !$0.isEmpty }   // nil = 찾기가 안 됨
            DispatchQueue.main.async { [weak self] in
                guard let self = self, self.waiting == mine else { return }
                self.waiting = 0
                guard found == true else {
                    // 안 된 것은 본 것으로 적지 않음(다음에 앞으로 올 때 다시 봄)
                    if found == false { self.store.set(count, forKey: Clip.seenKey) }
                    self.busy = false
                    done(nil)
                    return
                }
                self.read(count, done)
            }
        }
    }

    /// 허용 창이 떠 있는 동안 화면이 멈추지 않게 뒤에서 읽음
    private func read(_ count: Int, _ done: @escaping (Invite?) -> Void) {
        DispatchQueue.global(qos: .userInitiated).async {
            let text = UIPasteboard.general.string
            DispatchQueue.main.async { [weak self] in
                guard let self = self else { return }
                let invite = text.flatMap { self.route.invite(fromText: $0) }
                if invite != nil {
                    UIPasteboard.general.items = []   // 우리 링크만 지움 · 다른 글은 그대로 둠
                    self.skip()
                } else {
                    self.store.set(count, forKey: Clip.seenKey)
                }
                self.busy = false
                done(invite)
            }
        }
    }
}
