import XCTest

// Um item da tela, lido de uma vez só (a tela muda enquanto o atalho roda; consulta ao vivo quebra).
struct Item { let texto: String, id: String, tipo: XCUIElement.ElementType, quadro: CGRect, onde: String }

class Base: XCTestCase {
    let atalhos = XCUIApplication(bundleIdentifier: "com.apple.shortcuts")
    let springboard = XCUIApplication(bundleIdentifier: "com.apple.springboard")
    let saida = ProcessInfo.processInfo.environment["SAIDA"] ?? "/tmp/saida"
    static var n = 0
    var inicio = Date()

    // Sem isto, cada consulta espera o app "sossegar", o que nunca acontece enquanto o atalho mostra progresso.
    static let semEspera: Void = {
        if let c = NSClassFromString("XCUIApplicationProcess") {
            for n in ["waitForQuiescenceIncludingAnimationsIdle:", "waitForQuiescenceIncludingAnimationsIdle:isPreEvent:"] {
                guard let m = class_getInstanceMethod(c, NSSelectorFromString(n)) else { continue }
                if n.hasSuffix("isPreEvent:") { let b: @convention(block) (AnyObject, Bool, Bool) -> Void = { _, _, _ in }; method_setImplementation(m, imp_implementationWithBlock(b)) }
                else { let b: @convention(block) (AnyObject, Bool) -> Void = { _, _ in }; method_setImplementation(m, imp_implementationWithBlock(b)) }
            }
        }
    }()
    override func setUp() { setvbuf(stdout, nil, _IOLBF, 0); continueAfterFailure = true; _ = Base.semEspera; inicio = Date() }
    func passo(_ t: String) { print("PASSO \(Int(Date().timeIntervalSince(inicio)))s \(t)") }

    func foto(_ nome: String) {
        Base.n += 1
        let p = "\(saida)/\(type(of: self))-" + String(format: "%02d", Base.n) + "-\(nome)"
        try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: p + ".png"))
    }

    func tela(_ apps: [XCUIApplication]? = nil) -> [Item] {
        var r: [Item] = []
        for a in apps ?? [springboard, atalhos] where a.state == .runningForeground || a.state == .runningBackground {
            guard let s = try? a.snapshot() else { continue }
            let onde = a === springboard ? "sistema" : "app"
            func anda(_ s: XCUIElementSnapshot) {
                r.append(Item(texto: s.label, id: s.identifier, tipo: s.elementType, quadro: s.frame, onde: onde))
                s.children.forEach(anda)
            }
            anda(s)
        }
        return r
    }
    func tocar(_ i: Item, _ dx: Double = 0.5, _ dy: Double = 0.5) {
        let p = CGVector(dx: i.quadro.minX + i.quadro.width * dx, dy: i.quadro.minY + i.quadro.height * dy)
        print("TOCOU \"\(i.texto)\" [\(i.id)] em \(Int(p.dx)),\(Int(p.dy)) (\(i.onde))")
        springboard.coordinate(withNormalizedOffset: .zero).withOffset(p).tap()
    }
    let visivel = CGRect(x: 0, y: 40, width: 402, height: 820)
    func casa(_ i: Item, _ comeco: String) -> Bool {
        guard [.button, .cell, .link, .menuItem].contains(i.tipo), i.quadro.width > 5, i.quadro.intersects(visivel) else { return false }
        let t = i.texto.lowercased(), c = comeco.lowercased()
        return t.hasPrefix(c) || i.id.lowercased() == c
    }
    func botao(_ comecos: [String], _ itens: [Item]) -> Item? {
        for c in comecos { if let b = itens.last(where: { casa($0, c) }) { return b } }
        return nil
    }
    func textos(_ itens: [Item]) -> [String] {
        var vistos = Set<String>(), r: [String] = []
        for i in itens where i.texto.count > 1 && i.quadro.intersects(visivel) && !vistos.contains(i.texto) { vistos.insert(i.texto); r.append(i.texto) }
        return r
    }
    func pularBoasVindas() {
        for _ in 0..<3 { guard let b = botao(["Continuar", "Continue", "Agora Não"], tela()) else { return }; tocar(b); sleep(1) }
    }
}

