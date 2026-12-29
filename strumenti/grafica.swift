// SPDX-License-Identifier: Apache-2.0
// Un processo per funzione. Il compilatore invia il nucleo Metal una sola volta
// e poi, per ogni lotto, il numero di coppie e i loro valori in ordine.
import Darwin
import Foundation
import Metal

struct Errore: Error, CustomStringConvertible {
    let description: String
    init(_ testo: String) { description = testo }
}

// Una lettura dalla condotta può terminare a metà di un intero.
func leggi(_ base: UnsafeMutableRawPointer, _ byte: Int, fineAmmessa: Bool = false) throws -> Bool {
    var letti = 0
    while letti < byte {
        let n = Darwin.read(STDIN_FILENO, base + letti, byte - letti)
        if n == 0 {
            if letti == 0 && fineAmmessa { return false }
            throw Errore("Ingresso troncato.")
        }
        if n < 0 {
            if errno == EINTR { continue }
            throw Errore("Lettura del lotto fallita.")
        }
        letti += n
    }
    return true
}

func lunghezza(fineAmmessa: Bool = false) throws -> Int? {
    var valore: UInt32 = 0
    let presente = try leggi(&valore, 4, fineAmmessa: fineAmmessa)
    return presente ? Int(UInt32(littleEndian: valore)) : nil
}

func scrivi(_ base: UnsafeRawPointer, _ byte: Int) throws {
    var scritti = 0
    while scritti < byte {
        let n = Darwin.write(STDOUT_FILENO, base + scritti, byte - scritti)
        if n < 0 && errno == EINTR { continue }
        guard n > 0 else { throw Errore("Scrittura dei risultati fallita.") }
        scritti += n
    }
}

func esegui() throws {
    guard let byte = try lunghezza(), byte > 0, byte <= 1_048_576 else {
        throw Errore("Lunghezza del sorgente Metal fuori intervallo.")
    }
    var dati = [UInt8](repeating: 0, count: byte)
    _ = try dati.withUnsafeMutableBytes { try leggi($0.baseAddress!, byte) }
    guard let testo = String(bytes: dati, encoding: .utf8), !testo.utf8.contains(0) else {
        throw Errore("Sorgente Metal non valido.")
    }
    guard let scheda = MTLCreateSystemDefaultDevice(), let coda = scheda.makeCommandQueue() else {
        throw Errore("Dispositivo Metal non disponibile.")
    }
    let libreria = try scheda.makeLibrary(source: testo, options: nil)
    guard let funzione = libreria.makeFunction(name: "calcola") else {
        throw Errore("Manca la funzione Metal «calcola».")
    }
    let calcolo = try scheda.makeComputePipelineState(function: funzione)
    let gruppo = min(256, calcolo.maxTotalThreadsPerThreadgroup)

    while let quanti = try lunghezza(fineAmmessa: true) {
        if quanti == 0 { continue }
        try autoreleasepool {
            guard quanti <= scheda.maxBufferLength / 16,
                  quanti <= scheda.recommendedMaxWorkingSetSize / 24,
                  let ingressi = scheda.makeBuffer(length: quanti * 16, options: .storageModeShared),
                  let risultati = scheda.makeBuffer(length: quanti * 8, options: .storageModeShared)
            else { throw Errore("Memoria insufficiente per il lotto.") }
            _ = try leggi(ingressi.contents(), quanti * 16)
            guard let comando = coda.makeCommandBuffer(),
                  let invio = comando.makeComputeCommandEncoder()
            else { throw Errore("Impossibile preparare il calcolo Metal.") }
            invio.setComputePipelineState(calcolo)
            invio.setBuffer(ingressi, offset: 0, index: 0)
            invio.setBuffer(risultati, offset: 0, index: 1)
            invio.dispatchThreads(MTLSize(width: quanti, height: 1, depth: 1),
                                  threadsPerThreadgroup: MTLSize(width: gruppo, height: 1, depth: 1))
            invio.endEncoding()
            comando.commit()
            comando.waitUntilCompleted()
            guard comando.status == .completed else {
                throw Errore("Calcolo Metal fallito: " + (comando.error?.localizedDescription ?? "esito inatteso"))
            }
            try scrivi(risultati.contents(), quanti * 8)
        }
    }
}

do {
    try esegui()
} catch {
    FileHandle.standardError.write(Data("Grafica: \(error)\n".utf8))
    exit(1)
}
