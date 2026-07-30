---
pnt: 0006
titolo: "TALE-Seed — nucleo minimo per bootstrap"
stato: In discussione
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
| Stato | In discussione |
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
4. chiamano routine con parametri e risultato espliciti;
5. producono gli artefatti golden di `docs/normativa/vettori/` (TALO, e in seguito Mach-O).

Fuori ambito Seed v1: concorrenza, GC, generici avanzati, I/O di rete, UI.

### 5.2 Sintassi (bozza operativa)

Allineata a PNT-0001 §49 (punteggiatura normativa, niente `fine`, tipi
espliciti). Lessico Seed chiuso e **ridotto**; ogni parola fuori lessico è errore.

#### 5.2.1 Lessico Seed v0 (chiuso)

| Categoria | Parole ammesse |
| --- | --- |
| Strutturali | `routine`, `sia`, `se`, `allora`, `altrimenti`, `mentre`, `ripeti`, `restituisce` |
| Tipi | `Naturale8`, `Naturale16`, `Naturale32`, `Naturale64`, `Byte`, `Elenco` |
| Operatori testuali | `uguale`, `diverso`, `minore`, `maggiore`, `più`, `meno`, `per`, `diviso` |
| Punteggiatura | `.` `;` `,` `:` `(` `)` `[` `]` |

Sinonimi vietati (esempi): `ritorna` per `restituisce`; `funzione` per `routine`;
`while` / `if` inglesi.

Forme minime:

```text
routine Nome(parametro: Tipo) -> Tipo.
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
### 5.3 Nucleo macchina precedente al Seed

Prima del Seed resta ammesso solo:

1. tabelle/hex documentati (catalogo A64, golden TALO) sotto
   `docs/normativa/vettori/` e `src/bootstrap/`;
2. un **assemblatore minimo in codice macchina** (quando esisterà) che legge
   testo tipo `exit42.a64.txt` e scrive TALO v1;
3. nessuno strumento ufficiale in C/Zig/Rust.

Layout bootstrap nel repository:

| Percorso | Ruolo |
| --- | --- |
| `src/bootstrap/` | Manifesto e copie/riferimenti del nucleo esadecimale |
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

### 6.2 Non garantite

- Completezza rispetto al TALE utente finale.
- Prestazioni del bootstrap.
- Grammatica definitiva di tutte le frasi TALE-0.

## 7. Verifica

1. Documentare lessico Seed in tabella machine-readable.
2. Programma Seed «scrivi TALO exit42» → byte-identico a `exit42.talo.bin`.
3. Nessun `*.c`/`*.rs`/`*.zig` sotto `src/` come prodotto.
4. `make verifica-vettori` e `make exit42-ref` restano verdi sugli oracoli.

## 8. Rischi e interazioni

- Rischio under/over-spec: Seed troppo piccolo non scrive `taleld`; troppo
  grande ritarda. Mitigazione: vertical slice TALO-first.
- Interazione: PNT-0002–0005; catalogo `vettori/catalogo-a64-minimo.yml`.

## 9. Evoluzione

Seed è sostituito/assorbito dal TALE completo per fasi successive; questa PNT
resterà storica come contratto di bootstrap.

## 10. Profili

Obbligatorio per lo sviluppo della toolchain; irrilevante per programmi utente
una volta che il TALE completo è disponibile.

## 11. Domande aperte

1. Lessico italiano esatto delle parole chiave Seed (sinonimi vietati).
2. Se `Elenco[Byte]` sia l’unica struttura composta del Seed v1.
3. Quante routine del nucleo macchina restano fuori dal Seed prima di
   riscrivere l’assemblatore in Seed.

## 12. Riferimenti

- PNT-0001 §§35–36, §48, §49, §50
- PNT-0005 — strumenti in TALE
- `docs/normativa/vettori/`