final class A_Editor: Base {
    func test1() {
        atalhos.launch(); sleep(5); foto("abre"); pularBoasVindas(); foto("inicio")
        XCUIDevice.shared.system.open(URL(string: "shortcuts://create-shortcut")!); sleep(6); foto("novo")
    }
}

// Roda um atalho e responde às telas. MARCAR: quantas fotos marcar; -1 confirma sem marcar nenhuma.
final class B_Rodar: Base {
    func test1() {
        let env = ProcessInfo.processInfo.environment
        let nome = env["ATALHO"] ?? "V0", marcar = Int(env["MARCAR"] ?? "0")!, passos = Int(env["PASSOS"] ?? "10")!, cancelar = env["CANCELAR"] != nil
        atalhos.launch(); sleep(2); pularBoasVindas()
        XCUIDevice.shared.system.open(URL(string: "shortcuts://run-shortcut?name=" + nome.addingPercentEncoding(withAllowedCharacters: .alphanumerics)!)!)
        inicio = Date(); var marcou = false, fim = 0
        for p in 1...passos {
            sleep(2); let itens = tela(); passo("p\(p)"); foto("\(nome)-p\(p)")
            if marcou, let apagar = botao(["Delete", "Apagar"], itens.filter { $0.onde == "sistema" }) {
                print("TEXTOS \(textos(itens).prefix(12))"); foto("\(nome)-confirma")
                tocar(cancelar ? (botao(["Cancel"], itens.filter { $0.onde == "sistema" }) ?? apagar) : apagar); continue
            }
            if let b = botao(["Permitir", "Sempre", "Allow", "Always Allow"], itens) { print("TEXTOS \(textos(itens).prefix(12))"); foto("\(nome)-permissao"); tocar(b); continue }
            if let r = itens.first(where: { $0.texto.hasPrefix("RELOGIO ") }) { print("TEXTOS \(r.texto)"); break }
            if marcou { print("TEXTOS \(textos(itens).prefix(16))"); fim += 1; if fim >= 4 { break }; continue }
            guard marcar != 0, let pedido = itens.first(where: { $0.texto.hasPrefix("Marque") }) else { continue }
            passo("lista na tela: \(pedido.texto)"); sleep(1)
            let agora = tela().filter { $0.onde == pedido.onde }, celulas = agora.filter { $0.tipo == .cell && $0.quadro.width > 100 }
            let nomes = agora.filter { $0.texto.contains(" · ") && !$0.texto.hasPrefix("Marque") }
            let alguns = nomes.prefix(6).map { $0.texto }, quadros = celulas.prefix(3).map { $0.quadro }
            print("LINHAS \(celulas.count) células, \(nomes.count) com nome: \(alguns); células em: \(quadros)")
            for i in 0..<max(0, marcar) {
                if nomes.isEmpty { if i / 5 < celulas.count { tocar(celulas[i / 5], 0.1 + 0.2 * Double(i % 5)) } }   // grade: 5 fotos por fileira
                else if i < nomes.count { tocar(nomes[i]) }
            }
            foto("\(nome)-marcadas"); marcou = true
            if let ok = botao(["OK", "Concluído", "Done", "Pronto"], tela().filter { $0.onde == pedido.onde }) { tocar(ok) } else { print("AVISO sem botão OK: \(textos(agora).prefix(20))") }
        }
        foto("\(nome)-fim"); passo("fim")
    }
}

// Enche a galeria pelo app auxiliar, aceitando o pedido de acesso às fotos.
final class D_Semear: Base {
    func test1() {
        let app = XCUIApplication(); app.launchEnvironment["SEMEAR"] = ProcessInfo.processInfo.environment["PASSOS"] ?? "1000"
        app.launch(); let fim = Date().addingTimeInterval(480)
        while Date() < fim {
            if let b = botao(["Permitir"], tela([springboard])) { tocar(b) }
            sleep(4); if app.state == .notRunning { break }
        }
        passo("semeadura: estado \(app.state.rawValue)"); app.terminate()
    }
}
