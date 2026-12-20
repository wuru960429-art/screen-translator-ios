import Foundation
import SwiftUI
import Translation
import Speech
import AVKit
import UIKit

/// Small rolling, privacy-safe event log available in Release builds.
/// Screen text and translations are deliberately excluded by callers.
enum DiagnosticLog {
    private static let queue = DispatchQueue(label: "com.wuru.screentranslator.diagnostics")
    private static let maximumBytes = 128 * 1024
    private static let formatter = ISO8601DateFormatter()

    static func write(_ message: String) {
        queue.async {
            guard let folder = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: sharedGroup) else { return }
            let url = folder.appendingPathComponent("app-diagnostic.log")
            let line = "\(formatter.string(from: Date())) \(message)\n"
            guard let lineData = line.data(using: .utf8) else { return }
            var data = (try? Data(contentsOf: url)) ?? Data()
            data.append(lineData)
            if data.count > maximumBytes {
                data = data.suffix(maximumBytes * 3 / 4)
                if let newline = data.firstIndex(of: 10) { data = data.suffix(from: data.index(after: newline)) }
            }
            try? data.write(to: url, options: .atomic)
        }
    }

    static func readAll() -> String {
        queue.sync {
            guard let folder = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: sharedGroup) else {
                return "共享容器不可用，无法读取日志。"
            }
            let app = (try? String(contentsOf: folder.appendingPathComponent("app-diagnostic.log"), encoding: .utf8)) ?? "（暂无 App 日志）"
            let broadcast = (try? String(contentsOf: folder.appendingPathComponent("broadcast-diagnostic.log"), encoding: .utf8)) ?? "（暂无广播扩展日志）"
            return "--- App ---\n\(app)\n--- 广播扩展 ---\n\(broadcast)"
        }
    }
}

struct ScreenDiagnosticsView: View {
    @ObservedObject var model: ScreenModel
    @State private var snapshot = ""
    @State private var log = ""
    @State private var copied = false
    @State private var sharing = false
    private let ticker = Timer.publish(every: 0.5, on: .main, in: .common).autoconnect()

    var body: some View {
        Form {
            Section("实时状态") {
                Text(snapshot).font(.system(.footnote, design: .monospaced)).textSelection(.enabled)
            }
            Section("操作") {
                Button {
                    UIPasteboard.general.string = model.diagnosticReport()
                    copied = true
                } label: { Label(copied ? "已复制状态与日志" : "一键复制状态与日志", systemImage: "doc.on.doc") }
                Button { sharing = true } label: { Label("分享诊断日志", systemImage: "square.and.arrow.up") }
                Text("日志只含时间、帧状态、耗时和错误，不记录识别出的屏幕文字或译文。最多保留约 128 KB App 日志和 64 KB 扩展日志。")
                    .font(.footnote).foregroundStyle(.secondary)
            }
            Section("最近日志") {
                Text(log).font(.system(.caption2, design: .monospaced)).textSelection(.enabled)
            }
        }
        .navigationTitle("诊断日志")
        .onAppear(perform: refresh)
        .onReceive(ticker) { _ in refresh() }
        .sheet(isPresented: $sharing) {
            DiagnosticShareSheet(text: model.diagnosticReport())
        }
    }

    private func refresh() {
        snapshot = model.diagnosticSnapshot()
        let all = DiagnosticLog.readAll()
        log = String(all.suffix(14000))
    }
}

struct DiagnosticShareSheet: UIViewControllerRepresentable {
    let text: String
    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: [text], applicationActivities: nil)
    }
    func updateUIViewController(_ controller: UIActivityViewController, context: Context) {}
}

struct CapabilityReport: Codable {
    let testedAt: Date
    let systemVersion: String
    let pictureInPictureSupported: Bool
    let languages: [String: String]
    let onDeviceSpeech: [String: Bool]
    let translationSamples: [String: String]
    let pipelineProbe: [String: String]
}

@MainActor enum DeviceDiagnostics {
    static func run() async -> CapabilityReport {
        var languages: [String: String] = [:]
        var translationSamples: [String: String] = [:]
        for code in ["en", "ja", "ko"] {
            #if targetEnvironment(simulator)
            languages[code] = "simulator-unavailable"
            #else
            let status = await LanguageAvailability().status(from: Locale.Language(identifier: code),
                                                             to: Locale.Language(identifier: "zh-Hans"))
            switch status {
            case .installed: languages[code] = "installed"
            case .supported: languages[code] = "download-required"
            case .unsupported: languages[code] = "unsupported"
            @unknown default: languages[code] = "unknown"
            }
            #if DEBUG
            if status == .installed {
                let example: String
                switch code {
                case "ja": example = "こんにちは"
                case "ko": example = "안녕하세요"
                default: example = "Airport train"
                }
                do {
                    let session = TranslationSession(installedSource: Locale.Language(identifier: code),
                                                     target: Locale.Language(identifier: "zh-Hans"))
                    translationSamples[code] = try await session.translate(example).targetText
                } catch { translationSamples[code] = "ERROR: \(error.localizedDescription)" }
            }
            #endif
            #endif
        }
        let speech = ["en-US", "ja-JP", "ko-KR"].reduce(into: [String: Bool]()) { result, locale in
            result[locale] = SFSpeechRecognizer(locale: Locale(identifier: locale))?.supportsOnDeviceRecognition ?? false
        }
        var pipelineProbe: [String: String] = [:]
        #if DEBUG
        let fixture = UIGraphicsImageRenderer(size: CGSize(width: 800, height: 300)).image { _ in
            UIColor.white.setFill()
            UIRectFill(CGRect(x: 0, y: 0, width: 800, height: 300))
            ("Airport train" as NSString).draw(at: CGPoint(x: 60, y: 95), withAttributes: [
                .font: UIFont.systemFont(ofSize: 78, weight: .bold), .foregroundColor: UIColor.black
            ])
        }
        do {
            let blocks = try RecognitionService.recognize(fixture)
            pipelineProbe["ocr"] = blocks.map(\.original).joined(separator: " | ")
            if let first = blocks.first {
                pipelineProbe["box"] = "\(first.box)"
                pipelineProbe["translation"] = try await LocalTranslator().translate(first.original, source: .english)
            }
        } catch { pipelineProbe["error"] = error.localizedDescription }
        #endif
        let report = CapabilityReport(testedAt: Date(), systemVersion: UIDevice.current.systemVersion,
                                      pictureInPictureSupported: AVPictureInPictureController.isPictureInPictureSupported(),
                                      languages: languages, onDeviceSpeech: speech,
                                      translationSamples: translationSamples, pipelineProbe: pipelineProbe)
        if let data = try? JSONEncoder().encode(report) {
            if let folder = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: sharedGroup) {
                try? data.write(to: folder.appendingPathComponent("capabilities.json"), options: .atomic)
            }
            if let folder = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first {
                try? data.write(to: folder.appendingPathComponent("capabilities.json"), options: .atomic)
            }
        }
        return report
    }
}
