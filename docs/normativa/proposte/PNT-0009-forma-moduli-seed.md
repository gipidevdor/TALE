---
pnt: 0009
titolo: "Forma dei moduli TALE-Seed v1"
stato: Bozza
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
  - 0006
  - 0008
---

# PNT-0009 — Forma dei moduli TALE-Seed v1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0009 |
| Titolo | Forma dei moduli TALE-Seed v1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0006, PNT-0008 |

## 2. Abstract

Questa proposta definisce la **forma dei moduli** di TALE-Seed v1: un modulo è
un file `.seed` autocontenuto, senza parola strutturale di import/export nel
lessico congelato, con ordine fisso di dichiarazioni `routine` e punti
d’ingresso convenzionali per gli strumenti della catena. Chiude in bozza
PNT-0001 §50.7 («forma dei moduli») **limitata a Seed v1**, in coerenza con
PNT-0006, PNT-0008 (grammatica), `lessico-seed-v1.yml` e il layout
`src/seed/` + SPEC in `src/bootstrap/`. Stato **Bozza**: non è ancora canone.

> **Nota di allineamento lessicale (Gate 0):** il lessico Seed v1 ufficiale
> (PNT-0006 Accettata) usa `procedura` / `restituisce`, non `routine` / `->`.
> Questa bozza andrà allineata a quel lessico prima dell’Accettata, senza
> riaprire il canone di PNT-0006 né il body di PNT-0007.

## 3. Motivazione

### 3.1 Problema

PNT-0006 e i sorgenti sotto `src/seed/` trattano di fatto un file `.seed` come
unità di programma, ma nessuna PNT fissa: cos’è un modulo Seed; come si
relaziona a TALO «un modulo oggetto» (PNT-0002); se esistono import; quale
routine è il punto d’ingresso dello strumento. §50.7 resta aperta: senza norma,
Onda C e strumenti futuri possono inventare sistemi di moduli incompatibili o
aggiungere parole fuori lessico.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

La forma dei moduli Seed appartiene al **linguaggio di bootstrap** e alla
catena (`taleas`, `taleld`, …), non a una convenzione di build esterna. Fissa
il confine di compilazione/interpretazione di un’unità Seed e il contratto
verso i golden in `docs/normativa/vettori/`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Lascia §50.7 aperta; rischio di import ad hoc o dialetti. |
| Aggiungere `modulo` / `usa` / `esporta` al lessico | Viola il congelamento PNT-0006 §5.2.1. |
| Un solo file monolitico per tutta la catena | Impedisce separazione `taleas` / `taleld` già adottata in `src/seed/`. |
| Sistema di pacchetti multi-directory in Seed v1 | Sovra-specifica per il traguardo 42; rimandato. |
| Allineare subito al modello moduli del TALE completo | Il TALE completo non ha ancora PNT moduli; Seed deve restare minimo. |

## 5. Specifica / soluzione

### 5.1 Ambito e stato

1. Ambito: **TALE-Seed v1** (file `.seed` sotto il percorso di prodotto Seed).
2. Stato: **Bozza**.
3. Non introduce nuove parole nel lessico Seed.
4. Non modifica PNT-0007 né il corpo di altre PNT accettate.
5. Grammatica interna del file: [PNT-0008](PNT-0008-grammatica-ll1-seed.md).
6. Moduli oggetto TALO / Mach-O: restano PNT-0002 / PNT-0004; questa PNT
   riguarda solo moduli **sorgente** Seed.

### 5.2 Definizione di modulo Seed v1

1. Un **modulo Seed** è esattamente **un** file con estensione `.seed`,
   codificato UTF-8, la cui sintassi è un’`UnitàSeed` conforme a PNT-0008.
2. Non esiste dichiarazione testuale `modulo …` in Seed v1: il **nome del
   modulo** è il nome del file senza estensione (es. `taleas.seed` → modulo
   `taleas`), case-sensitive sul filesystem del repository.
3. Un modulo è **autocontenuto**: tutte le `routine` usate nel modulo sono
   dichiarate nello stesso file. Vietati in Seed v1: import, inclusione
   testuale di altri `.seed`, collegamento di simboli Seed tra file.
4. Documentazione satellite (es. `taleld.LEGGIMI.md`) **non** fa parte del
   modulo eseguibile.

### 5.3 Ordine e contenuto

```text
ModuloSeed ::= UnitàSeed    (* PNT-0008: zero o più DichiarazioneRoutine *)
```

1. Solo dichiarazioni `routine` a livello di modulo (nessun `sia` top-level).
2. L’ordine delle `routine` nel file è **significativo per la lettura umana**
   ma non impone ordine di collegamento: ogni chiamata è per nome nello stesso
   modulo; la risoluzione dei nomi è nell’ambito del modulo intero (visibilità
   di tutte le routine del file, anche se dichiarate dopo il chiamante).
3. Nomi di `routine` univoci nel modulo; duplicati → errore.
4. Commenti `#` ammessi ovunque il lexer PNT-0008 lo consente.

### 5.4 Punti d’ingresso degli strumenti (convenzione Seed v1)

Per il profilo del primo traguardo (Mach-O stato 42), i moduli ufficiali sotto
`src/seed/` espongono le seguenti routine di ingresso. I nomi sono
**identificatori** (non parole del lessico); restano fissati da questa PNT per
il profilo exit42.

