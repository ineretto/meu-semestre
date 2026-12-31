import XCTest

// Segue o caminho de quem instala: abre o link no Safari, baixa, abre o arquivo e adiciona o atalho.
final class C_Instalar: Base {
    let safari = XCUIApplication(bundleIdentifier: "com.apple.mobilesafari")
    let arquivos = XCUIApplication(bundleIdentifier: "com.apple.DocumentsApp")

    // Procura por até `espera` segundos um botão com um destes nomes e toca; senão mostra o que havia na tela.
    @discardableResult func achar(_ nomes: [String], _ apps: [XCUIApplication], _ espera: Double = 8) -> Bool {
        let fim = Date().addingTimeInterval(espera); var itens: [Item] = []
        repeat { itens = tela(apps); if let b = botao(nomes, itens) { tocar(b); return true }; usleep(700_000) } while Date() < fim
        var havia: [String] = []
        for i in itens where i.tipo != .other && (i.texto + i.id).count > 1 { havia.append(i.texto + "<" + i.id + ">") }
        print("AVISO não achei \(nomes). Na tela: \(havia.prefix(40))"); return false
    }
    func test1() {
        let endereco = ProcessInfo.processInfo.environment["ENDERECO"]!
        safari.launch(); sleep(3); achar(["Continuar", "Agora Não"], [safari], 1)
        XCUIDevice.shared.system.open(URL(string: endereco)!)
        sleep(5); passo("link"); foto("link")
        achar(["Baixar", "Download"], [safari, springboard], 12); sleep(5); passo("baixou"); foto("baixou")
        if !achar(["Downloads", "DownloadsButton"], [safari], 3) {
            achar(["PageFormatMenuButton", "MoreMenuButton", "Mais"], [safari], 3); sleep(2); foto("menu")
            achar(["Downloads"], [safari], 3)
        }
        sleep(2); passo("lista"); foto("lista")
        if !achar(["Fotos Pesadas", "Fotos%20Pesadas"], [safari], 4) {   // plano B: app Arquivos, pasta Downloads
            arquivos.launch(); sleep(4); foto("arquivos"); achar(["Downloads"], [arquivos], 4); sleep(2); foto("arquivos-downloads")
            achar(["Fotos Pesadas"], [arquivos], 4)
        }
        sleep(7); passo("abriu"); foto("abriu"); print("TEXTOS \(textos(tela([springboard, atalhos])).prefix(30))")
        achar(["Adicionar Atalho", "Add Shortcut"], [atalhos, springboard, safari], 10); sleep(4); passo("adicionou"); foto("adicionou")
        print("TEXTOS \(textos(tela([atalhos])).prefix(30))")
    }
}
