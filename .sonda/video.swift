// Cria um vídeo de 1 s e completa com espaço vazio até ~15 MB, para ser o item mais pesado da galeria.
import AVFoundation
let url = URL(fileURLWithPath: CommandLine.arguments[1]); try? FileManager.default.removeItem(at: url)
let w = try AVAssetWriter(outputURL: url, fileType: .mov)
let i = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.jpeg, AVVideoWidthKey: 320, AVVideoHeightKey: 240])
let a = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: i, sourcePixelBufferAttributes: nil)
w.add(i); w.startWriting(); w.startSession(atSourceTime: .zero)
for f in 0..<30 {
    while !i.isReadyForMoreMediaData { usleep(5000) }
    var pb: CVPixelBuffer?; CVPixelBufferCreate(nil, 320, 240, kCVPixelFormatType_32BGRA, nil, &pb)
    CVPixelBufferLockBaseAddress(pb!, []); memset(CVPixelBufferGetBaseAddress(pb!)!, Int32(f * 8), CVPixelBufferGetBytesPerRow(pb!) * 240); CVPixelBufferUnlockBaseAddress(pb!, [])
    a.append(pb!, withPresentationTime: CMTime(value: CMTimeValue(f), timescale: 30))
}
i.markAsFinished(); let s = DispatchSemaphore(value: 0); w.finishWriting { s.signal() }; s.wait()
print("vídeo: estado \(w.status.rawValue) \(w.error.map { "\($0)" } ?? "")")
var d = try Data(contentsOf: url); let n = 15_000_000
d.append(contentsOf: [UInt8(n >> 24 & 255), UInt8(n >> 16 & 255), UInt8(n >> 8 & 255), UInt8(n & 255)]); d.append("free".data(using: .ascii)!); d.append(Data(count: n - 8))
try d.write(to: url)
