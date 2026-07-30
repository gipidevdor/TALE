---
pnt: 0013
titolo: "Primo compilatore TALE (talec) — perimetro Fase 6"
stato: Bozza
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
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/33 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0006, PNT-0012 |

## 2. Abstract

Questa proposta apre l’**Onda F**: perimetro normativo del primo compilatore
TALE (`talec`, PNT-0001 §48 Fase 6 e §36 strumenti), oltre TALE-Seed. Fissa cosa
deve fare `talec` al minimo, cosa riusa dalla catena Seed/`taleas`/`taleld`, e
cosa resta esplicitamente aperto (§50). **Non** introduce ancora grammatica o
codice del compilatore.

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

## 5. Specifica / soluzione

### 5.1 Obiettivo Fase 6 (minimo)

`talec` deve, su un **sottoinsieme** di TALE ancora da specializzare in PNT
successive o in revisioni Accettate di questa:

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

- Seed e lower prodotto (Onda E / PNT-0006…0012) operativi quanto basta a
  ospitare strumenti.
- Assemblatore/collegatore oltre il solo profilo exit42 (lavoro incrementale
  su `taleas`/`taleld`, catalogo PNT-0003).
- Emissione seedbc strutturata (PNT-0012) quando `talec` o i suoi precursori
  vivono come moduli Seed non flattenabili al solo exit42.

### 5.3 Cosa questa Bozza **non** decide ancora

Da trattare in PNT dedicate o revisioni successive (senza chiudere §50 intero):

- lessico e grammatica TALE **oltre** PNT-0008/0009;
- forma concreta di TALE-0 (token, alberi, invarianti);
- sistema dei tipi oltre il minimo Seed;
- presenza o assenza di RI tra TALE-0 e AArch64;
- profilo di errore e diagnostica `TALE-E-TALEC-*`.

### 5.4 Onda F — metodo

| Passo | Contenuto |
| --- | --- |
| F0 | Questa PNT Bozza + issue #33; aggiornamento mappa onde |
| F1 | PNT (o sezioni Accettate) su grammatica/TALE-0 minimi |
| F2 | Primo `talec` che emette programma ≡ exit42 via catena esistente |
| F3 | Estensione sottoinsieme; prove; niente autocompilazione (Fase 7) |

## 6. Proprietà

### 6.1 Proprietà garantite

- Separazione Bozza ≠ Accettata: nessun canone di grammatica TALE completo da
  questa sola Bozza.
- `talec` resta strumento in TALE/Seed (PNT-0005), non toolchain ospite.
- §50 e PNT-0011 non sono chiusi da questa proposta.

### 6.2 Proprietà non garantite

- Completezza del linguaggio utente.
- Autocompilazione (Fase 7).
- Prestazioni.
- Concorrenza (§50.15).

## 7. Verifica

Checklist prima di Accettazione (futura):

- [ ] Indice e discussione aggiornati
- [ ] Nessuna duplicazione di PNT-0001
- [ ] Prerequisiti E / 0012 esplicitati e non contraddetti
- [ ] Piano F0–F3 coerente con PNT-0001 §48
- [ ] Criteri per il primo programma `talec` → exit42 documentati

In Bozza: conformità = presenza del file + riga INDICE + issue aperta.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scope creep verso §50 intero | Elenco §5.3; PNT dedicate |
| `talec` prima che `taleas` esca da exit42 | Slice strumenti oltre 42; F2 dipende |
| Confusione oracolo host vs prodotto | PNT-0005 / 0010; CI onesta |

## 9. Piano di migrazione / adozione

1. Discussione #33; eventuale passaggio a In discussione.
2. Nessun codice `talec` finché non Accettata almeno la porzione di perimetro
   necessaria a F2 (o PNT figlie Accettate).
3. Aggiornare `docs/agentic/progetto-tale.md` / coordinamento onde: Onda F
   aperta in norma.

## 10. Riferimenti

- PNT-0001 §36, §48 Fase 6–7, §49, §50, §51
- PNT-0005, PNT-0006, PNT-0012 (Bozza)
- `docs/agentic/progetto-tale.md` §9 (mappa D→E→F)
- Issue Onda E: https://github.com/gpicchiarelli/TALE/issues/21
