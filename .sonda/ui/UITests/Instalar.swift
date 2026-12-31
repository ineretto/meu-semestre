import XCTest

class Paciente: Base {
    // Espera até `limite` segundos por um destes botões e toca. O simulador é lento: cada tela só avança quando a anterior apareceu.
    @discardableResult func quando(_ nomes: [String], _ apps: [XCUIApplication], ate limite: Double, _ rotulo: String) -> Bool {
        let fim = Date().addingTimeInterval(limite); var itens: [Item] = []
        while Date() < fim {
            itens = tela(apps)
            if let a = botao(nomes, itens) {
                usleep(1_500_000)   // a janela pode ainda estar se mexendo
                let b = botao(nomes, tela(apps)) ?? a
                foto(rotulo + "-antes"); tocar(b); sleep(3); passo(rotulo); foto(rotulo + "-depois"); return true
            }
            usleep(700_000)
        }
        var havia: [String] = []
        for i in itens where i.tipo != .other && (i.texto + i.id).count > 1 { havia.append(i.texto + "<" + i.id + ">") }
        passo(rotulo + " não apareceu"); foto(rotulo + "-faltou"); print("AVISO não achei \(nomes). Na tela: \(havia.prefix(30))"); return false
    }
    func adicionar(_ apps: [XCUIApplication]) {
        quando(["Adicionar Atalho", "Add Shortcut"], apps, ate: 75, "adicionar"); sleep(4); foto("fim")
        print("TEXTOS \(textos(tela([atalhos])).prefix(25))")
    }
}

// Caminho de quem instala pelo link: Safari, baixar, abrir o arquivo, adicionar o atalho.
final class C_Instalar: Paciente {
    let safari = XCUIApplication(bundleIdentifier: "com.apple.mobilesafari")
    let arquivos = XCUIApplication(bundleIdentifier: "com.apple.DocumentsApp")

    func test1() {
        XCUIDevice.shared.system.open(URL(string: ProcessInfo.processInfo.environment["ENDERECO"]!)!)
        guard quando(["Baixar", "Download"], [safari], ate: 150, "baixar") else { return }
        if botao(["Baixar"], tela([safari])) != nil { quando(["Baixar"], [safari], ate: 10, "baixar2") }
        sleep(5); var abriu = false
        for menu in ["PageFormatMenuButton", "MoreMenuButton"] where !abriu {
            guard quando([menu], [safari], ate: 15, "menu") else { continue }
            abriu = quando(["Downloads"], [safari], ate: 12, "downloads")
            if !abriu { safari.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.12)).tap(); sleep(2) }
        }
        if !abriu {   // plano B: app Arquivos
            arquivos.launch(); quando(["Explorar", "Browse"], [arquivos], ate: 30, "explorar"); quando(["Downloads"], [arquivos], ate: 20, "pasta")
        }
        quando(["Fotos Pesadas", "Fotos%20Pesadas"], [abriu ? safari : arquivos], ate: 30, "arquivo")
        adicionar([atalhos, springboard, safari])
    }
}

// Caminho curto: um link que abre direto o app Atalhos na tela de adicionar.
final class E_Importar: Paciente {
    func test1() {
        let endereco = ProcessInfo.processInfo.environment["ENDERECO"]!
        atalhos.launch(); sleep(4); pularBoasVindas()
        let url = "shortcuts://import-shortcut?url=" + endereco.addingPercentEncoding(withAllowedCharacters: .alphanumerics)! + "&name=Fotos%20Pesadas"
        XCUIDevice.shared.system.open(URL(string: url)!)
        adicionar([atalhos, springboard])
    }
}
