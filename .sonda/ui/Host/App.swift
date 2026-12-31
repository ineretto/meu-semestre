import SwiftUI
import Photos

// Enche a galeria do simulador com fotos pequenas de tamanho controlado (bloco de comentário dentro do JPEG).
@main struct HostApp: App {
    @State private var txt = "sonda"
    var body: some Scene { WindowGroup { Text(txt).task { await semear() } } }

    func semear() async {
        let env = ProcessInfo.processInfo.environment
        guard env["SEMEAR"] != nil || env["PASTA"] != nil else { return }
        let st = await PHPhotoLibrary.requestAuthorization(for: .readWrite)
        print("AUTORIZACAO \(st.rawValue)"); fflush(stdout)
        if let pasta = env["PASTA"] {   // fotos de teste prontas, com o nome original preservado
            for f in ((try? FileManager.default.contentsOfDirectory(atPath: pasta)) ?? []).sorted() where f.hasSuffix(".jpg") {
                do {
                    try await PHPhotoLibrary.shared().performChanges {
                        let o = PHAssetResourceCreationOptions(); o.originalFilename = f
                        PHAssetCreationRequest.forAsset().addResource(with: .photo, fileURL: URL(fileURLWithPath: pasta + "/" + f), options: o)
                    }
                    print("ENTROU \(f)")
                } catch { print("ERRO \(f) \(error)") }
                fflush(stdout)
            }
            exit(0)
        }
        guard let s = env["SEMEAR"], let n = Int(s) else { return }
        let base = UIGraphicsImageRenderer(size: CGSize(width: 240, height: 180)).image { c in
            UIColor.systemTeal.setFill(); c.fill(CGRect(x: 0, y: 0, width: 240, height: 180))
        }.jpegData(compressionQuality: 0.7)!
        let dir = FileManager.default.temporaryDirectory, t0 = Date()
        var feitos = 0
        while feitos < n {
            let lote = min(250, n - feitos), ini = feitos
            do {
                try await PHPhotoLibrary.shared().performChanges {
                    for i in 0..<lote {
                        let extra = 1000 + ((ini + i) * 7919) % 60000
                        var d = Data([0xFF, 0xD8, 0xFF, 0xFE, UInt8((extra + 2) >> 8), UInt8((extra + 2) & 255)])
                        d.append(Data(count: extra)); d.append(base.dropFirst(2))
                        let u = dir.appendingPathComponent("s\(ini + i).jpg"); try? d.write(to: u)
                        let o = PHAssetResourceCreationOptions(); o.shouldMoveFile = true
                        PHAssetCreationRequest.forAsset().addResource(with: .photo, fileURL: u, options: o)
                    }
                }
            } catch { print("ERRO \(error)"); break }
            feitos += lote
            print("SEMEADO \(feitos) em \(Int(Date().timeIntervalSince(t0)))s"); fflush(stdout)
        }
        print("FIM DA SEMEADURA"); fflush(stdout); exit(0)
    }
}
