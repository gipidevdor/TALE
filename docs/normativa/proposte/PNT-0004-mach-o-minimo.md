---
pnt: 0004
titolo: "Generazione Mach-O minima e punto d’ingresso"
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
  - 0002
  - 0003
---

# PNT-0004 — Generazione Mach-O minima e punto d’ingresso

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0004 |
| Titolo | Generazione Mach-O minima e punto d’ingresso |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003 |

## 2. Abstract

Questa proposta specifica la **generazione Mach-O a 64 bit minima** su macOS Apple Silicon, il **punto d’ingresso**, il **modello di terminazione** che restituisce il codice 42 e i doveri di **`taleld`** nel trasformare oggetti TALO (PNT-0002) in un eseguibile avviabile localmente. La scrittura di Mach-O è proprietaria; strumenti esterni restano ammessi solo come oracoli di ispezione. È documentata la necessità di **firma ad hoc** ove richiesta dal sistema ospite.

## 3. Motivazione

### 3.1 Problema

PNT-0001 (§33, §36, §50.21–22) richiede Mach-O generato dalla catena TALE e un primo eseguibile che restituisca 42, senza fissare header, load command, entry né il meccanismo di exit. Senza questa norma, `taleld` non ha criterio di conformità.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Mach-O è il formato **eseguibile** della piattaforma iniziale, distinto da TALO (formato **oggetto**). Appartiene al collegatore e alla specifica di piattaforma, non al linguaggio utente. La terminazione tramite chiamata di sistema evita di collegare `libSystem` nel traguardo minimo.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Blocca Fase 3–4. |
| Collegare `libSystem` e chiamare `exit`/`_exit` | Introduce dipendenze dinamiche e simboli esterni non necessari al minimo. |
| Usare `ld` di Xcode come collegatore principale | Viola PNT-0001 §27. |
| Restituire 42 solo in `X0` e `ret` verso dyld senza syscall | Comportamento di codice di uscita del processo non garantito / non portabile come specifica del traguardo. |
| LC_UNIXTHREAD al posto di LC_MAIN | Ancora usabile in casi legacy; su macOS moderni si preferisce **LC_MAIN** come percorso primario di questa PNT. |

## 5. Specifica / soluzione

### 5.1 Ambito

- Piattaforma: **macOS** su **Apple Silicon** (AArch64).
- File: eseguibile Mach-O **64-bit** (`MH_MAGIC_64`), tipo `MH_EXECUTE`.
- Produzione: esclusivamente da **`taleld`** a partire da uno o più oggetti **TALO v1** validi.
- Fuori ambito: dylib, bundle, fat/universal, bitcode, debug DWARF ricco, hardened runtime completo, notarizzazione.

### 5.2 Doveri di `taleld`

1. Leggere e **validare** ogni ingresso TALO (PNT-0002).
2. Verificare architettura AArch64 e coerenza del payload `CODICE` con PNT-0003 (multiplo di 4; opzionalmente decodifica).
3. Risolvere simboli; per il traguardo 42 è ammesso un **unico** modulo con simbolo globale di ingresso **`_inizio`**.
4. Posizionare il codice in un segmento/`__TEXT,__text` eseguibile.
5. Applicare rilocazioni TALO ammesse; se assenti, procedere.
6. Scrivere Mach-O minimo §5.3–5.5 in modo **deterministico**.
7. Produrre mappa di collegamento testuale opzionale ma stabile se richiesta da flag.
8. Non invocare compilatori/assemblatori/collegatori esterni.

### 5.3 Intestazione Mach-O 64-bit (minima)

Campi obbligatori (valori per la piattaforma iniziale):

| Campo | Valore normativo iniziale |
| --- | --- |
| `magic` | `MH_MAGIC_64` (`0xFEEDFACF`) |
| `cputype` | `CPU_TYPE_ARM64` |
| `cpusubtype` | `CPU_SUBTYPE_ARM64_ALL` (o subtype documentato equivalente accettato da macOS corrente) |
| `filetype` | `MH_EXECUTE` |
| `ncmds` / `sizeofcmds` | Coerenti con i load command emessi |
| `flags` | Insieme minimo documentato; evitare flag non necessari. Proposta iniziale: `MH_NOUNDEFS | MH_DYLDLINK | MH_PIE` se richiesti dal modello con dyld; se si adotta un modello senza dipendenze dinamiche, documentare i flag effettivamente usati e verificarli su macOS corrente. |

