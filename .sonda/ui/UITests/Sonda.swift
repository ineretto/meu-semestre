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
        atalhos.launch(); sleep(5); foto("abre")
        pularBoasVindas(); foto("inicio")
        XCUIDevice.shared.system.open(URL(string: "shortcuts://create-shortcut")!)
        sleep(6); foto("novo")
    }
}

extension Base {
    // Qualquer alerta com um botão "Permitir..." que não seja o "Não Permitir".
    func autorizar() -> XCUIElement? {
        return botao("Permitir") ?? botao("Sempre")
    }
    func botao(_ comeco: String) -> XCUIElement? {
        for app in [springboard, atalhos] {
            let q = app.buttons.matching(NSPredicate(format: "label BEGINSWITH[c] %@", comeco))
            for i in 0..<min(q.count, 4) { let e = q.element(boundBy: i); if e.exists && e.isHittable { return e } }
        }
        return nil
    }
}

final class B_Rodar: Base {
    let env = ProcessInfo.processInfo.environment
    let permitir = ["Permitir Acesso Total", "Permitir Acesso a Todas as Fotos", "Permitir Acesso Completo", "Sempre Permitir", "Permitir Sempre", "Permitir"]

    func test1() {
        let nome = env["ATALHO"] ?? "V0", marcar = Int(env["MARCAR"] ?? "0")!, passos = Int(env["PASSOS"] ?? "10")!
        atalhos.launch(); sleep(2); pularBoasVindas()
        XCUIDevice.shared.system.open(URL(string: "shortcuts://run-shortcut?name=" + nome.addingPercentEncoding(withAllowedCharacters: .alphanumerics)!)!)
        var marcou = false
        for p in 1...passos {
            sleep(3); foto("\(nome)-p\(p)")
            if marcou, let b = botao("Apagar") {
                foto("\(nome)-confirma", springboard); print("TOCOU \(b.label)"); b.tap(); continue
            }
            if let b = achar(permitir, em: springboard, espera: 0.5) ?? achar(permitir, em: atalhos, espera: 0.5) ?? autorizar() {
                foto("\(nome)-permissao", springboard); print("TOCOU \(b.label)"); b.tap(); continue
            }
            if marcar > 0, !marcou, achar(["Marque as fotos que quer apagar"], em: atalhos, espera: 1, contem: true) != nil {
                let linhas = atalhos.cells
                print("LINHAS \(linhas.count)")
                for i in 0..<min(linhas.count, 12) { print("LINHA \(i): \(linhas.element(boundBy: i).label) | \(linhas.element(boundBy: i).staticTexts.allElementsBoundByIndex.map(\.label))") }
                for i in 0..<min(marcar, linhas.count) { linhas.element(boundBy: i).tap() }
                foto("\(nome)-marcadas"); marcou = true
                if let ok = achar(["Concluído", "OK", "Pronto", "Continuar", "Selecionar", "Done"], em: atalhos, espera: 2) { print("TOCOU \(ok.label)"); ok.tap() }
            }
        }
        foto("\(nome)-fim")
    }
}
