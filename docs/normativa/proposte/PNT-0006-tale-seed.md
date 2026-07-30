---
pnt: 0006
titolo: "TALE-Seed — nucleo minimo per bootstrap"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Progetto TALE
discussione: https://github.com/gpicchiarelli/TALE/issues/5
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0003
  - 0004
  - 0005
---

# PNT-0006 — TALE-Seed — nucleo minimo per bootstrap

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0006 |
| Titolo | TALE-Seed — nucleo minimo per bootstrap |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/5 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005 |

## 2. Abstract

Questa proposta definisce **TALE-Seed**: il sottoinsieme minimo di italiano
tecnico normato e di semantica sufficiente a scrivere, dopo un nucleo in
codice macchina, gli strumenti ufficiali della catena (`taleas`, `taleld`, …)
in TALE, fino al traguardo Mach-O che restituisce 42 (PNT-0001 §35–36, PNT-0005).

## 3. Motivazione

### 3.1 Problema

PNT-0005 vieta una toolchain ospite permanente, ma non fissa la grammatica del
Seed. Senza Seed, non esiste percorso normativo da «hex documentato» a
`taleas.tale` / `taleld.tale`.

### 3.2 Perché nella catena

TALE-Seed è il primo linguaggio **del prodotto** (non un dialetto ospite).
Appartiene alla catena di bootstrap, non alle applicazioni utente complete.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Usare C/Zig/Rust come Seed di fatto | Viola PNT-0005. |
| Aspettare TALE completo (§49 intero) | Ritarda il traguardo 42 oltre ogni ragione. |
| Solo hex senza linguaggio | Non scala a `taleld`; non è autocompilabile. |

## 5. Specifica / soluzione

### 5.1 Ambito del Seed (prima versione)

Il Seed deve poter esprimere programmi che:

1. leggono e scrivono file come sequenze di byte;
2. manipolano interi senza segno a 8/16/32/64 bit little-endian;
3. eseguono cicli `mentre` / alternative `se` deterministici;
4. chiamano procedure con parametri e risultato espliciti;
5. producono gli artefatti golden di `docs/normativa/vettori/` (TALO, e in seguito Mach-O).

Fuori ambito Seed v1: concorrenza, GC, generici avanzati, I/O di rete, UI.

### 5.2 Sintassi Seed v1

Allineata a PNT-0001 §49 (punteggiatura normativa, niente `fine`, tipi
espliciti). Lessico Seed chiuso e **ridotto**; ogni parola fuori lessico è errore.

#### 5.2.1 Lessico Seed v1 (chiuso e congelato)

La tabella seguente è il lessico ufficiale di Seed v1. È **congelata**: non si
aggiungono né sostituiscono parole senza nuova PNT. Sinonimi vietati.

| Categoria | Parole ammesse |
| --- | --- |
| Strutturali | `procedura`, `sia`, `se`, `allora`, `altrimenti`, `mentre`, `ripeti`, `restituisce` |
| Tipi | `Naturale8`, `Naturale16`, `Naturale32`, `Naturale64`, `Byte`, `Elenco` |
| Operatori testuali | `uguale`, `diverso`, `minore`, `maggiore`, `più`, `meno`, `per`, `diviso` |
| Punteggiatura | `.` `;` `,` `:` `(` `)` `[` `]` |

Il lessico strutturale è **solo italiano**: niente prestiti (`routine`) né
frecce ASCII (`->`) in firma. Il tipo di risultato si annuncia con
`restituisce Tipo` subito dopo i parametri.

Sinonimi vietati (esempi): `routine` (prestito) e `funzione` per `procedura`;
`ritorna` per `restituisce`; `->` al posto di `restituisce` in firma;
`while` / `if` inglesi; ogni altro termine non presente nella tabella.

Forme minime:

```text
procedura Nome(parametro: Tipo) restituisce Tipo.
  corpo.
```

```text
sia nome: Tipo = espressione.
```

```text
se condizione; allora ramo; altrimenti ramo.
mentre condizione; ripeti corpo.
restituisce espressione.
```

Il punto `.` chiude il periodo. `;` separa proposizioni.

#### 5.2.2 Unica struttura composta Seed v1

In Seed v1 l’unica struttura composta ammessa è `Elenco[Byte]`.

- Tipi scalari: `Naturale8`, `Naturale16`, `Naturale32`, `Naturale64`, `Byte`.
- Sequenza di byte: solo `Elenco[Byte]` (lettura/scrittura file, buffer TALO/Mach-O).
- Vietate in Seed v1: altre forme `Elenco[T]` con `T ≠ Byte`, record/strutture
  nominate, mappe, stringhe tipizzate distinte da `Elenco[Byte]`.

