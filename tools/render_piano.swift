// Enregistre les notes de piano du site à partir de la banque de sons de l'app
// (FluidR3, licence MIT), pour que le site sonne comme l'app.
//
//     swift tools/render_piano.swift <chemin de Zebra.sf2> assets/piano
//
// Une note sur trois demi-tons, de do2 à do6 : le navigateur transpose les
// autres d'un demi-ton au plus (assets/audio.js). Chaque note est tenue 2,6 s
// puis relâchée, enregistrée en mono et compressée en AAC (afconvert).
import AVFoundation

let args = CommandLine.arguments
guard args.count == 3 else {
    print("usage : swift render_piano.swift <Zebra.sf2> <dossier de sortie>")
    exit(1)
}
let bank = URL(fileURLWithPath: args[1])
let outDir = URL(fileURLWithPath: args[2])
try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)

let rate = 44_100.0
let hold = 2.6, release = 0.6

for midi in stride(from: 36, through: 84, by: 3) {
    let engine = AVAudioEngine()
    let sampler = AVAudioUnitSampler()
    engine.attach(sampler)
    let format = AVAudioFormat(standardFormatWithSampleRate: rate, channels: 2)!
    engine.connect(sampler, to: engine.mainMixerNode, format: format)
    try engine.enableManualRenderingMode(.offline, format: format, maximumFrameCount: 4096)
    try sampler.loadSoundBankInstrument(at: bank, program: 0,
                                        bankMSB: UInt8(kAUSampler_DefaultMelodicBankMSB),
                                        bankLSB: UInt8(kAUSampler_DefaultBankLSB))
    try engine.start()

    let total = AVAudioFrameCount((hold + release) * rate)
    let mono = AVAudioFormat(standardFormatWithSampleRate: rate, channels: 1)!
    let out = AVAudioPCMBuffer(pcmFormat: mono, frameCapacity: total)!
    let chunk = AVAudioPCMBuffer(pcmFormat: engine.manualRenderingFormat, frameCapacity: 4096)!

    sampler.startNote(UInt8(midi), withVelocity: 96, onChannel: 0)
    var done: AVAudioFrameCount = 0
    var released = false
    while done < total {
        if !released && Double(done) >= hold * rate {
            sampler.stopNote(UInt8(midi), onChannel: 0)
            released = true
        }
        let n = min(4096, total - done)
        _ = try engine.renderOffline(n, to: chunk)
        let l = chunk.floatChannelData![0], r = chunk.floatChannelData![1]
        let dst = out.floatChannelData![0]
        for i in 0..<Int(chunk.frameLength) { dst[Int(done) + i] = 0.5 * (l[i] + r[i]) }
        done += chunk.frameLength
    }
    out.frameLength = done
    // Un fondu de 50 ms à la fin, pour ne pas couper net.
    let fade = Int(0.05 * rate), dst = out.floatChannelData![0]
    for i in 0..<fade { dst[Int(done) - fade + i] *= Float(fade - i) / Float(fade) }
    engine.stop()

    let wav = outDir.appendingPathComponent("\(midi).caf")
    let file = try AVAudioFile(forWriting: wav, settings: mono.settings)
    try file.write(from: out)
    print("note \(midi) : \(done) images")
}
