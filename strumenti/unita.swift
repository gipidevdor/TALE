// SPDX-License-Identifier: Apache-2.0
// Inventario locale delle unità esposte da macOS.

import CoreML
import Darwin
import Foundation
import Metal

func modello() -> String {
    let chiave = "machdep.cpu.brand_string"
    var dimensione = 0
    guard sysctlbyname(chiave, nil, &dimensione, nil, 0) == 0, dimensione > 0 else {
        return "modello non disponibile"
    }
    var nome = [CChar](repeating: 0, count: dimensione)
    guard sysctlbyname(chiave, &nome, &dimensione, nil, 0) == 0 else {
        return "modello non disponibile"
    }
    return String(cString: nome)
}

func risposta(_ valore: Bool) -> String {
    valore ? "sì" : "no"
}

let sistema = ProcessInfo.processInfo
print("CPU: \(modello())")
print("Processori logici attivi: \(sistema.activeProcessorCount) su \(sistema.processorCount)")

let schede = MTLCopyAllDevices()
if schede.isEmpty {
    print("Metal non espone alcun dispositivo.")
}
for scheda in schede {
    print("Metal: \(scheda.name)")
    if #available(macOS 27, *) {
        print("  Basso consumo: proprietà non applicabile su Apple Silicon")
    } else {
        print("  Basso consumo: \(risposta(scheda.isLowPower))")
    }
    if #available(macOS 10.15, *) {
        print("  Memoria unificata: \(risposta(scheda.hasUnifiedMemory))")
    }
}

if #available(macOS 14, *) {
    let dispositivi = MLComputeDevice.allComputeDevices
    if dispositivi.isEmpty {
        print("Core ML non espone alcun dispositivo.")
    }
    for dispositivo in dispositivi {
        switch dispositivo {
        case .cpu:
            print("Core ML: processore centrale (CPU)")
        case .gpu(let grafica):
            print("Core ML: processore grafico (GPU) \(grafica.metalDevice.name)")
        case .neuralEngine(let neurale):
            print("Core ML: processore neurale (NPU) con \(neurale.totalCoreCount) nuclei")
        @unknown default:
            print("Core ML: tipo di dispositivo sconosciuto")
        }
    }
} else {
    print("L’elenco dei dispositivi Core ML richiede macOS 14 o successivo.")
}
