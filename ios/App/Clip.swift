import UIKit

/// 클립보드에서 설치 링크 찾기.
/// 먼저 알림 없이 볼 수 있는 것(글이 있나 · 갈래 · 주소 꼴인가)만 봄. 주소가 있으면 iOS 16 부터는 읽지 않고 «붙여넣기» 단추를 보이게 함
/// (아이폰의 붙여넣기 단추로 받으면 허용 창이 뜨지 않음). iOS 15 에는 그 단추도 허용 창도 없어 바로 읽음.
@MainActor
final class Clip {
    enum Found: Equatable {
        /// 볼 것이 없음
        case nothing
        /// 이번에는 알 수 없음(늦거나 안 됨) → 다음에 앞으로 올 때 다시 봄
        case unsure
        /// 주소가 있음 → «붙여넣기» 단추를 보임 · ours = 우리 웹이 복사한 표시까지 있음
        case ask(ours: Bool)
        case invite(Invite)
    }

    /// 사파리에서 웹이 복사 이벤트로 넣은 우리 갈래 값이 담겨 오는 형
    nonisolated static let webMark = "com.apple.WebKit.custom-pasteboard-data"

    nonisolated static let canAsk: Bool = {
        if #available(iOS 16.0, *) { return true }
        return false
    }()

    private static let seenKey = "clip.seen"
    private static let missedKey = "clip.missed"
    private let route: Route
    private let store: UserDefaults
    private let asks: Bool
    private let board: () -> UIPasteboard
    /// 살피는 중
    private(set) var busy = false
    private var round = 0
    private var waiting = 0

    init(route: Route, store: UserDefaults = .standard, asks: Bool = Clip.canAsk, board: @escaping () -> UIPasteboard = { UIPasteboard.general }) {
        self.route = route
        self.store = store
        self.asks = asks
        self.board = board
    }

    /// 우리 웹의 «설치하기»가 복사한 것: 우리 표시와 주소 갈래가 있고, 사람이 글을 골라 복사할 때 생기는 갈래는 없음
    nonisolated static func fromOurs(_ types: [String]) -> Bool {
        types.contains(webMark) && types.contains("public.url") && !types.contains("public.html") && !types.contains("com.apple.webarchive")
    }

    /// 볼 만한지: 로그인한 적이 없으면 글이면 됨 · 있으면 우리 웹이 복사한 표시까지 있어야 함(다른 앱에서 복사한 주소에는 묻지 않음)
    nonisolated static func worthLooking(hasText: Bool, types: [String], everIn: Bool) -> Bool {
        hasText && (!everIn || fromOurs(types))
    }

    /// 지금 클립보드는 더 보지 않기로
    func skip() { see(board().changeCount) }

    private func see(_ count: Int) { store.set(count, forKey: Clip.seenKey) }
    private func seen(_ count: Int) -> Bool { store.object(forKey: Clip.seenKey) as? Int == count }

    /// 앱 주소로 바로 열림: 남아 있는 설치 링크를 비움. 읽지 않음(허용 창이 안 뜸).
    /// 웹이 복사한 표시가 있고 주소 꼴일 때만 · 그 밖의 글은 그대로 둠
    func leave(_ done: ((Bool) -> Void)? = nil) {
        skip()
        let board = self.board()
        let count = board.changeCount
        guard Clip.fromOurs(board.types) else { done?(false); return }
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

    func look(everIn: Bool, _ done: @escaping (Found) -> Void) {
        let board = self.board()
        let count = board.changeCount
        guard !busy else { done(.unsure); return }
        guard !seen(count) else { done(.nothing); return }
        guard Clip.worthLooking(hasText: board.hasStrings, types: board.types, everIn: everIn) else {
            see(count)
            done(.nothing)
            return
        }
        busy = true
        // 우리 웹이 복사한 표시와 주소 갈래가 있으면 꼴을 찾아볼 것도 없음(막 설치한 폰은 첫 꼴 찾기가 늦을 수 있음)
        if Clip.fromOurs(board.types) {
            if asks {
                busy = false
                done(.ask(ours: true))
            } else {
                read(board, done)
            }
            return
        }
        round += 1
        let mine = round
        waiting = mine
        // 꼴 찾기가 늦으면 기다리지 않음
        DispatchQueue.main.asyncAfter(deadline: .now() + 2.5) { [weak self] in
            guard let self = self, self.waiting == mine else { return }
            self.waiting = 0
            self.busy = false
            done(.unsure)
        }
        let want: Set<PartialKeyPath<UIPasteboard.DetectedValues>> = [\.probableWebURL]
        board.detectPatterns(for: want) { result in
            let found = (try? result.get()).map { !$0.isEmpty }   // nil = 찾기가 안 됨
            DispatchQueue.main.async { [weak self] in
                guard let self = self, self.waiting == mine else { return }
                self.waiting = 0
                // 살피는 사이 앱 주소로 열렸거나 클립보드가 바뀜
                if self.seen(count) || board.changeCount != count {
                    self.busy = false
                    done(.nothing)
                    return
                }
                guard let link = found else {
                    self.busy = false
                    done(.unsure)
                    return
                }
                if link && !self.asks {
                    self.read(board, done)
                    return
                }
                if !link { self.see(count) }
                self.busy = false
                done(link ? .ask(ours: false) : .nothing)
            }
        }
    }

    /// 화면이 멈추지 않게 뒤에서 읽음(다른 기기의 클립보드면 늦을 수 있음)
    private func read(_ board: UIPasteboard, _ done: @escaping (Found) -> Void) {
        DispatchQueue.global(qos: .userInitiated).async {
            let text = board.string
            DispatchQueue.main.async { [weak self] in
                guard let self = self else { return }
                let invite = self.took(text ?? "")
                self.busy = false
                if let i = invite { done(.invite(i)) } else { done(.nothing) }
            }
        }
    }

    /// 받은 글을 다룸: 우리 설치 링크면 클립보드를 비우고 돌려줌 · 다른 글은 그대로 둠 · nil = 글을 못 받음(다음에 다시 봄)
    func took(_ text: String?) -> Invite? {
        guard let text = text else {
            // 같은 클립보드를 두 번 못 받으면 그만 물음
            let count = board().changeCount
            if store.object(forKey: Clip.missedKey) as? Int == count { skip() }
            store.set(count, forKey: Clip.missedKey)
            return nil
        }
        let invite = route.invite(fromText: text)
        if invite != nil { board().items = [] }
        skip()
        return invite
    }
}
