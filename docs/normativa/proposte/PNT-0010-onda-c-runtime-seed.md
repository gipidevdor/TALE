---
pnt: 0010
titolo: "Onda C — runtime Seed (interprete host verificabile)"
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
  - 0005
  - 0006
---

# PNT-0010 — Onda C — runtime Seed (interprete host verificabile)

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0010 |
| Titolo | Onda C — runtime Seed (interprete host verificabile) |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0006 |

## 2. Abstract

Questa proposta chiude l’**Onda C** della roadmap di bootstrap: definisce il
meccanismo ammesso per **eseguire** i programmi TALE-Seed del profilo exit42
(`taleas.seed`, `taleld.seed`) finché non esiste abbassamento Seed→AArch64 /
compilatore Seed nativo. La strategia scelta è un **interprete Seed minimo
ispezionabile** sotto `strumenti/`, classificato come **oracolo/bootstrap di
verifica** (come `macho42-ref.py`), **non** come `taleas`/`taleld` ufficiali
(PNT-0005).

## 3. Motivazione

### 3.1 Problema

Onda B ha prodotto sorgenti Seed ufficiali e nuclei macchina documentati, ma
senza runtime i programmi `.seed` non girano: non si può dimostrare che
`TaleasExit42` / `Taleld` producano byte identici ai golden. Il marker
`.github/TOOLCHAIN_READY` resta vietato finché manca quella evidenza.

### 3.2 Perché nella catena

Il runtime Seed è passo obbligatorio del bootstrap (PNT-0001 §35, PNT-0005 §5.3,
PNT-0006 §5.4). Serve una scelta normativa unica, ispezionabile e ripetibile in
CI, che non reintroduca una toolchain ospite presentata come prodotto.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / esito |
| --- | --- |
| Abbassamento Seed→hex/A64 come unico percorso Onda C | Preferibile a regime; richiede più superficie macchina ora. Resta obiettivo successivo documentato (§9). |
| Reimplementare `taleas`/`taleld` in Python/C | Vietato da PNT-0005 §5.5. |
| Aspettare TALE completo | Ritarda il traguardo 42 senza evidenza Seed. |
| Interprete Seed host minimo (questa PNT) | **Scelta Onda C**: esegue le sorgenti ufficiali; non è il prodotto. |

## 5. Specifica / soluzione

### 5.1 Strategia Onda C (unica)

1. **Meccanismo:** interprete TALE-Seed v1 minimo, scritto in Python (stdlib),
   percorso repository: [`strumenti/seed-interprete.py`](../../../strumenti/seed-interprete.py)
   (implementazione) e nota operativa in
   [`src/bootstrap/onda-c/`](../../../src/bootstrap/onda-c/LEGGIMI.md).
2. **Ingresso:** file `.seed` in lessico PNT-0006 §5.2.1 (sottoinsieme sufficiente
   al profilo exit42 già presente in `src/seed/`).
3. **Profilo obbligatorio di verifica:**
   - eseguire `TaleasExit42()` da `taleas.seed` → confrontare con
     `docs/normativa/vettori/exit42.talo.bin`;
   - eseguire `Taleld(TaloCanone())` (o equivalente: `Taleld` sul TALO prodotto
     da `TaleasExit42`) da `taleld.seed` → confrontare con
     `docs/normativa/vettori/exit42.macho.pre.bin` quando il confronto è
     abilitato.
4. **Classificazione:** lo script è **oracolo/bootstrap verificabile**, analogo
   a `macho42-ref.py`. **Non** è `taleas`, **non** è `taleld`, **non** abilita
   `.github/TOOLCHAIN_READY` da solo.
5. **Prodotto ufficiale:** resta la sorgente Seed (e, a valle, TALE). L’interprete
   host non sostituisce gli strumenti della famiglia `tale*` in PNT-0005 §5.1.

### 5.2 Vincoli PNT-0005

| Ammesso | Vietato |
| --- | --- |
| Interprete sotto `strumenti/` che **esegue** `.seed` ufficiali | Reimplementare l’algoritmo di `taleas`/`taleld` in ospite e presentarlo come strumento |
| Confronto byte-identico ai golden | Dichiarare TOOLCHAIN_READY senza match bit-identico e senza prodotto TALE |
| Documentare il gap verso Seed→A64 nativo | Collocare l’interprete sotto `src/` come se fosse prodotto |