**Chiarimento di bozza:** il traguardo 42 **non** richiede simboli da dylib. Se il kernel/dyld richiedono comunque una struttura con `LC_MAIN` tipica degli eseguibili moderni, `taleld` emette il minimo accettato dal caricatore; eventuali `LC_LOAD_DYLINKER` / percorsi dyld vanno limitati allo stretto necessario e elencati nella mappa di collegamento.

### 5.4 Segmenti e sezioni minime

Layout logico richiesto:

1. **Segmento `__PAGEZERO`** — va_size non eseguibile/zero-fill tipico (protezione indirizzo 0); dimensione conforme alle prassi macOS AArch64 (documentare il valore scelto, tipicamente 4 GiB virtuali in eseguibili arm64 moderni, oppure il minimo verificato sul sistema di prova).
2. **Segmento `__TEXT`** — `r-x`, contiene almeno la sezione `__text` con il codice macchina proveniente da TALO.
3. Allineamento file/vm: multipli di pagina (16 KiB su Apple Silicon moderni, salvo diversa verifica documentata).

Padding di file = `0x00`. Ordine di scrittura dei comandi e delle sezioni fisso e documentato per determinismo.

### 5.5 Punto d’ingresso (`LC_MAIN`)

- Load command obbligatorio: **`LC_MAIN`**.
- `entryoff`: offset nel file (o come definito da Mach-O: offset relativo al file dell’entrypoint) che punta al **primo byte** della sequenza di ingresso nel `__TEXT,__text`.
- Per il programma campione, l’entrypoint coincide con l’inizio del payload di §5.5 di PNT-0003.
- `stacksize`: 0 (dimensione di default del sistema) salvo diversa necessità documentata.

Non si usa `LC_UNIXTHREAD` nel percorso primario. Una PNT successiva potrà ammetterlo come alternativa esplicita.

### 5.6 Modello di terminazione — codice 42

Il processo deve terminare con **stato di uscita 42** osservabile da shell (`echo $?` → 42) dopo esecuzione dell’eseguibile firmato ove richiesto.

Sequenza macchina (PNT-0003):

```text
movz X0,  #42     ; stato di uscita
movz X16, #1      ; numero syscall BSD exit
svc  #0x80
```

Normativa di piattaforma (bozza):

| Elemento | Valore |
| --- | --- |
| Convenzione | Chiamata di sistema BSD su AArch64 macOS |
| Registro numero syscall | `X16` |
| Numero | `1` (`SYS_exit`) |
| Argomento stato | `X0 = 42` |
| Istruzione di ingresso kernel | `svc #0x80` |

Se una versione futura di macOS invalidasse questi numeri, una PNT di aggiornamento piattaforma dovrà emendarli; finché i vettori di prova passano sul macOS di riferimento del progetto, la sequenza resta normativa.

**Vietato** nel traguardo minimo: affidarsi a `return` verso dyld, a `atexit`, o a librerie C non dichiarate.

### 5.7 Simboli

- Simbolo di ingresso del modulo oggetto: **`_inizio`** (globale, tipo funzione) in TALO.
- In Mach-O, `taleld` può:
  - non esportare tabella simboli dinamica (preferito per il minimo), oppure
  - emettere `LC_SYMTAB` minimale solo se utile alla diagnosi.
- Nessun simbolo indefinito ammesso nell’eseguibile finale del traguardo 42.

### 5.8 Firma del codice (ad hoc)

Su Apple Silicon, macOS tipicamente **rifiuta** l’esecuzione di binari non firmati.

Norma:

1. `taleld` (o uno strumento TALE dedicato successivo, es. estensione di `taleld`) deve produrre un binario **avviabile sull’host di sviluppo** del progetto.
2. Per lo sviluppo locale è ammessa e **documentata** la **firma ad hoc** (`codesign -s -` o equivalente API), implementata preferibilmente **dentro** la catena TALE quando praticabile; finché non esiste un firmatario TALE, è tollerato uno **stadio di sviluppo esplicito** che invoca `codesign` di sistema **solo** per la firma, non per collegare o assemblare — con registrazione nelle evidenze di build.
3. La catena principale di **assemblaggio e collegamento** resta senza `as`/`ld`/`clang`.
4. Nei profili critici futuri, la politica di firma sarà restringibile (PNT dedicate).

### 5.9 Determinismo

A parità di oggetti TALO in ingresso, opzioni e versione di `taleld`, l’output Mach-O (esclusi eventuali campi di firma non deterministici) deve essere byte-identico. Se la firma ad hoc introduce non-determinismo, il file **pre-firma** è l’artefatto deterministico normativo; la firma è uno stadio separato con evidenza distinta.

### 5.10 Strumenti esterni ammessi (solo ispezione)

