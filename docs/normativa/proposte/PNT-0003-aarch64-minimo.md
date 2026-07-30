---
pnt: 0003
titolo: "Sottoinsieme AArch64 minimo"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Progetto TALE
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
---

# PNT-0003 — Sottoinsieme AArch64 minimo

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0003 |
| Titolo | Sottoinsieme AArch64 minimo |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001 |

## 2. Abstract

Questa proposta definisce il **sottoinsieme AArch64 minimo** e il relativo **catalogo dichiarativo** sufficienti a generare, validare e disassemblare il programma che termina restituendo il codice 42 su Apple Silicon / macOS. Il catalogo è la fonte unica da cui derivare codificatore, decodificatore, assemblatore, disassemblatore e prove di round-trip, senza dipendere da assemblatori esterni nella catena principale.

## 3. Motivazione

### 3.1 Problema

PNT-0001 (§28, §36, §48 Fase 1) impone emissione diretta di codice macchina e un catalogo dichiarativo dell’architettura, ma non elenca le istruzioni del primo traguardo. Senza un sottoinsieme chiuso, `taleas` e il backend rischiano encoding inconsistenti o dipendenza da LLVM/Clang come oracolo nascosto.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

La parte terminale AArch64 è parte della catena proprietaria TALE. Appartiene agli strumenti (`taleas`, `talec`, `taledis`, validatori), non al linguaggio utente. Il sottoinsieme minimo sblocca Fasi 1–4 senza impegnare l’ABI completa né le estensioni SIMD.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Blocca codifica/decodifica verificabile. |
| Emulare tramite assemblatore esterno (as/clang) | Viola PNT-0001 §27 per la catena principale. |
| Catalogare l’intero AArch64 subito | Eccessivo; ritarda il traguardo 42. |
| Solo `ret` senza uscita di processo | Non soddisfa «termina restituendo 42» su macOS (serve terminazione di processo, vedi PNT-0004). |

## 5. Specifica / soluzione

### 5.1 Ambito della macchina

- Architettura: **AArch64** (stato di esecuzione a 64 bit).
- Ordine dei byte delle istruzioni in memoria: **little-endian**.
- Estensioni: **nessuna** oltre al base A64 necessario alle forme sotto; niente SVE, SME, Neon obbligatori in questo sottoinsieme.
- Livello di privilegio assunto per il programma utente: EL0 su macOS.

### 5.2 Catalogo dichiarativo (fonte unica)

Deve esistere un catalogo machine-readable (formato definitivo in PNT successiva; in bozza si ammette YAML o tabella normativa equivalente) con, per ogni forma istruzione:

| Campo catalogo | Contenuto |
| --- | --- |
| `id` | Identificatore stabile (es. `MOVZ_64`) |
| `mnemonico` | Forma assembly TALE/assemblatore |
| `mask` | Maschera a 32 bit dei bit fissi |
| `value` | Valore dei bit fissi |
| `campi` | Elenco di campi (`nome`, `lsb`, `larghezza`, vincoli) |
| `registri` | Registri ammessi / vietati |
| `effetti_registri` | Destinazioni scritte |
| `effetti_memoria` | Nessuno per questo sottoinsieme |
| `contrassegni` | Nessuna modifica NZCV in questo sottoinsieme |
| `privilegio` | `EL0` |
| `note` | Vincoli aggiuntivi |

**Regola:** ogni byte di codice prodotto dalla catena TALE per il sottoinsieme minimo deve corrispondere a una sola forma del catalogo. Codificatore e decodificatore sono derivati dallo stesso catalogo; divergenze sono difetti.

### 5.3 Registri ammessi (minimo)

| Registro | Uso nel traguardo 42 |
| --- | --- |
| `X0` / `W0` | Argomento / codice di uscita |
| `X16` / `W16` | Numero di chiamata di sistema (convenzione Apple) |
| `X30` (`LR`) | Collegamento; implicito in `RET` |
| `XZR` / `WZR` | Solo se una forma del catalogo lo consente esplicitamente |

Altri registri generali `X1`–`X15`, `X17`–`X28`, `FP`/`X29`, `SP` possono essere **dichiarati** nel catalogo per estensioni immediate successive, ma **non sono richiesti** dal programma minimo «exit 42».

