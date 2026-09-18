# Formato seedbc v1 — bytecode Seed

Formato binario **versionato** che trasporta un programma Seed abbassato
(profilo exit42 e successivi). Artefatto di abbassamento documentato: i `.seed`
restano sorgente ufficiale; il seedbc è ciò che la VM macchina esegue
(Onda C; PNT-0005: nessun `taleas`/`taleld` in linguaggio ospite).

Questo file definisce il **contenitore** (magia, endianness, layout). Norma:
[PNT-0007](../proposte/PNT-0007-seed-vm.md). Il lessico degli opcode
(id → mnemonico) è in [`seedbc-opcode.yml`](seedbc-opcode.yml); la semantica di
esecuzione è in [`src/bootstrap/SPEC-seed-vm.md`](../../../src/bootstrap/SPEC-seed-vm.md).

## Identità

| Campo | Valore |
| --- | --- |
| Nome | **seedbc** (Seed ByteCode) |
| Estensione tipica | `.seedbc` / `.seedbc.bin` |
| Versione layout | **1** (`versione_formato`) |
| Endianness | **little-endian** per tutti i multi-byte |
| Piattaforma di esecuzione prevista | AArch64 / Mach-O (VM macchina) |

## Convenzioni generali

1. **Endianness:** ogni intero a 16/32/64 bit è serializzato little-endian.
2. **Allineamento:** l’intestazione inizia a offset 0; la sezione codice inizia a
   un offset multiplo di 8.
3. **Padding:** byte di riempimento = `0x00`.
4. **Determinismo:** a parità di contenuto logico, la serializzazione produce la
   stessa sequenza di byte.
5. **Validazione:** il lettore verifica magia, versione, ordine_byte,
   `dimensione_file ==` lunghezza reale, e che offset/lunghezze non escano dal
   file; altrimenti rifiuto (nessun comportamento indefinito).

## Struttura del file

```text
IntestazioneSeedbc   (32 byte)
[padding fino a offset_codice, se necessario]
SezioneCodice        (dimensione_codice byte)
```

Nella v1 non ci sono altre sezioni. Estensioni future richiedono
`versione_formato` maggiore o un campo riservato riproposto in PNT.

### IntestazioneSeedbc (32 byte)

| Offset | Dim. | Campo | Valore / significato |
| ---: | ---: | --- | --- |
| 0 | 4 | `magia` | Byte ASCII `S` `B` `C` `v` (`0x53 0x42 0x43 0x76`) |
| 4 | 2 | `versione_formato` | `1` |
| 6 | 2 | `ordine_byte` | `1` = little-endian (unico ammesso in v1) |
| 8 | 4 | `riservato0` | `0` |
| 12 | 4 | `offset_codice` | Offset assoluto della SezioneCodice (≥ 32; multiplo di 8) |
| 16 | 4 | `dimensione_codice` | Lunghezza della SezioneCodice in byte |
| 20 | 4 | `ingresso` | Offset **relativo** all’inizio della SezioneCodice del primo opcode da eseguire (`0 ≤ ingresso < dimensione_codice`, oppure `0` se `dimensione_codice = 0`) |
| 24 | 8 | `dimensione_file` | Dimensione totale del file in byte |

Vincoli:

- `magia` esatta `SBCv`;
- `versione_formato == 1`;
- `ordine_byte == 1`;
- `riservato0 == 0`;
- `offset_codice + dimensione_codice ≤ dimensione_file`;
- `dimensione_file` uguale alla lunghezza reale del file;
- i byte in `[32, offset_codice)` (se presenti) sono padding `0x00`.

### Magia (riferimento tipografico)

```text
Offset 0..3:  53 42 43 76   # 'S' 'B' 'C' 'v'
```

Esempio di intestazione minima (solo header, codice vuoto, file 32 byte) in hex
LE tipografico:

```text
53 42 43 76  01 00  01 00  00 00 00 00
20 00 00 00  00 00 00 00  00 00 00 00
20 00 00 00 00 00 00 00
```

Interpretazione: magia `SBCv`, versione 1, LE, `offset_codice = 32`,
`dimensione_codice = 0`, `ingresso = 0`, `dimensione_file = 32`.

## SezioneCodice

Sequenza di **istruzioni** concatenate, senza allineamento obbligatorio tra
opcode (stream a byte). Ogni istruzione inizia con un `opcode` a **8 bit**
(senza segno); gli operando immediati seguono subito dopo, little-endian, con
larghezza fissata dalla classe dell’opcode (vedi lessico in
`seedbc-opcode.yml`).

Il punto d’ingresso della VM è `offset_codice + ingresso`.

### Classi di operando (contenitore)

| Classe | Byte dopo `opcode` | Contenuto |
| --- | ---: | --- |
| `nessuno` | 0 | Solo `opcode` |
| `imm8` | 1 | Immediato 8 bit |
| `imm16` | 2 | Immediato 16 bit LE |
| `imm32` | 4 | Immediato 32 bit LE |
| `imm64` | 8 | Immediato 64 bit LE |
| `rel32` | 4 | Spiazzamento con segno a 32 bit LE, relativo al **byte successivo** all’operando (salto/call) |

La tabella id→mnemonico→classe è fuori da questo file (ownership lessico opcode).
Opcode sconosciuto o stream troncato a metà operando: rifiuto in verifica /
halt di errore in VM secondo SPEC.

## Diagnosi (contenitore)

Codici documentali per validatori (non runtime VM):

| Codice | Condizione |
| --- | --- |
| `TALE-E-SEEDBC-0001` | Magia non valida |
| `TALE-E-SEEDBC-0002` | `versione_formato` non supportata |
| `TALE-E-SEEDBC-0003` | `ordine_byte` ≠ 1 o `riservato0` ≠ 0 |
| `TALE-E-SEEDBC-0004` | `dimensione_file` o offset/lunghezze inconsistenti |
| `TALE-E-SEEDBC-0005` | `ingresso` fuori dalla SezioneCodice |
| `TALE-E-SEEDBC-0006` | Padding non nullo tra header e codice |

## Fuori ambito (v1 di questo documento)

- Semantica stack / `Elenco[Byte]` / halt (SPEC-vm / PNT Seed VM).
- Tabella completa degli opcode (`seedbc-opcode.yml`).
- Abbassamento `.seed` → seedbc e golden `taleas.seedbc` / `taleld.seedbc`
  (Fase C2).
- Interprete macchina / smoke e2e (Fase C3).

## Riferimenti

- PNT-0005 (strumenti in TALE), PNT-0006 (TALE-Seed)
- Vettori exit42: [`LEGGIMI.md`](LEGGIMI.md)
- TALO (stile intestazione analogo): PNT-0002
