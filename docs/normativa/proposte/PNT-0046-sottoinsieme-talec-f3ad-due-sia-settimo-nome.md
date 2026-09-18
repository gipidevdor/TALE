---
pnt: 0046
titolo: "Sottoinsieme TALE F3ad — settimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/69
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0013
  - 0016
  - 0017
  - 0018
  - 0019
  - 0020
  - 0021
  - 0022
  - 0023
  - 0024
  - 0025
  - 0026
  - 0027
  - 0028
  - 0029
  - 0030
  - 0031
  - 0032
  - 0033
  - 0034
  - 0035
  - 0036
  - 0037
  - 0038
  - 0039
  - 0040
  - 0041
  - 0042
  - 0043
  - 0044
  - 0045
---

# PNT-0046 — Sottoinsieme TALE F3ad — settimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0046 |
| Titolo | Sottoinsieme TALE F3ad — settimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/69 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0045 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ad-codice: `talec.seed` settimo nome su due binding; oracolo `verifica-f3ad-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ac ([PNT-0045](PNT-0045-sottoinsieme-talec-f3ac-settimo-nome.md))
sul path a **due** binding (F3z): il **settimo** operando può essere un
`Identificatore` coincidente con uno dei due nomi bound, oltre che un
`LetteraleIntero`. Nessun ottavo operando.

## 3. Motivazione

### 3.1 Problema

F3ac ammette il settimo nome solo con un binding. Con due `sia` (F3z) manca lo
stesso passo sulla coda a sette.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3abDopoSestoOp` con `has_bind=2`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Settimo nome su tre binding | Scope; F3ae+ |
| Catena a otto | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ad)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ad (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ac restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ad

Come F3z + F3ac.

### 5.3 Grammatica LL(1) F3ad

```text
ModuloF3ad ::= { Scarto } Binding Binding { Scarto } PeriodoCatena7 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena7 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando7 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando7 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding; nomi distinti; `Operando7` nome ∈
{nome₁, nome₂} oppure letterale; niente ottavo.

### 5.4 Forma TALE-0 F3ad

Come PNT-0042 / PNT-0045, con settimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3ad

[`docs/normativa/vettori/exit42-due-sia-catena7-nome.tale.txt`](../vettori/exit42-due-sia-catena7-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 36 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ad-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0045. SEMANTICA-002 se settimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ad in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ad-0 | Bozza + [#69](https://github.com/gpicchiarelli/TALE/issues/69) | **Fatto** |
| F3ad-1 | Vettori + `verifica-f3ad-tale` | **Fatto** |
| F3ad-norma | Accettazione PNT-0046 | **Chiuso** — Accettata |
| F3ad-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; settimo operando nome|letterale.
2. Path canone: `exit42-due-sia-catena7-nome.tale.txt`.
3. Tre binding e otto+: fuori F3ad.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3z+F3ac.
- F2…F3ac restano ammessi.

### 6.2 Proprietà non garantite

- Settimo nome su N=3; parentesi; otto+; parità C2.
  (tre binding: [PNT-0047](PNT-0047-sottoinsieme-talec-f3ae-tre-sia-settimo-nome.md))

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ad-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #69

Conformità: INDICE = Accettata; F3ad-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3abDopoSestoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ac restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ad. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0045](PNT-0045-sottoinsieme-talec-f3ac-settimo-nome.md),
  [PNT-0042](PNT-0042-sottoinsieme-talec-f3z-due-sia-sesto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/69
