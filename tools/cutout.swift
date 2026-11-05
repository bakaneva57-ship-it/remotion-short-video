// Вырезает человека (или главный предмет) из картинки встроенным зрением macOS (Vision), без установок: PNG с прозрачным фоном.
// Запуск: SDKROOT=<SDK под версию swift> swift tools/cutout.swift <вход> <выход.png|выход.avif> [высота_px] [качество_avif 0–1]
// Выход .avif легче в 5–10 раз (качество по умолчанию 0.6, для героев игры 0.92; прозрачность сохраняется); ловушка с SDK — knowledge/pitfalls.md 2026-11-05.
// Высота необязательна: картинка уменьшается до неё (по умолчанию 1000 px), обрезается по краям фигуры.
import Foundation
import Vision
import CoreImage
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count >= 3 else {
    FileHandle.standardError.write("usage: swift cutout.swift in.png out.png [height]\n".data(using: .utf8)!)
    exit(2)
}
let inURL = URL(fileURLWithPath: args[1])
let outURL = URL(fileURLWithPath: args[2])
let targetH = args.count > 3 ? Double(args[3]) ?? 1000 : 1000
let quality = args.count > 4 ? Double(args[4]) ?? 0.6 : 0.6

guard let ci = CIImage(contentsOf: inURL) else { print("не открылась: \(args[1])"); exit(1) }
let handler = VNImageRequestHandler(ciImage: ci)
let req = VNGenerateForegroundInstanceMaskRequest()
do { try handler.perform([req]) } catch { print("Vision: \(error)"); exit(1) }
guard let obs = req.results?.first, !obs.allInstances.isEmpty else { print("фигура не найдена: \(args[1])"); exit(1) }

let buf = try obs.generateMaskedImage(ofInstances: obs.allInstances, from: handler, croppedToInstancesExtent: true)
var out = CIImage(cvPixelBuffer: buf)
let scale = min(1.0, targetH / out.extent.height)
if scale < 1.0 {
    out = out.transformed(by: CGAffineTransform(scaleX: scale, y: scale))
}
// чётные ширина и высота: AVIF с прозрачностью и нечётной шириной браузер Chrome не рисует (ловушка 2026-11-05)
let ext = out.extent.integral
let even = CGRect(x: ext.minX, y: ext.minY, width: CGFloat(Int(ext.width) & ~1), height: CGFloat(Int(ext.height) & ~1))
let ctx = CIContext()
guard let cg = ctx.createCGImage(out, from: even) else { print("не собралась картинка"); exit(1) }
let isAvif = outURL.pathExtension.lowercased() == "avif"
let type = isAvif ? "public.avif" : UTType.png.identifier
guard let dest = CGImageDestinationCreateWithURL(outURL as CFURL, type as CFString, 1, nil) else { print("формат не поддержан"); exit(1) }
let opts: [CFString: Any] = isAvif ? [kCGImageDestinationLossyCompressionQuality: quality] : [:]
CGImageDestinationAddImage(dest, cg, opts as CFDictionary)
CGImageDestinationFinalize(dest)
print("ок \(cg.width)x\(cg.height) → \(args[2])")
