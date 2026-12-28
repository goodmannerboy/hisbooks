import UIKit

/// 설치 링크를 복사한 채 켰을 때의 화면: 아이폰의 붙여넣기 단추(허용 창이 뜨지 않음)와 그냥 들어가기.
/// 붙여넣기 단추가 가려지거나 비쳐 보이지 않게, 이 화면은 맨 위에 움직임 없이 놓음.
@available(iOS 16.0, *)
final class AskView: UIView {
    /// 어디서 복사한 주소인지 모르면(읽지 않으므로) 바로 들어간다고 말하지 않음
    static func head(ours: Bool) -> String { ours ? "‘붙여넣기’를 누르면 바로 들어가요" : "설치 링크를 복사했다면\n‘붙여넣기’를 눌러 주세요" }
    static let line = "이름과 번호를 넣지 않아도 돼요"
    static func other(signedIn: Bool) -> String { signedIn ? "그대로 열기" : "이름과 번호로 들어가기" }

    /// 붙여넣기 단추로 받은 글(못 받으면 nil)
    var pasted: ((String?) -> Void)?
    var skipped: (() -> Void)?
    /// 우리 웹이 복사한 표시가 있었나(앱을 오가는 사이 다시 복사했으면 바뀜)
    var ours: Bool { didSet { title.text = AskView.head(ours: ours) } }

    private let title = UILabel()
    /// 붙여넣기 단추 자리(색은 만들 때만 정할 수 있어 밝기가 바뀌면 다시 만듦)
    private let slot = UIView()
    private var made: UIUserInterfaceStyle?
    /// 앱이 뒤로 갔다 옴
    private var stale = false