| Modulo (file) | Routine di ingresso | Contratto (tipi Seed) | Allineamento SPEC / golden |
| --- | --- | --- | --- |
| `taleas.seed` | `Taleas` | `(Elenco[Byte]) -> Elenco[Byte]` | SPEC-assemblatore; uscita = TALO v1 o `[]` se rifiuto |
| `taleas.seed` | `TaleasExit42` | `() -> Elenco[Byte]` | Convenienza: ingresso = canone `exit42.a64.txt` |
| `taleld.seed` | `Taleld` | `(Elenco[Byte]) -> Elenco[Byte]` | SPEC-collegatore; uscita = Mach-O pre-firma o `[]` |

1. Un’implementazione Onda C (interprete o abbassamento) del profilo exit42
   deve poter invocare queste routine come punti d’ingresso del rispettivo
   modulo.
2. Routine ausiliarie nello stesso file sono private al modulo (nessun
   esportatore): non sono API pubblica della catena oltre a quanto sopra.
3. Corrispondenza con TALO: un modulo Seed **non** è un file TALO; il prodotto
   di `Taleas` è un **modulo oggetto** TALO v1 (PNT-0002: un file TALO = un
   modulo oggetto).

### 5.5 Percorso di prodotto

| Percorso | Ruolo |
| --- | --- |
| `src/seed/*.seed` | Moduli Seed ufficiali della catena (prodotto) |
| `src/bootstrap/` | Nucleo macchina / SPEC pre-Seed (non moduli Seed) |
| `docs/normativa/vettori/` | Golden autoritativi |
| `strumenti/` | Oracoli/verificatori host (non moduli Seed) |

Vietato collocare l’implementazione ufficiale Seed degli strumenti fuori da
`src/seed/` (coerenza PNT-0005).

### 5.6 Fuori ambito Seed v1

- Sistema di pacchetti, versionamento semver di moduli, namespace annidati.
- Parole `usa` / `esporta` / `modulo` (richiederebbero PNT sul lessico).
- Moduli utente TALE completi (§50.7 resto).
- Caricamento dinamico, plugin, riflessione.

## 6. Proprietà

### 6.1 Proprietà garantite

- Definizione unica di modulo Seed = un file `.seed` autocontenuto.
- Nessuna estensione lessicale richiesta.
- Punti d’ingresso nominati per `taleas` / `taleld` profilo exit42.
- Chiusura in bozza di §50.7 per Seed v1.

### 6.2 Proprietà non garantite

- Forma dei moduli del TALE completo.
- Visibilità cross-file o collegamento Seed multi-modulo.
- Esecuzione (Onda C) e firma Mach-O.
- Equivalenza automatica nome-file ↔ simbolo TALO `_inizio`.

## 7. Verifica

1. Esistenza di `src/seed/taleas.seed` e `src/seed/taleld.seed` con le routine
   di §5.4 (nomi e arità/tipi dichiarati).
2. Nessuna parola fuori lessico usata come import/export.
3. `make verifica-seed` verde (lessico); all’accettazione, conformità
   grammaticale PNT-0008.
4. Checklist: rifiutare un secondo file che «importa» nomi da `taleas.seed`
   senza duplicarne le routine; rifiutare `sia` a livello top-level.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Duplicazione di routine di supporto tra `taleas` e `taleld` | Accettata in v1 (autocontenimento); factoring solo con futura PNT import |
| Dipendenza da PNT-0008 ancora Bozza | `richiede: 0008`; accettare in ordine 0008 poi 0009 |
| Confusione modulo Seed vs modulo oggetto TALO | §5.4 punto 3 esplicita la distinzione |
| Pressione ad aggiungere `usa` | Nuova PNT su lessico; non questa |

## 9. Evoluzione e compatibilità

- Un sistema di import Seed richiederà PNT che aggiorni lessico (PNT-0006) e
  grammatica (PNT-0008) oltre a questa.
- I punti d’ingresso §5.4 sono stabili per il profilo exit42; altri strumenti
  (`talec`, …) avranno moduli e ingressi in PNT successive.
- Compatibilità: non rinominare `Taleas` / `Taleld` senza revisione di questa
  PNT e degli oracoli di verifica.

## 10. Profili

| Profilo | Applicabilità |
| --- | --- |
| Bootstrap Seed v1 / traguardo 42 | Obbligatoria (una volta Accettata) |
| TALE utente completo | Non applicabile |
| Multi-modulo oggetto TALO | PNT-0002; distinto da questa norma |

## 11. Domande aperte

1. Se, prima dell’Accettata, ammettere un’unica routine di ingresso aggiuntiva
   di «smoke test» per modulo oltre alla tabella §5.4.
2. Politica esatta sui nomi file non strumento (prove Seed future sotto altro
   albero): stesso schema modulo=file o percorso dedicato.

## 12. Riferimenti

- PNT-0001 §50.7, §51
- PNT-0002 (modulo oggetto TALO)
- PNT-0005, PNT-0006
- PNT-0008 — grammatica LL(1) Seed
- `docs/normativa/vettori/lessico-seed-v1.yml`
- `src/seed/LEGGIMI.md`, `src/bootstrap/SPEC-assemblatore.md`,
  `SPEC-collegatore.md`
