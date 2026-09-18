---
pnt: 0013
titolo: "Primo compilatore TALE (talec) — perimetro Fase 6"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/33
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0003
  - 0004
  - 0005
  - 0006
  - 0012
---

# PNT-0013 — Primo compilatore TALE (talec) — perimetro Fase 6

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0013 |
| Titolo | Primo compilatore TALE (talec) — perimetro Fase 6 |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/33 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0006, PNT-0012 |
| Stato attuativo | Perimetro completo — F2b sbloccato (PNT-0016 Accettata); tracking [#39](https://github.com/gpicchiarelli/TALE/issues/39) |

## 2. Abstract

Questa proposta, **Accettata**, apre l’**Onda F**: perimetro normativo del primo
compilatore TALE (`talec`, PNT-0001 §48 Fase 6 e §36 strumenti), oltre
TALE-Seed. Fissa cosa deve fare `talec` al minimo, cosa riusa dalla catena
Seed/`taleas`/`taleld`, i criteri osservabili del primo traguardo (exit 42) e
il gate sul codice (§5.6). **Non** introduce grammatica completa né codice del
compilatore: il sottoinsieme F2 è in PNT figlia
([PNT-0016](PNT-0016-sottoinsieme-talec-f2.md), Accettata).

## 3. Motivazione

### 3.1 Problema

La toolchain attuale dimostra exit42 via Seed + lower + VM + assemblatore/
collegatore a profilo ristretto. Manca un quadro normativo per il salto a
**TALE oltre Seed**: senza di esso, ogni pezzo di `talec` rischia di inventare
canone o di chiudere §50 «di fatto».

### 3.2 Perché nel linguaggio o nella catena degli strumenti

`talec` è strumento ufficiale della catena (PNT-0005). La sua specifica di
perimetro appartiene alle PNT, non a README o a implementazioni ospite.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Iniziare `talec` in codice senza PNT | Viola processo (PNT-0000) e rischio di canone inventato |
| Aspettare chiusura completa §50 | Ritarda oltre ogni ragione il primo compilatore minimo |
| Compilatore ospite (C/LLVM) permanente | Vietato da PNT-0005 |
| Chiudere §50.15 / PNT-0011 in questa PNT | Fuori cammino exit42 / Fase 6 minima |
| Introdurre RI obbligatoria già in F2 | Complessità senza requisito osservabile per exit42 |
| Grammatica completa in questa sola PNT | Scope creep; §5.6.4 e PNT figlia |

## 5. Specifica / soluzione

### 5.1 Obiettivo Fase 6 (minimo)

`talec` deve, su un **sottoinsieme** di TALE specializzato in PNT figlia
Accettata (o revisione Accettata di questa):

1. analizzatore lessicale;
2. analizzatore morfologico (se distinto dal lessicale nel profilo scelto);
3. analizzatore sintattico LL(1) (PNT-0001 §49);
4. produzione **TALE-0** (forma intermedia unica per frase TALE);
5. verificatore dei tipi sul sottoinsieme;
6. generatore verso AArch64 / TALO riusando `taleas` e `taleld` (non
   reinventare Mach-O).

Catena attesa (concettuale):

```text
sorgente .tale → talec → (TALO / testo A64) → taleas → taleld → Mach-O
```

Bootstrap: `talec` si scrive prima in TALE-Seed o TALE (PNT-0005), non in C.

### 5.2 Prerequisiti di catena (non ridichiarati qui)

- Seed e lower prodotto (Onda E **chiusa** / PNT-0006…0012) operativi quanto
  basta a ospitare strumenti.
- PNT-0012 **Accettata**: emissione seedbc strutturata ufficiale via
  `abbassa*.seedbc`; golden C2 flattened restano regressione D.
- Assemblatore/collegatore oltre il solo profilo exit42 (lavoro incrementale
  su `taleas`/`taleld`, catalogo PNT-0003) — non bloccante per il solo
  traguardo F2 se il profilo exit42 basta.
- Emissione seedbc strutturata quando `talec` o i suoi precursori vivono come
  moduli Seed non flattenabili al solo exit42.

### 5.3 Cosa questa proposta **non** decide

Da trattare in PNT dedicate (senza chiudere §50 intero):

- lessico e grammatica TALE **oltre** PNT-0008/0009 → avvio in
  [PNT-0016](PNT-0016-sottoinsieme-talec-f2.md);
- forma concreta di TALE-0 (token, alberi, invarianti) → PNT-0016;
- sistema dei tipi oltre il minimo necessario al sottoinsieme F2;
- presenza di RI tra TALE-0 e AArch64 **oltre** F2 (in F2: §5.6.2);
- elenco completo dei codici di errore `TALE-E-TALEC-*` (solo prefisso in §5.6.5);
- politica di ottimizzazione sul profilo ISA completo di piattaforma
  ([PNT-0014](PNT-0014-ottimizzazione-isa-piattaforma.md), Bozza).

### 5.4 Onda F — metodo

| Passo | Contenuto | Gate |
| --- | --- | --- |
| F0 | Perimetro PNT-0013 + issue #33; guida `onda-f/LEGGIMI` | Nessun codice `talec` |
| F1 | Accettazione PNT-0013 (§5.6) | **Fatto** — questa Accettazione |
| F2a | PNT figlia sottoinsieme (0016) Accettata | Discussione dedicata |
| F2b | Attuazione `talec` → exit42 via catena esistente | §5.5 + §5.6.3 |
| F3 | Estensione sottoinsieme; prove; niente autocompilazione | Fase 7 resta aperta |

### 5.5 Criterio osservabile F2 (primo programma)

Il primo traguardo di `talec` è soddisfatto solo se, su Apple Silicon / macOS:

1. esiste un programma sorgente nel **sottoinsieme** dichiarato (PNT figlia
   Accettata);
2. `talec` emette artefatti consumabili da `taleas` e `taleld` (TALO / testo
   AArch64 nel profilo già dimostrato per exit42);
3. il Mach-O prodotto, eseguito, termina con **codice di uscita 42**;
4. le prove di regressione Seed esistenti restano verdi
   (`verifica-seed-lower`, `verifica-seed-lower-prodotto`, smoke C3 /
   `seed-run-*`) senza bump silenzioso dei golden C2 flattened.

Equivalenza funzionale al cammino Seed exit42; **non** richiede
autocompilazione né parità byte-identica con un golden Seed esistente.

### 5.6 Decisioni accettate

#### 5.6.1 Riuso catena

`talec` **non** reinventa Mach-O né un secondo assemblatore/collegatore: usa
`taleas` e `taleld` (PNT-0005, profilo sufficiente a exit42).

#### 5.6.2 RI in F2

Per F2, il cammino minimo è **TALE-0 → AArch64/TALO** senza RI obbligatoria.
Una RI resta opzione normativa successiva (§5.3), non requisito del primo
exit42 via `talec`.

#### 5.6.3 Gate sul codice

F0/F1 = solo norma. L’attuazione di `talec` sotto `src/` (o equivalenti
prodotto) richiede **entrambe**:

1. questa PNT **Accettata**;
2. una PNT figlia **Accettata** che fissa il sottoinsieme F2 sufficiente a §5.5
   (avvio: PNT-0016).

Fixture documentali e prove senza albero compilatore restano ammesse.

#### 5.6.4 Sottoinsieme e §50

Il sottoinsieme F2 è il minimo sufficiente a §5.5. Lessico/grammatica/tipi
oltre quel minimo, e ogni chiusura di punti §50, richiedono PNT dedicate.
Questa proposta **non** chiude §50 né PNT-0011.

#### 5.6.5 Diagnostica

Il prefisso `TALE-E-TALEC-*` è riservato alle diagnostiche di `talec`. L’elenco
dei codici e la semantica restano in PNT successiva o revisione Accettata.

#### 5.6.6 Linguaggio di implementazione

Il primo `talec` si implementa in **TALE-Seed** (emissione strutturata secondo
PNT-0012 quando serve) o in **TALE**, non in C/Zig/Rust (PNT-0005).

## 6. Proprietà

### 6.1 Proprietà garantite

- Perimetro Fase 6 e criterio F2 (§5.5) come canone di processo.
- `talec` resta strumento in TALE/Seed (PNT-0005), non toolchain ospite.
- §50 e PNT-0011 non sono chiusi da questa proposta.
- Gate codice (§5.6.3): niente `talec` prodotto senza sottoinsieme Accettato.

### 6.2 Proprietà non garantite

- Completezza del linguaggio utente.
- Autocompilazione (Fase 7).
- Prestazioni.
- Concorrenza (§50.15).
- Forma byte-identica rispetto ai golden Seed C2.
- Forma concreta di grammatica/TALE-0 (PNT-0016).

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] Indice e discussione aggiornati (#33)
- [x] Nessuna duplicazione di PNT-0001 (solo citazioni §36 / §48 / §49 / §50)
- [x] Prerequisiti E / 0012 esplicitati e non contraddetti (§5.2)
- [x] Piano F0–F3 coerente con PNT-0001 §48 (§5.4)
- [x] Criteri per il primo programma `talec` → exit42 documentati (§5.5–§5.6)
- [x] Consenso su §5.6 registrato (Accettazione formale; chiusura #33)

Conformità post-Accettazione: INDICE = Accettata; attuazione F2 solo con
§5.6.3 soddisfatto.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scope creep verso §50 intero | Elenco §5.3; decisioni §5.6.4; PNT-0016 |
| `talec` prima che `taleas` esca da exit42 | F2 usa il profilo già dimostrato; slice ISA separate |
| Confusione oracolo host vs prodotto | PNT-0005 / 0010 / 0012; CI onesta |
| Codice `talec` senza sottoinsieme | Gate §5.6.3 |

## 9. Piano di migrazione / adozione

1. **Fatto:** Accettazione perimetro (§5.6); #33 chiusa.
2. Raffinare e Accettare PNT-0016 (sottoinsieme F2) — [#38](https://github.com/gpicchiarelli/TALE/issues/38).
3. Solo allora attuazione `talec` in Seed/TALE verso §5.5.
4. Aggiornare `progetto-tale.md` / `onda-f/LEGGIMI` a ogni slice.

## 10. Riferimenti

- PNT-0001 §36, §48 Fase 6–7, §49, §50, §51
- PNT-0005, PNT-0006, PNT-0012 (Accettata), PNT-0014 (Bozza), PNT-0016 (Accettata)
- `docs/agentic/progetto-tale.md` §9 (mappa D→E→F)
- `src/bootstrap/onda-f/LEGGIMI.md`
- Issue Onda E: https://github.com/gpicchiarelli/TALE/issues/21
- Issue PNT-0012: https://github.com/gpicchiarelli/TALE/issues/24
- Issue PNT-0016: https://github.com/gpicchiarelli/TALE/issues/38

## 11. Questioni aperte

Nessuna sul perimetro. Specializzazioni grammatica/TALE-0/tipi: PNT-0016.