    init(ours: Bool, signedIn: Bool) {
        self.ours = ours
        super.init(frame: .zero)
        backgroundColor = Look.paper
        accessibilityIdentifier = "ask"
        accessibilityViewIsModal = true
        pasteConfiguration = UIPasteConfiguration(acceptableTypeIdentifiers: ["public.utf8-plain-text", "public.plain-text", "public.text", "public.url"])

        let logo = UIImageView(image: UIImage(named: "LaunchLogo"))
        logo.contentMode = .center
        logo.isAccessibilityElement = false

        title.text = AskView.head(ours: ours)
        title.font = UIFontMetrics(forTextStyle: .title2).scaledFont(for: UIFont.systemFont(ofSize: 22, weight: .bold))
        title.accessibilityTraits = .header
        let line = UILabel()
        line.text = AskView.line
        line.font = .preferredFont(forTextStyle: .body)
        for l in [title, line] {
            l.textColor = Look.ink
            l.textAlignment = .center
            l.numberOfLines = 0
            l.lineBreakStrategy = .hangulWordPriority
            l.adjustsFontForContentSizeCategory = true
        }

        let other = UIButton(type: .custom)
        other.setTitle(AskView.other(signedIn: signedIn), for: .normal)
        other.setTitleColor(Look.ink, for: .normal)
        other.setTitleColor(Look.ink.withAlphaComponent(0.5), for: .highlighted)
        other.titleLabel?.font = .preferredFont(forTextStyle: .body)
        other.titleLabel?.adjustsFontForContentSizeCategory = true
        other.titleLabel?.adjustsFontSizeToFitWidth = true
        other.titleLabel?.minimumScaleFactor = 0.4
        other.addTarget(self, action: #selector(tapOther), for: .touchUpInside)

        let stack = UIStackView(arrangedSubviews: [logo, title, line, slot, other])
        stack.axis = .vertical
        stack.alignment = .fill
        stack.spacing = 8
        stack.setCustomSpacing(32, after: logo)
        stack.setCustomSpacing(36, after: line)

        // 글씨를 크게 쓰는 폰에서는 넘치는 만큼 밀어 올려 봄
        let scroll = UIScrollView()
        let box = UIView()
        for v in [scroll, box, stack] as [UIView] { v.translatesAutoresizingMaskIntoConstraints = false }
        addSubview(scroll)
        scroll.addSubview(box)
        box.addSubview(stack)
        let fill = stack.widthAnchor.constraint(equalTo: box.widthAnchor, constant: -48)
        fill.priority = .defaultHigh
        let whole = box.heightAnchor.constraint(equalTo: scroll.frameLayoutGuide.heightAnchor)
        whole.priority = .defaultLow
        NSLayoutConstraint.activate([
            scroll.topAnchor.constraint(equalTo: safeAreaLayoutGuide.topAnchor),
            scroll.bottomAnchor.constraint(equalTo: safeAreaLayoutGuide.bottomAnchor),
            scroll.leadingAnchor.constraint(equalTo: safeAreaLayoutGuide.leadingAnchor),
            scroll.trailingAnchor.constraint(equalTo: safeAreaLayoutGuide.trailingAnchor),
            box.topAnchor.constraint(equalTo: scroll.contentLayoutGuide.topAnchor),
            box.bottomAnchor.constraint(equalTo: scroll.contentLayoutGuide.bottomAnchor),
            box.leadingAnchor.constraint(equalTo: scroll.contentLayoutGuide.leadingAnchor),
            box.trailingAnchor.constraint(equalTo: scroll.contentLayoutGuide.trailingAnchor),
            box.widthAnchor.constraint(equalTo: scroll.frameLayoutGuide.widthAnchor),
            box.heightAnchor.constraint(greaterThanOrEqualTo: scroll.frameLayoutGuide.heightAnchor),
            whole,
            stack.centerXAnchor.constraint(equalTo: box.centerXAnchor),
            stack.centerYAnchor.constraint(equalTo: box.centerYAnchor),
            stack.topAnchor.constraint(greaterThanOrEqualTo: box.topAnchor, constant: 24),
            stack.widthAnchor.constraint(lessThanOrEqualToConstant: 400),
            // 큰 글씨는 한 줄로 늘어나려 해 화면 밖으로 밀림 → 옆 여백 24 는 꼭 지킴
            stack.widthAnchor.constraint(lessThanOrEqualTo: box.widthAnchor, constant: -48),
            fill,
            slot.heightAnchor.constraint(greaterThanOrEqualToConstant: 54),
            other.heightAnchor.constraint(greaterThanOrEqualToConstant: 48)
        ])
        putPaste()
        // 앱을 오가면 붙여넣기 단추가 빈칸으로 남는 일이 있다고 해, 돌아올 때 새로 만듦
        let n = NotificationCenter.default
        n.addObserver(self, selector: #selector(away), name: UIApplication.didEnterBackgroundNotification, object: nil)
        n.addObserver(self, selector: #selector(back), name: UIApplication.didBecomeActiveNotification, object: nil)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError("init(coder:)") }

    /// 화면 낭독에 새 화면임을 알림
    func tell() { UIAccessibility.post(notification: .screenChanged, argument: title) }

    private func putPaste() {
        let now = traitCollection.userInterfaceStyle
        guard made != now else { return }
        made = now
        for v in slot.subviews { v.removeFromSuperview() }
        let c = UIPasteControl.Configuration()
        c.baseBackgroundColor = Look.green.resolvedColor(with: traitCollection)
        c.baseForegroundColor = UIColor.white
        c.cornerStyle = .capsule
        c.displayMode = .iconAndLabel
        let button = UIPasteControl(configuration: c)
        button.target = self
        button.accessibilityIdentifier = "paste"
        button.translatesAutoresizingMaskIntoConstraints = false
        slot.addSubview(button)
        NSLayoutConstraint.activate([
            button.topAnchor.constraint(equalTo: slot.topAnchor),
            button.bottomAnchor.constraint(equalTo: slot.bottomAnchor),
            button.leadingAnchor.constraint(equalTo: slot.leadingAnchor),
            button.trailingAnchor.constraint(equalTo: slot.trailingAnchor)
        ])
    }

    @objc private func away() { stale = true }

    @objc private func back() {
        guard stale else { return }
        stale = false
        made = nil
        putPaste()
    }

    override func didMoveToWindow() {
        super.didMoveToWindow()
        if window != nil { putPaste() }
    }

    override func traitCollectionDidChange(_ previousTraitCollection: UITraitCollection?) {
        super.traitCollectionDidChange(previousTraitCollection)
        putPaste()
    }

    /// 붙여넣기 단추를 누름
    override func paste(itemProviders: [NSItemProvider]) {
        guard let item = itemProviders.first(where: { $0.canLoadObject(ofClass: String.self) }) else { pasted?(nil); return }
        _ = item.loadObject(ofClass: String.self) { [weak self] text, _ in
            DispatchQueue.main.async { [weak self] in self?.pasted?(text) }
        }
    }

    @objc private func tapOther() { skipped?() }
}