### 5.3 Nucleo macchina precedente al Seed

Prima del Seed resta ammesso solo:

1. tabelle/hex documentati (catalogo A64, golden TALO) sotto
   `docs/normativa/vettori/` e `src/bootstrap/`;
2. superficie macchina pre-Seed **ristretta** alle tre capacità seguenti
   (nessun assemblatore generale oltre il sottoinsieme necessario a
   riprodurre i golden exit42 finché Seed non emette `taleas`):
   - **encode** del sottoinsieme AArch64 di [PNT-0003](PNT-0003-aarch64-minimo.md)
     (testo minimo tipo `exit42.a64.txt` → byte istruzione);
   - **writer TALO** v1 conforme a [PNT-0002](PNT-0002-talo-minimo.md);
   - **writer Mach-O** minimo conforme a [PNT-0004](PNT-0004-mach-o-minimo.md)
     (dopo il writer TALO; firma ad hoc come stadio separato per PNT-0004);
3. nessuno strumento ufficiale in C/Zig/Rust (PNT-0005).

Layout bootstrap nel repository:

| Percorso | Ruolo |
| --- | --- |
| `src/bootstrap/` | Manifesto, specifiche algoritmiche e copie/riferimenti del nucleo esadecimale |
| `docs/normativa/vettori/` | Golden autoritativi (canone) |
| `strumenti/` | Solo ispezione/verifica docs (non `taleas`/`taleld`) |

Gli script sotto `strumenti/` restano oracoli di prova (PNT-0005 §5.5).

### 5.4 Criterio di adeguatezza

TALE-Seed è adeguato quando esiste sorgente Seed che, compilata dal bootstrap
documentato, emette `exit42.talo.bin` byte-identico al golden e, via `taleld`
Seed/macchina, un Mach-O che termina con stato 42.

## 6. Proprietà

### 6.1 Garantite (se accettata)

- Percorso normativo verso strumenti in TALE senza toolchain C permanente.
- Lessico e tipi Seed chiusi e verificabili.
- Allineamento ai vettori golden già normative.
- Superficie macchina pre-Seed limitata a encode PNT-0003 + writer TALO + writer Mach-O.

### 6.2 Non garantite

- Completezza rispetto al TALE utente finale.
- Prestazioni del bootstrap.
- Grammatica definitiva di tutte le frasi TALE-0.

## 7. Verifica

1. Lessico Seed v1 = tabella §5.2.1 (congelata; nessun sinonimo).
2. Programma Seed «scrivi TALO exit42» → byte-identico a `exit42.talo.bin`.
3. Nessun `*.c`/`*.rs`/`*.zig` sotto `src/` come prodotto.
4. `make verifica-vettori` e `make exit42-ref` restano verdi sugli oracoli.
5. Nucleo macchina pre-Seed non espone API oltre encode PNT-0003, writer TALO,
   writer Mach-O.

## 8. Rischi e interazioni

- Rischio under/over-spec: Seed troppo piccolo non scrive `taleld`; troppo
  grande ritarda. Mitigazione: vertical slice TALO-first; `Elenco[Byte]` unica
  struttura composta.
- Interazione: PNT-0002–0005; catalogo `vettori/catalogo-a64-minimo.yml`.

## 9. Evoluzione

Seed è sostituito/assorbito dal TALE completo per fasi successive; questa PNT
resterà storica come contratto di bootstrap. Estensioni al lessico o a strutture
composte diverse da `Elenco[Byte]` richiedono nuova PNT.

## 10. Profili

Obbligatorio per lo sviluppo della toolchain; irrilevante per programmi utente
una volta che il TALE completo è disponibile.

## 11. Domande aperte

Nessuna. Decisioni fissate in questa accettazione:

| Domanda precedente | Decisione |
| --- | --- |
| Lessico italiano esatto Seed | Congelato in §5.2.1; sinonimi vietati |
| Struttura composta Seed v1 | Solo `Elenco[Byte]` (§5.2.2) |
| Superficie nucleo macchina pre-Seed | Solo encode PNT-0003 + writer TALO + writer Mach-O (§5.3); nessun assemblatore generale oltre il sottoinsieme exit42 finché Seed non emette `taleas` |

## 12. Riferimenti

- PNT-0001 §§35–36, §48, §49, §50
- PNT-0005 — strumenti in TALE
- PNT-0002, PNT-0003, PNT-0004 — TALO, AArch64, Mach-O minimi
- `docs/normativa/vettori/`