### 5.4 Forme istruzione obbligatorie

Tutte le istruzioni sono a **32 bit**. Encoding riportati come word little-endian in memoria.

#### 5.4.1 `MOVZ` (move wide with zero) — 64 bit

- Mnemonico assembly minimo: `movz Xd, #imm16` oppure `movz Xd, #imm16, lsl #shift` con `shift ∈ {0,16,32,48}`.
- Semantica: `Xd := ZeroExtend(imm16) << shift`.
- Encoding (sf=1):

```text
31    29 28  23 22 21  5 4  0
1 10 100101 hw  imm16   Rd
```

- Bit fissi tipici: `mask = 0xFF800000`, forma base `0xD2800000` con campi `hw` (bits 22–21), `imm16` (20–5), `Rd` (4–0).
- Per il valore 42 in `X0` con shift 0:  
  `movz X0, #42` → word `0xD2800540`.

#### 5.4.2 `MOVK` (move wide with keep) — 64 bit

- Mnemonico: `movk Xd, #imm16` / `movk Xd, #imm16, lsl #shift`.
- Semantica: aggiorna solo la finestra di 16 bit indicata da `hw`, preservando gli altri bit di `Xd`.
- Forma base: `0xF2800000` (sf=1), stessi campi `hw`, `imm16`, `Rd`.
- **Non obbligatoria** per caricare la costante 42 (basta `MOVZ`); obbligatoria nel catalogo minimo se si vogliono immediates a 32/64 bit senza caricare da memoria. Per il solo traguardo 42 può restare nel catalogo come forma supportata ma non usata dal programma campione.

#### 5.4.3 `SVC` (supervisor call)

- Mnemonico: `svc #imm16`.
- Encoding:

```text
31          5 4  0
1101 0100 000 imm16 00001
```

- Forma: `0xD4000001 | (imm16 << 5)`.
- Per le chiamate BSD su macOS AArch64 si usa tipicamente `svc #0x80`:  
  word `0xD4001001`.
- Il numero di syscall **non** è nell’immediato di `SVC`: sta in `X16` (PNT-0004).

#### 5.4.4 `RET`

- Mnemonico: `ret` (equivalente a `ret X30`).
- Encoding fisso del caso `Xn = 30`: word `0xD65F03C0`.
- Forma generale `ret Xn`: `0xD65F0000 | (Xn << 5)` con `Xn` in 0..30.
- Per il traguardo 42 su macOS tramite **syscall di uscita**, `RET` non è necessario nel percorso felice; resta nel catalogo per moduli che restituiscono a un chiamante e per prove di round-trip.

### 5.5 Programma campione normativo (exit 42)

Sequenza minima di istruzioni (ordine di esecuzione):

```text
movz X0,  #42          ; codice di uscita
movz X16, #1           ; SYS_exit (BSD) su macOS
svc  #0x80             ; ingresso al kernel
```

Encoding little-endian delle tre word:

| # | Mnemonico | Word (hex) |
| ---: | --- | --- |
| 0 | `movz X0, #42` | `D2800540` |
| 1 | `movz X16, #1` | `D2800030` |
| 2 | `svc #0x80` | `D4001001` |

Payload `CODICE` TALO (PNT-0002): 12 byte  
`40 05 80 D2  30 00 80 D2  01 10 00 D4` (ordine dei byte in memoria).

Il collegamento al processo e la validità di `SYS_exit = 1` sono normati in **PNT-0004**.

### 5.6 Assemblatore testuale minimo

L’assemblatore (`taleas`) deve accettare almeno le forme:

```text
movz Xn, #imm
movz Xn, #imm, lsl #k    ; k in {0,16,32,48}
movk Xn, #imm
movk Xn, #imm, lsl #k
svc  #imm
ret
ret  Xn
```

Alias `mov Xn, #imm` **solo** se univocamente abbassabile a una sequenza di `MOVZ`/`MOVK` documentata nel catalogo; altrimenti vietato (esplicitezza).

Commenti, etichette e direttive di sezione: fuori da questa PNT salvo quanto richiesto da PNT-0002 per emettere simboli.

### 5.7 Decodifica e disassemblaggio

