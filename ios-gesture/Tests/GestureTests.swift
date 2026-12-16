import XCTest
import ObjectiveC

// Истински пръст в истинския Safari на симулатора: плъзгане с инерция, бавно плъзгане и спиране.
// Адресът идва от TEST_RUNNER_QA_URL; TEST_RUNNER_QA_BAR=top слага лентата на Safari горе (както е при Иво).
final class GestureTests: XCTestCase {
    let env = ProcessInfo.processInfo.environment
    override func setUp() { continueAfterFailure = true; Self.noIdle }

    // XCUITest чака приложението да „замре“ преди всеки жест; страница с жива картинка никога не замира и жестовете идват през минута
    static let noIdle: Void = {
        guard let c: AnyClass = NSClassFromString("XCUIApplicationProcess") else { print("QA няма XCUIApplicationProcess"); return }
        let one: @convention(block) (AnyObject, Bool) -> Void = { _, _ in }
        let two: @convention(block) (AnyObject, Bool, Bool) -> Void = { _, _, _ in }
        for (n, b) in [("waitForQuiescenceIncludingAnimationsIdle:", one as Any), ("waitForQuiescenceIncludingAnimationsIdle:isPreEvent:", two as Any)] {
            if let m = class_getInstanceMethod(c, NSSelectorFromString(n)) { method_setImplementation(m, imp_implementationWithBlock(b)); print("QA без чакане", n) }
        }
    }()

    func mark(_ name: String) {
        var r = URLRequest(url: URL(string: "http://127.0.0.1:8000/__mark?" + name)!); r.httpMethod = "POST"
        let s = DispatchSemaphore(value: 0)
        URLSession.shared.dataTask(with: r) { _, _, _ in s.signal() }.resume()
        _ = s.wait(timeout: .now() + 3)
    }
    func drag(_ app: XCUIApplication, _ from: CGFloat, _ to: CGFloat, _ v: CGFloat, hold: Double = 0) {
        let a = app.coordinate(withNormalizedOffset: CGVector(dx: 0.62, dy: from))
        let b = app.coordinate(withNormalizedOffset: CGVector(dx: 0.62, dy: to))
        a.press(forDuration: 0.02, thenDragTo: b, withVelocity: XCUIGestureVelocity(rawValue: v), thenHoldForDuration: hold)
    }

    func testBar() {   // Настройки → Apps → Safari → Tabs
        guard env["QA_BAR"] == "top" else { return }
        let s = XCUIApplication(bundleIdentifier: "com.apple.Preferences"); s.launch()
        func tap(_ label: String) -> Bool {
            for _ in 0..<12 {
                for q in [s.buttons[label], s.cells[label], s.cells.staticTexts[label].firstMatch, s.staticTexts[label].firstMatch, s.images[label]] where q.exists && q.isHittable { q.tap(); sleep(2); return true }
                s.swipeUp(velocity: .slow)
            }
            return false
        }
        print("QA Apps", tap("Apps")); print("QA Safari", tap("Safari"))
        sleep(1)
        var ok = false
        for _ in 0..<14 {
            let q = s.descendants(matching: .any).matching(NSPredicate(format: "label == 'Top' OR label == 'Top, Tabs' OR label == 'Address Bar at Top'")).firstMatch
            if q.exists && q.isHittable { q.tap(); ok = true; break }
            s.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.7)).press(forDuration: 0.05, thenDragTo: s.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.45)))
            let t = s.staticTexts["Tabs"]; if t.exists && t.isHittable { print("QA TREE", s.debugDescription.prefix(14000)) }
        }
        print("QA Top", ok)
        sleep(1)
        let a = XCTAttachment(screenshot: s.screenshot()); a.lifetime = .keepAlways; add(a)
    }

    func testScroll() {
        let app = XCUIApplication(bundleIdentifier: "com.apple.mobilesafari")
        app.activate()
        sleep(10)
        // подсказката на Safari („View Bookmarks…“) лежи върху страницата и гълта жестовете
        for n in ["Close", "close", "Dismiss", "xmark"] { let b = app.buttons[n]; if b.exists && b.isHittable { b.tap(); break } }
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).tap(); sleep(3)
        mark("start")
        // обикновен скрол: умерени плъзгания с инерция, с пауза за четене
        for i in 0..<9 { mark("norm\(i)"); drag(app, 0.74, 0.36, 1100); usleep(1_900_000) }
        mark("up"); for i in 0..<5 { mark("up\(i)"); drag(app, 0.34, 0.74, 1300); usleep(1_500_000) }
        // бавно, с пръст на екрана
        for i in 0..<5 { mark("slow\(i)"); drag(app, 0.74, 0.40, 260, hold: 0.6); usleep(1_200_000) }
        // силни плъзгания едно след друго
        for i in 0..<8 { mark("fast\(i)"); drag(app, 0.78, 0.28, 3200); usleep(500_000) }
        usleep(2_500_000)
        mark("end"); sleep(2)
    }
}
