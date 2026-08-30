---
pnt: 0341
titolo: "Pacchetto auto-delimitante di oggetti TALO"
stato: Accettata
tipo: Standard
creata: 2026-08-13
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/353"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0005
  - 0013
  - 0339
  - 0340
grado: G2
---

# PNT-0341 — Pacchetto auto-delimitante di oggetti TALO

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0341 |
| Titolo | Pacchetto auto-delimitante di oggetti TALO |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#353](https://github.com/gpicchiarelli/TALE/issues/353) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0339, PNT-0340 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: TALP v1 → quattro TALO → Mach-O → uscita 42 |

## 2. Abstract

La proposta introduce TALP v1, un contenitore binario auto-delimitante per i
quattro oggetti TALO del profilo a diamante. Il linker valida intestazione,
conteggio, lunghezze e consumo completo, estrae gli oggetti e delega la loro
classificazione indipendente dall'ordine al candidato PNT-0340.

## 3. Motivazione

### 3.1 Problema

PNT-0340 rimuove il significato semantico delle posizioni, ma richiede ancora
otto parametri distinti `(oggetto, dimensione)`. Non esiste un singolo ingresso
binario che possa essere conservato, trasmesso e validato prima del link.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Programmi modulari collegabili da un solo pacchetto binario di oggetti separati |
| Nuova proprietà del compilatore | Il linker delimita e valida la collezione prima di interpretare ciascun TALO |
| Avanzamento verso `talec` in TALE | Introduce il confine serializzato necessario a passare una collezione di unità fra strumenti TALE |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare gli otto parametri | Non costituisce un formato scambiabile fra strumenti |
| Usare separatori riservati | Qualunque byte può comparire in un TALO |
| Affidarsi a un archivio dell'ambiente ospite | Sposta parsing e validazione fuori dal prodotto Seed |
| Intestazione compatta con lunghezze esplicite | Deterministica, verificabile e compatibile con TALO invariato |

## 5. Specifica / soluzione

TALP v1 usa byte little-endian e ha questa struttura:

| Offset | Dimensione | Campo | Vincolo v1 |
| ---: | ---: | --- | --- |
| 0 | 4 | magia | ASCII `TALP` |
| 4 | 1 | versione maggiore | `1` |
| 5 | 1 | versione minore | `0` |
| 6 | 1 | quantità oggetti | `4` |
| 7 | 1 | riservato | `0` |
| 8 | 16 | quattro lunghezze | `u32` little-endian, tutte non nulle |
| 24 | variabile | oggetti | quattro TALO contigui nelle lunghezze dichiarate |

La somma di intestazione e lunghezze deve coincidere esattamente con la
dimensione dichiarata del pacchetto: troncamenti e byte finali non consumati
sono errori. Gli oggetti possono comparire in qualunque ordine. Dopo
l'estrazione, il linker applica classificazione, unicità e normalizzazione di
PNT-0340 e produce gli stessi 20.480 byte pre-firma del grafo PNT-0339.

Qualunque errore produce il rifiuto senza risultato parziale.

## 6. Proprietà

### 6.1 Proprietà garantite

- Un solo ingresso binario delimita esattamente quattro TALO.
- Nessun byte del payload viene ignorato o interpretato come separatore.
- L'ordine dei record non modifica il Mach-O risultante.
- TALO v1 e Mach-O restano byte per byte invariati.
- Intestazioni, lunghezze e oggetti estranei sono rifiutati prima del risultato.

### 6.2 Proprietà non garantite

Non sono definiti quantità diverse da quattro, indici, nomi nel contenitore,
compressione, firme, percorsi di file, caricamento incrementale, grafi generali
o diagnostiche testuali pubbliche.

## 7. Verifica

1. Due ordini non topologici producono lo stesso Mach-O canonico.
2. Magia, versione, conteggio e byte riservato sono convalidati.
3. Lunghezze nulle o incoerenti, troncamenti e code extra sono rifiutati.
4. Duplicati e oggetti corrotti a pari dimensione sono rifiutati.
5. Il SeedBC attraversa la Seed VM e il Mach-O termina 42.
6. L'emissione strutturata coincide byte per byte con il golden SeedBC.

Collegamenti: prodotto ↔ `src/seed/taleld-pacchetto-oggetti.seed`; oracolo ↔
`strumenti/verifica-pacchetto-oggetti-tale.py`; VM ↔
`strumenti/prova-taleld-pacchetto-oggetti-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Lunghezze usate prima della validazione | Intestazione minima, campi non nulli e fine esatta sono verificati prima della copia |
| Payload ambiguo | Delimitazione esclusivamente tramite quattro `u32` |
| Nuovo contenitore scambiato per estensione TALO | Magia distinta `TALP`; ogni payload resta un TALO v1 completo |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALP v1 è additivo e non modifica gli ingressi precedenti. Una proposta
successiva può rendere parametrico il conteggio e aggiungere un indice di
identità, senza reinterpretare questa variante chiusa.

## 10. Profili

Profilo prodotto del pacchetto TALP v1; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti conteggio parametrico, indice dei moduli, limite complessivo,
streaming, diagnostiche e ordinamento topologico generale.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0013;
PNT-0339; PNT-0340; `docs/agentic/policy-evidenze.md`.
