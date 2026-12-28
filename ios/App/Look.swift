import UIKit

/// 색과, 웹이 뜨기 전 · 못 뜰 때의 두 화면.
enum Look {
    static let paper = UIColor(named: "Paper") ?? .systemBackground
    static let ink = UIColor(named: "Ink") ?? .label
    static let green = UIColor(named: "Green") ?? .systemGreen
}

/// 아이폰이 그리는 시작 화면과 똑같은 그림. 웹이 첫 그림을 그리면 걷음. 인터넷이 느려 오래 걸리면 도는 표시를 보임.
final class CoverView: UIView {
    private let wheel = UIActivityIndicatorView(style: .medium)

    init() {
        super.init(frame: .zero)
        backgroundColor = Look.paper
        let logo = UIImageView(image: UIImage(named: "LaunchLogo"))
        logo.contentMode = .center
        wheel.color = Look.green
        for v in [logo, wheel] as [UIView] {
            v.translatesAutoresizingMaskIntoConstraints = false
            addSubview(v)
        }
        NSLayoutConstraint.activate([
            logo.centerXAnchor.constraint(equalTo: centerXAnchor),
            logo.centerYAnchor.constraint(equalTo: centerYAnchor),
            wheel.centerXAnchor.constraint(equalTo: centerXAnchor),
            wheel.topAnchor.constraint(equalTo: logo.bottomAnchor, constant: 36)
        ])
        isAccessibilityElement = true
        accessibilityLabel = "히즈클래스"
        accessibilityIdentifier = "cover"
    }

    /// 웹을 열기 시작함
    func wait() {
        DispatchQueue.main.asyncAfter(deadline: .now() + 3) { [weak self] in
            guard let self = self, self.superview != nil else { return }
            self.wheel.startAnimating()
        }
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError("init(coder:)") }
}

/// 인터넷이 없을 때
final class RetryView: UIView {
    static let offline = "인터넷에 연결되지 않았어요"
    static let broken = "화면을 열지 못했어요"

    var retry: (() -> Void)?
    /// 다시 여는 중: 단추를 잠그고 도는 표시
    var trying = false {
        didSet {
            button.isEnabled = !trying
            if trying { wheel.startAnimating() } else { wheel.stopAnimating() }
        }
    }
    private let title = UILabel()
    private let button = UIButton(type: .custom)
    private let wheel = UIActivityIndicatorView(style: .medium)

    init() {
        super.init(frame: .zero)
        backgroundColor = Look.paper
        accessibilityIdentifier = "retry"

        title.font = .preferredFont(forTextStyle: .title3)
        title.adjustsFontForContentSizeCategory = true
        title.textColor = Look.ink
        title.textAlignment = .center
        title.numberOfLines = 0
        title.accessibilityTraits = .header

        let icon = UIImageView(image: UIImage(systemName: "wifi.slash", withConfiguration: UIImage.SymbolConfiguration(pointSize: 40, weight: .regular)))
        icon.tintColor = Look.ink.withAlphaComponent(0.55)
        icon.contentMode = .center
        icon.isAccessibilityElement = false

        button.setTitle("다시 열기", for: .normal)
        button.setTitleColor(.white, for: .normal)
        button.setTitleColor(UIColor.white.withAlphaComponent(0.6), for: .highlighted)
        button.setTitleColor(.clear, for: .disabled)
        button.titleLabel?.font = .preferredFont(forTextStyle: .headline)
        button.titleLabel?.adjustsFontForContentSizeCategory = true
        button.backgroundColor = Look.green
        button.layer.cornerRadius = 14
        button.addTarget(self, action: #selector(tap), for: .touchUpInside)
        wheel.color = .white
        wheel.isUserInteractionEnabled = false
        wheel.translatesAutoresizingMaskIntoConstraints = false
        button.addSubview(wheel)

        let stack = UIStackView(arrangedSubviews: [icon, title, button])
        stack.axis = .vertical
        stack.alignment = .center
        stack.spacing = 16
        stack.setCustomSpacing(28, after: title)
        stack.translatesAutoresizingMaskIntoConstraints = false
        addSubview(stack)
        NSLayoutConstraint.activate([
            stack.centerXAnchor.constraint(equalTo: centerXAnchor),
            stack.centerYAnchor.constraint(equalTo: centerYAnchor),
            stack.leadingAnchor.constraint(greaterThanOrEqualTo: safeAreaLayoutGuide.leadingAnchor, constant: 24),
            button.widthAnchor.constraint(greaterThanOrEqualToConstant: 200),
            button.heightAnchor.constraint(greaterThanOrEqualToConstant: 52),
            wheel.centerXAnchor.constraint(equalTo: button.centerXAnchor),
            wheel.centerYAnchor.constraint(equalTo: button.centerYAnchor)
        ])
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError("init(coder:)") }

    func show(_ text: String) {
        trying = false
        title.text = text
        isHidden = false
        UIAccessibility.post(notification: .screenChanged, argument: title)
    }

    @objc private func tap() { retry?() }
}