### 5.3 Target di verifica

- `make verifica-onda-c` (o nome equivalente nel Makefile) deve:
  1. caricare `src/seed/taleas.seed` e `src/seed/taleld.seed`;
  2. produrre TALO via Seed e fallire se ≠ golden TALO;
  3. produrre Mach-O pre-firma via Seed e fallire se ≠ golden pre-firma
     (quando il profilo taleld è incluso).
- CI può invocare il target come job di verifica (non come build prodotto).

### 5.4 Fuori ambito Onda C

- Firma ad hoc / esecuzione macOS dello stato 42 (post–Onda C, binario G).
- Grammatica LL(1) formale completa (PNT dedicate, es. PNT-0008).
- Abbassamento Seed→AArch64 esadecimale come sostituto dell’interprete (evolutivo).

## 6. Proprietà

### 6.1 Proprietà garantite

- Esiste un percorso documentato e ripetibile che esegue il profilo exit42 Seed.
- I byte emessi dall’esecuzione Seed sono confrontabili ai golden autoritativi.
- La distinzione oracolo ≠ strumento ufficiale resta esplicita in docs e
  intestazione dello script.

### 6.2 Proprietà non garantite

- Completezza dell’interprete oltre il sottoinsieme usato da `taleas.seed` /
  `taleld.seed` exit42.
- Prestazioni, sandboxing o assenza di dipendenza da Python host.
- Equivalenza formale con un futuro abbassamento Seed→A64.

## 7. Verifica

1. `make verifica-onda-c` esce 0 su workspace pulito con golden attuali.
2. Hash SHA-256 dei buffer prodotti = hash dei file golden corrispondenti.
3. `make docs-check` e `make verifica-seed` restano verdi.
4. Assenza di `.github/TOOLCHAIN_READY` finché non esiste prodotto TALE bit-identico
   riconosciuto dal processo di rilascio (oltre il solo oracolo).
5. Nessun `*.c`/`*.rs`/`*.zig` sotto `src/`/`prove/` introdotto da questa onda.

## 8. Rischi e interazioni

| Rischio / interazione | Nota |
| --- | --- |
| Tentazione di trattare l’interprete come `taleas` | Mitigata da §5.1–§5.2 e messaggi CLI espliciti. |
| Divergenza interprete vs futura grammatica PNT-0008 | L’interprete resta sottoinsieme; allineare in evoluzione. |
| PNT-0005 §5.5 | L’esecuzione di sorgente ufficiale ≠ reimplementazione dello strumento. |
| Parallelismo roadmap | Numerazione 0010: 0008/0009 riservate ad altre PNT Seed in corso. |

## 9. Evoluzione e compatibilità

- **Prossimo passo normativo/tecnico:** abbassamento Seed→hex/A64 ispezionabile
  (sostituisce o affianca l’interprete host come bootstrap macchina).
- **Deprecazione:** quando Seed gira su runtime/prodotto TALE, l’interprete host
  resta ammissibile solo come oracolo di regressione, non come passo di rilascio.
- **Compatibilità:** non modifica PNT-0002…0006 sul formato; precisa solo il
  runtime di Onda C.

## 10. Profili

Obbligatoria per lo sviluppo della toolchain in fase bootstrap; irrilevante per
programmi utente TALE a regime.

## 11. Domande aperte

Nessuna per la scelta di strategia Onda C. Restano aperti (fuori da questa PNT):

1. forma esatta dell’abbassamento Seed→A64;
2. quando promuovere TOOLCHAIN_READY dopo match bit-identico via prodotto TALE.

## 12. Riferimenti

- [PNT-0001](PNT-0001-documento-fondativo.md) §35–36
- [PNT-0005](PNT-0005-strumenti-in-tale.md) §5.3–§5.5
- [PNT-0006](PNT-0006-tale-seed.md) §5.4
- `src/seed/LEGGIMI.md`, `src/bootstrap/onda-c/LEGGIMI.md`
- `strumenti/macho42-ref.py` (precedente oracolo, non `taleld`)
