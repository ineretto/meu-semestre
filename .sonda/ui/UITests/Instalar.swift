import XCTest

// Segue o caminho de quem instala: abre o link no Safari, baixa e adiciona o atalho.
final class C_Instalar: Base {
    let safari = XCUIApplication(bundleIdentifier: "com.apple.mobilesafari")
    func tocar(_ textos: [String], _ app: XCUIApplication, _ espera: TimeInterval = 8, contem: Bool = false) -> Bool {
        guard let b = achar(textos, em: app, espera: espera, contem: contem) else { print("TOCOU nada: \(textos)"); return false }
        print("TOCOU \(b.label) [\(b.identifier)] tipo \(b.elementType.rawValue)"); b.tap(); return true
    }
    func test1() {
        let endereco = ProcessInfo.processInfo.environment["ENDERECO"]!
        safari.launch(); sleep(3); foto("safari", safari)
        XCUIDevice.shared.system.open(URL(string: endereco)!)
        sleep(6); foto("link", safari)
        _ = tocar(["Continuar", "Agora Não"], safari, 2)
        _ = tocar(["Baixar"], safari); sleep(5); foto("baixou", safari)
        if !tocar(["Downloads", "DownloadsButton", "Transferências"], safari, 5) {
            _ = tocar(["Mais", "MoreMenuButton", "PageFormatMenuButton"], safari, 3); sleep(1); foto("menu", safari)
            _ = tocar(["Downloads", "Transferências"], safari, 4, contem: true)
        }
        sleep(2); foto("lista", safari)
        _ = tocar(["Fotos Pesadas"], safari, 6, contem: true); sleep(8)
        foto("abriu-atalhos"); foto("abriu-safari", safari)
        _ = tocar(["Adicionar Atalho"], atalhos, 6); sleep(4); foto("adicionou")
    }
}
