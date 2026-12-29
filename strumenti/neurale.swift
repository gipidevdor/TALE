// SPDX-License-Identifier: Apache-2.0
// Lotti di coppie per la funzione max(0, a*x + b*y + c) su Apple Silicon.
import CoreML
import Foundation

struct Coefficienti: Decodable {
    let a, b, c: Int64
}

let lato = 64
let canali = 16
let blocco = lato * lato * canali

// Campi protobuf del formato Core ML NeuralNetwork. Ogni posizione della
// convoluzione 1×1 è indipendente e usa i due canali come ingressi.
func naturale(_ valore: Int) -> Data {
    var n = valore
    var dati = Data()
    while n >= 128 {
        dati.append(UInt8(n & 127) | 128)
        n >>= 7
    }
    dati.append(UInt8(n))
    return dati
}

func numero(_ campo: Int, _ valore: Int) -> Data {
    naturale(campo << 3) + naturale(valore)
}

func gruppo(_ campo: Int, _ dati: Data) -> Data {
    naturale(campo << 3 | 2) + naturale(dati.count) + dati
}

func nome(_ campo: Int, _ testo: String) -> Data {
    gruppo(campo, Data(testo.utf8))
}

func pesi(_ valori: [Int64]) -> Data {
    let dati = valori.map { Float($0).bitPattern.littleEndian }
    return dati.withUnsafeBytes { gruppo(1, Data($0)) }
}

func tensore(_ nomeDato: String, _ canali: Int) -> Data {
    let forma = numero(1, canali) + numero(1, lato) + numero(1, lato) + numero(2, 65568)
    return nome(1, nomeDato) + gruppo(3, gruppo(5, forma))
}

func modello(_ f: Coefficienti) -> Data {
    let firma = gruppo(1, tensore("coppie", 2 * canali)) + gruppo(10, tensore("uscita", canali))
    let unita = numero(20, 1) + numero(20, 1) + numero(30, 1) + numero(30, 1)
    var filtro = numero(1, canali) + numero(2, 2 * canali) + numero(10, 1) + unita
    filtro += gruppo(50, Data()) + numero(70, 1)
    var matrice = [Int64](repeating: 0, count: 2 * canali * canali)
    for i in 0..<canali {
        matrice[2 * canali * i + i] = f.a
        matrice[2 * canali * i + i + canali] = f.b
    }
    filtro += gruppo(90, pesi(matrice)) + gruppo(91, pesi(Array(repeating: f.c, count: canali)))
    let somma = nome(1, "affine") + nome(2, "coppie") + nome(3, "somma") + gruppo(100, filtro)
    let soglia = nome(1, "rettifica") + nome(2, "somma") + nome(3, "uscita") + gruppo(130, gruppo(10, Data()))
    return numero(1, 4) + gruppo(2, firma) + gruppo(500, gruppo(1, somma) + gruppo(1, soglia))
}

func avvia(_ f: Coefficienti) async throws -> MLModel {
    let base = FileManager.default
    let cartella = base.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    try base.createDirectory(at: cartella, withIntermediateDirectories: false)
    defer { try? base.removeItem(at: cartella) }
    let fonte = cartella.appendingPathComponent("calcolo.mlmodel")
    try modello(f).write(to: fonte)
    let compilato = try await MLModel.compileModel(at: fonte)
    defer { try? base.removeItem(at: compilato) }
    let configurazione = MLModelConfiguration()
    configurazione.computeUnits = .cpuAndNeuralEngine
    let piano = try await MLComputePlan.load(contentsOf: compilato, configuration: configurazione)
    guard case .neuralNetwork(let rete) = piano.modelStructure else { throw Dato.indisponibile }
    var neurali = [String]()
    for strato in rete.layers {
        if let uso = piano.deviceUsage(for: strato), case .neuralEngine = uso.preferred {
            neurali.append(strato.name)
        }
    }
    guard neurali.contains("affine") else { throw Dato.indisponibile }
    let reteCaricata = try MLModel(contentsOf: compilato, configuration: configurazione)
    diagnostica("Core ML: piano con preferenza Neural Engine per " + neurali.joined(separator: ", "))
    return reteCaricata
}

