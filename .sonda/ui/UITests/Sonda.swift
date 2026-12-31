import XCTest

class Base: XCTestCase {
    let atalhos = XCUIApplication(bundleIdentifier: "com.apple.shortcuts")
    let springboard = XCUIApplication(bundleIdentifier: "com.apple.springboard")
    let saida = ProcessInfo.processInfo.environment["SAIDA"] ?? "/tmp/saida"
    static var n = 0

    override func setUp() { continueAfterFailure = true }

    func foto(_ nome: String, _ app: XCUIApplication? = nil) {
        Base.n += 1
        let p = "\(saida)/\(type(of: self))-" + String(format: "%02d", Base.n) + "-\(nome)"
        try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: p + ".png"))
        try? (app ?? atalhos).debugDescription.write(toFile: p + ".txt", atomically: true, encoding: .utf8)
    }

    func achar(_ textos: [String], em app: XCUIApplication, espera: TimeInterval = 4, contem: Bool = false) -> XCUIElement? {
        let fim = Date().addingTimeInterval(espera)
        repeat {
            for t in textos {
                let f = contem ? "label CONTAINS[c] %@" : "label ==[c] %@ OR identifier ==[c] %@"
                let pred = contem ? NSPredicate(format: f, t) : NSPredicate(format: f, t, t)
                let q = app.descendants(matching: .any).matching(pred)
                for i in 0..<min(q.count, 6) {
                    let e = q.element(boundBy: i)
                    if e.exists && e.isHittable { return e }
                }
            }
            usleep(300_000)
        } while Date() < fim
        return nil
    }

    func pularBoasVindas() {
        for _ in 0..<3 {
            guard let b = achar(["Continuar", "Continue", "Agora Não"], em: atalhos, espera: 2) else { return }
            b.tap(); sleep(1)
        }
    }
}

final class A_Editor: Base {
    func test1() {
        atalhos.launch(); sleep(4); foto("abre")
        pularBoasVindas(); foto("inicio")
        XCUIDevice.shared.system.open(URL(string: "shortcuts://create-shortcut")!)
        sleep(4); foto("novo")
        let campo = atalhos.searchFields.firstMatch
        if campo.waitForExistence(timeout: 5) {
            campo.tap(); sleep(1); campo.typeText("fotos"); sleep(2); foto("busca")
            if let a = achar(["Buscar Fotos", "Encontrar Fotos", "Find Photos"], em: atalhos) {
                a.tap(); sleep(2); foto("acao")
            }
        }
        if let o = achar(["Ordenar por", "Sort by"], em: atalhos, contem: true) { o.tap(); sleep(2); foto("ordenar") }
    }
}

final class B_Rodar: Base {
    func test1() {
        let nome = ProcessInfo.processInfo.environment["ATALHO"] ?? "Fotos Pesadas"
        atalhos.launch(); sleep(3); pularBoasVindas(); foto("biblioteca")
        let q = nome.addingPercentEncoding(withAllowedCharacters: .alphanumerics)!
        XCUIDevice.shared.system.open(URL(string: "shortcuts://run-shortcut?name=\(q)")!)
        for i in 0..<8 {
            sleep(3); foto("rodando\(i)")
            if let b = achar(["Permitir Acesso Total", "Permitir Acesso a Todas as Fotos", "Permitir Sempre", "Sempre Permitir", "Permitir"], em: springboard, espera: 1)
                ?? achar(["Permitir Acesso Total", "Permitir Sempre", "Sempre Permitir", "Permitir"], em: atalhos, espera: 1) {
                foto("permissao\(i)", springboard); b.tap()
            }
        }
    }
}
