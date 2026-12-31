import XCTest

class Base: XCTestCase {
    let atalhos = XCUIApplication(bundleIdentifier: "com.apple.shortcuts")
    let springboard = XCUIApplication(bundleIdentifier: "com.apple.springboard")
    let saida = ProcessInfo.processInfo.environment["SAIDA"] ?? "/tmp/saida"
    static var n = 0

    // Sem isto, cada consulta espera o app "sossegar", o que nunca acontece enquanto o atalho mostra progresso.
    static let semEspera: Void = {
        if let c = NSClassFromString("XCUIApplicationProcess") {
            for n in ["waitForQuiescenceIncludingAnimationsIdle:", "waitForQuiescenceIncludingAnimationsIdle:isPreEvent:"] {
                guard let m = class_getInstanceMethod(c, NSSelectorFromString(n)) else { continue }
                if n.hasSuffix("isPreEvent:") { let b: @convention(block) (AnyObject, Bool, Bool) -> Void = { _, _, _ in }; method_setImplementation(m, imp_implementationWithBlock(b)) }
                else { let b: @convention(block) (AnyObject, Bool) -> Void = { _, _ in }; method_setImplementation(m, imp_implementationWithBlock(b)) }
                print("AVISO sem espera: \(n)")
            }
        }
    }()
    override func setUp() { setvbuf(stdout, nil, _IOLBF, 0); continueAfterFailure = true; _ = Base.semEspera; inicio = Date() }
    var inicio = Date()
    func passo(_ t: String) { print("PASSO \(Int(Date().timeIntervalSince(inicio)))s \(t)") }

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
    let ehFoto = NSPredicate(format: "(label CONTAINS 'MB' OR label CONTAINS[c] 'foto0' OR label CONTAINS[c] 'foto1' OR label CONTAINS[c] 'IMG_') AND NOT (label CONTAINS[c] 'Pesadas') AND NOT (label CONTAINS[c] 'Marque')")

    func linhas(_ app: XCUIApplication) -> XCUIElementQuery {
        for q in [app.cells.matching(ehFoto), app.cells.containing(ehFoto), app.buttons.matching(ehFoto), app.staticTexts.matching(ehFoto)] where q.count > 0 { return q }
        return app.cells
    }
    func botoes(_ app: XCUIApplication) { print("BOTOES \(app.buttons.allElementsBoundByIndex.prefix(25).map { $0.label })") }

    // MARCAR: quantas fotos marcar; -1 confirma sem marcar nenhuma.
    func test1() {
        let nome = env["ATALHO"] ?? "V0", marcar = Int(env["MARCAR"] ?? "0")!, passos = Int(env["PASSOS"] ?? "10")!
        atalhos.launch(); sleep(2); pularBoasVindas()
        XCUIDevice.shared.system.open(URL(string: "shortcuts://run-shortcut?name=" + nome.addingPercentEncoding(withAllowedCharacters: .alphanumerics)!)!)
        var marcou = false, tocouBloco = false
        for p in 1...passos {
            sleep(3); passo("p\(p)"); foto("\(nome)-p\(p)")
            if marcou, let b = botao("Apagar") { foto("\(nome)-confirma", springboard); print("TOCOU \(b.label)"); b.tap(); continue }
            if let b = autorizar() { foto("\(nome)-permissao", springboard); print("TOCOU \(b.label)"); b.tap(); continue }
            // Se o endereço não achar o atalho, roda tocando no bloco dele na biblioteca.
            if !tocouBloco, achar(["O arquivo não existe."], em: atalhos, espera: 0.3) != nil {
                print("AVISO atalho não encontrado pelo nome"); atalhos.buttons["OK"].firstMatch.tap(); sleep(1); tocouBloco = true
                print("BLOCOS \(atalhos.cells.allElementsBoundByIndex.prefix(8).map { $0.label })")
                if let b = achar([nome, "Novo Atalho"], em: atalhos, espera: 2, contem: true) { print("TOCOU \(b.label)"); b.tap() }
                continue
            }
            guard marcar != 0, !marcou else { continue }
            guard let app = [atalhos, springboard].first(where: { achar(["Marque as fotos que quer apagar"], em: $0, espera: 0.5, contem: true) != nil }) else { continue }
            let q = linhas(app); print("LINHAS \(q.count) em \(app == atalhos ? "Atalhos" : "SpringBoard")")
            for i in 0..<min(q.count, 12) { let e = q.element(boundBy: i); print("LINHA \(i): \(e.label) | \(e.staticTexts.allElementsBoundByIndex.map(\.label))") }
            for i in 0..<max(0, min(marcar, q.count)) { q.element(boundBy: i).tap() }
            foto("\(nome)-marcadas", app); marcou = true; botoes(app)
            if let ok = achar(["Concluído", "OK", "Pronto", "Continuar", "Selecionar", "Done"], em: app, espera: 2) { print("TOCOU \(ok.label)"); ok.tap() }
        }
        foto("\(nome)-fim"); botoes(atalhos)
    }
}

// Enche a galeria pelo app auxiliar, aceitando o pedido de acesso às fotos.
final class D_Semear: Base {
    func test1() {
        let app = XCUIApplication(); app.launchEnvironment["SEMEAR"] = ProcessInfo.processInfo.environment["PASSOS"] ?? "1000"
        app.launch(); let fim = Date().addingTimeInterval(330)
        while Date() < fim {
            if let b = autorizar() { print("TOCOU \(b.label)"); b.tap() }
            sleep(4)
            if app.state == .notRunning || app.staticTexts["FIM"].exists { break }
        }
        print("TOCOU nada mais: estado \(app.state.rawValue)")
    }
}