enum Dato: Error { case invalido, indisponibile }

func diagnostica(_ testo: String) {
    FileHandle.standardError.write(Data((testo + "\n").utf8))
}

func leggi(_ quanti: Int) throws -> Data {
    var dati = Data()
    while dati.count < quanti {
        guard let parte = try FileHandle.standardInput.read(upToCount: quanti - dati.count),
              !parte.isEmpty else { throw Dato.invalido }
        dati.append(parte)
    }
    return dati
}

func lunghezza() throws -> Int? {
    guard let primo = try FileHandle.standardInput.read(upToCount: 1), !primo.isEmpty else { return nil }
    let dati = primo + (try leggi(3))
    return dati.withUnsafeBytes { Int($0.loadUnaligned(as: UInt32.self).littleEndian) }
}

func calcola(_ modello: MLModel, _ f: Coefficienti, _ n: Int) throws -> Data {
    let ingresso = try MLMultiArray(shape: [NSNumber(value: 2 * canali), NSNumber(value: lato), NSNumber(value: lato)], dataType: .float32)
    let dati = ingresso.dataPointer.assumingMemoryBound(to: Float.self)
    let fonte = try MLDictionaryFeatureProvider(dictionary: ["coppie": ingresso])
    var esiti = [Int64]()
    esiti.reserveCapacity(n)
    for inizio in stride(from: 0, to: n, by: blocco) {
        let quanti = min(blocco, n - inizio)
        let coppie = try leggi(16 * quanti)
        try coppie.withUnsafeBytes { valori in
            for i in 0..<blocco {
                let x = i < quanti ? valori.loadUnaligned(fromByteOffset: i*16, as: Int64.self).littleEndian : 0
                let y = i < quanti ? valori.loadUnaligned(fromByteOffset: i*16+8, as: Int64.self).littleEndian : 0
                guard x.magnitude <= 2048, y.magnitude <= 2048,
                      (f.a*x).magnitude + (f.b*y).magnitude + f.c.magnitude <= 2048 else { throw Dato.invalido }
                dati[i] = Float(x)
                dati[i + blocco] = Float(y)
            }
        }
        let previsione = try modello.prediction(from: fonte)
        guard let uscita = previsione.featureValue(for: "uscita")?.multiArrayValue,
              uscita.count == blocco else { throw Dato.indisponibile }
        try uscita.withUnsafeBytes { memoria in
            let passi = uscita.strides.map(\.intValue)
            guard uscita.dataType == .float32, passi == [lato * lato, lato, 1],
                  memoria.count >= blocco * MemoryLayout<Float>.size else { throw Dato.indisponibile }
            for elemento in memoria.bindMemory(to: Float.self).prefix(quanti) {
                guard let valore = Int64(exactly: elemento), (0...2048).contains(valore)
                else { throw Dato.indisponibile }
                esiti.append(valore.littleEndian)
            }
        }
    }
    return esiti.withUnsafeBytes { Data($0) }
}

do {
    guard let quanti = try lunghezza(), (1...4096).contains(quanti),
          let f = try? JSONDecoder().decode(Coefficienti.self, from: leggi(quanti)),
          [f.a, f.b, f.c].allSatisfy({ $0.magnitude <= 2048 }) else { throw Dato.invalido }
    let rete = try await avvia(f)
    while let n = try lunghezza() {
        guard (1...1048576).contains(n) else { throw Dato.invalido }
        let risposta = try autoreleasepool { try calcola(rete, f, n) }
        try FileHandle.standardOutput.write(contentsOf: risposta)
    }
} catch Dato.invalido {
    diagnostica("Dati neurali non validi o fuori dai limiti esatti.")
    exit(65)
} catch {
    diagnostica("Neural Engine non disponibile: " + String(describing: error))
    exit(69)
}