- Il decodificatore applica le maschere del catalogo in ordine deterministico documentato (prima match vince; il catalogo non deve ammettere ambiguità).
- Ogni word che non corrisponde a nessuna forma è **errore** (`TALE-E-A64-0001`), non «dato».
- Il disassemblatore emette il mnemonico canonico del catalogo (non sinonimi).

### 5.8 Diagnosi

- `TALE-E-A64-0001` istruzione non riconosciuta nel sottoinsieme;
- `TALE-E-A64-0002` campo fuori dai vincoli (es. `hw` illegale, registro vietato);
- `TALE-E-A64-0003` immediato non rappresentabile nella forma scelta;
- `TALE-E-A64-0004` divergenza encode→decode→encode (round-trip fallito).

## 6. Proprietà

### 6.1 Proprietà garantite

- Insieme chiuso di forme sufficiente al traguardo 42.
- Encoding univoco per ciascuna forma ammessa.
- Round-trip encode↔decode obbligatorio sul sottoinsieme.
- Indipendenza da assemblatori esterni nella catena principale.

### 6.2 Proprietà non garantite

- Completezza AArch64; Neon/SVE; atomiche; barre di memoria; eccezioni FP.
- ABI completa Apple (parametri oltre `X0`/`X16`, stack frame, TOC).
- Correttezza rispetto a revisioni future dell’architettura ARM non riflesse nel catalogo.
- Tempo di esecuzione o WCET.

## 7. Verifica

1. Tabella di prove: per ogni forma del catalogo, almeno un vettore `(campi → word)` e `(word → campi)`.
2. Round-trip: `encode(decode(w)) = w` e `decode(encode(c)) = c` per tutti i vettori del sottoinsieme.
3. Il programma campione §5.5 deve assemblarsi agli stessi 12 byte.
4. Confronto opzionale con disassemblatore esterno **solo** come oracolo (§27 PNT-0001), mai come dipendenza di build.
5. Nessuna forma del catalogo con maschere sovrapposte ambigue.

## 8. Rischi e interazioni

- **Rischio:** numeri di syscall o `svc #imm` legati a macOS. Mitigazione: semantica di processo in PNT-0004; questa PNT fissa solo l’encoding.
- **Interazione:** payload `CODICE` di PNT-0002; ingresso e terminazione in PNT-0004.
- **Rischio catalogo testuale vs generato:** finché non esiste il generatore, la tabella normativa di questa PNT è autoritativa; eventuali file machine-readable devono coincidere.

## 9. Evoluzione e compatibilità

- Estensioni = nuove voci di catalogo o nuova PNT; non modificare silenziosamente encoding esistenti.
- `id` delle forme sono stabili una volta Accettata la PNT.
- Forme deprecate restano decodificabili se già emesse; l’assemblatore può rifiutarle nei profili più stretti.

## 10. Profili

Profili di PNT-0001 §24 non ancora dettagliati. Ipotesi:

- **TALE Autonomo / Generale / Deterministico:** questo sottoinsieme è il nucleo obbligatorio della parte terminale iniziale.
- Profili che limitano chiamate di sistema: possono vietare `SVC` a livello di linguaggio/profilo, ma il catalogo della macchina resta disponibile agli strumenti di sistema.

## 11. Decisioni chiuse (ex domande aperte)

1. Formato file del catalogo: **YAML dichiarativo** come formato di lavoro iniziale; una PNT dedicata potrà introdurre un formato binario equivalente bit-a-bit.
2. `MOVN` / `ORR` immediate: **fuori** dal minimo del traguardo 42; restano ammissibili in PNT successive.
3. Alias `mov`: **vietato** nell’assemblatore minimo finché una PNT di zucchero controllato non lo definisce in modo univoco.

## 12. Riferimenti

- PNT-0001 §§19, 27, 28, 36, 48 (Fasi 1–4)
- PNT-0002 — TALO minimo (sezione `CODICE`)
- PNT-0004 — Mach-O minimo (SYS_exit, entry)
- ARM Architecture Reference Manual (A-profile), istruzioni `MOVZ`, `MOVK`, `SVC`, `RET`
- Convenzione chiamate di sistema Apple AArch64 (oracolo di ispezione, non dipendenza di build)