Esempi: `otool`, `llvm-objdump`, `codesign -d`, `file`. Vietati come dipendenze di produzione di codice oggetto o di collegamento: `clang`, `as`, `ld`, `libtool`.

### 5.11 Diagnosi

- `TALE-E-MACHO-0001` oggetto TALO non valido in ingresso;
- `TALE-E-MACHO-0002` simbolo di ingresso assente o ambiguo;
- `TALE-E-MACHO-0003` rilocazione non supportata;
- `TALE-E-MACHO-0004` errore di scrittura/layout;
- `TALE-E-MACHO-0005` verifica post-emissione fallita (dimensioni, entryoff);
- `TALE-E-MACHO-0006` firma assente o fallita quando richiesta dall’host.

## 6. Proprietà

### 6.1 Proprietà garantite

- Percorso documentato da TALO → Mach-O AArch64 senza `ld` esterno.
- Entry point definito (`LC_MAIN`).
- Terminazione con stato 42 tramite sequenza PNT-0003 + syscall.
- Separazione chiaro oggetto (TALO) / eseguibile (Mach-O).

### 6.2 Proprietà non garantite

- Compatibilità con tutte le versioni passate/future di macOS senza aggiornamento normativo.
- Assenza totale di dyld nel caricamento (il caricatore di sistema può intervenire).
- Notarizzazione, Gatekeeper in contesti non di sviluppo, sandbox.
- Collegamento multi-modulo complesso oltre al caso minimo.

## 7. Verifica

1. Pipeline: sorgente assembly minimo → `taleas` → TALO → `taleld` → Mach-O → (firma ad hoc) → esecuzione → stato 42.
2. Ispezione: `otool -hv` / equivalente conferma `MH_EXECUTE`, ARM64, `LC_MAIN`.
3. Disassemblaggio del `__text`: deve coincidere con le tre word di PNT-0003 §5.5.
4. Determinismo del Mach-O pre-firma su due esecuzioni di `taleld`.
5. Corpus negativo: TALO senza simbolo di ingresso; codice non multiplo di 4; magia Mach-O corrotta in un validatore di lettura (quando esisterà).

## 8. Rischi e interazioni

- **Rischio piattaforma:** numeri syscall e requisiti di firma cambiano con macOS. Mitigazione: vettori di prova su host di riferimento; PNT di aggiornamento.
- **Interazione:** PNT-0002 (ingressi), PNT-0003 (bytes), PNT-0001 §33–36.
- **Rischio `__PAGEZERO` / allineamento 16k:** layout errato → crash al carico; richiede prove su hardware reale Apple Silicon.

## 9. Evoluzione e compatibilità

- Estensioni (dylib, `LC_DYLD_INFO`, unwind, debug) → PNT successive.
- Cambi incompatibili al layout emesso da `taleld` → versionamento dello strumento e note di migrazione.
- Il nome `_inizio` può essere rinominato da PNT dedicata senza cambiare la sequenza macchina.

## 10. Profili

- **TALE Generale / Deterministico:** applicabile.
- **TALE Autonomo:** coerente (niente lib TALE); resta dipendenza dal kernel macOS per l’esecuzione dell’eseguibile ospite.
- **TALE Safety / Alta Integrità:** richiederanno politiche di firma ed evidenze più strette (fuori ambito).

## 11. Decisioni chiuse (ex domande aperte)

1. Simbolo di ingresso: **`_inizio`** (non `_main`).
2. Load command minimi: quelli necessari a far caricare ed eseguire il traguardo 42 sul macOS Apple Silicon di riferimento; il set esatto resta documentato dall’implementazione conforme e dall’oracolo `strumenti/macho42-ref.py`, con eventuale PNT di raffinamento se dyld richiede campi aggiuntivi.
3. Firma ad hoc: **tollerata come stadio esterno esplicito** (`codesign`) fino a una PNT «firmatario»; non fa parte del collegamento.
4. `__PAGEZERO` vmsize normativa iniziale: **`0x100000000`**; allineamento pagina file/vm: **`0x4000`** (16 KiB), salvo emendamento PNT se l’host di riferimento diverge.

## 12. Riferimenti

- PNT-0001 §§27, 32, 33, 36, 48 (Fasi 3–4)
- PNT-0002 — Formato oggetto TALO minimo
- PNT-0003 — Sottoinsieme AArch64 minimo
- Apple Mach-O Runtime Architecture / header pubblici `<mach-o/loader.h>` (riferimento, non dipendenza di build del compilatore TALE)
- Documentazione `codesign` Apple (oracolo / stadio firma di sviluppo)
