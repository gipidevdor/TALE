---
pnt: 0039
titolo: "Sottoinsieme TALE F3w — quinto operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/62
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
---

# PNT-0039 — Sottoinsieme TALE F3w — quinto operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0039 |
| Titolo | Sottoinsieme TALE F3w — quinto operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/62 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0038 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3w-codice: `talec.seed` quinto nome su due binding; oracolo `verifica-f3w-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3v ([PNT-0038](PNT-0038-sottoinsieme-talec-f3v-quinto-nome.md))
sul path a **due** binding (F3t): il **quinto** operando di una catena può
essere un `Identificatore` coincidente con uno dei due nomi bound, oltre che
un `LetteraleIntero`. Il sesto resta solo letterale. Gate: Accettazione prima
di toccare `talec.seed`.

## 3. Motivazione

### 3.1 Problema

F3v ammette il quinto nome solo con un binding. Con due `sia` (F3t) manca lo
stesso collegamento in coda a cinque.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quinto nome su tre binding | Scope; [PNT-0040](PNT-0040-sottoinsieme-talec-f3x-tre-sia-quinto-nome.md) F3x |
| Sesto nome | Oltre F3w minimo |
| Catena a sette | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3w)

1. programma nel sottoinsieme F3w (§5.2–§5.6);
2. `talec` → **42**;
3. F2…F3v restano ammessi;
4. nessun bump C2 silenzioso.

### 5.2 Lessico F3w

Come F3t + F3q / F3v.

### 5.3 Grammatica LL(1) F3w

```text
ModuloF3w ::= { Scarto } Binding Binding { Scarto } PeriodoCatena5 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena5 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando5 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando5 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding distinti; `Operando5` nome ∈ {n1,n2}
oppure letterale; sesto resta letterale.

### 5.4 Forma TALE-0 F3w

```text
Modulo
  binding1..2: BindingIntero
  corpo: RestituzioneCatena5
    e: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0033.

### 5.6 Programma canone F3w

[`docs/normativa/vettori/exit42-due-sia-catena5-nome.tale.txt`](../vettori/exit42-due-sia-catena5-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 38 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3w-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0038. SEMANTICA-002 se quinto nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3w in `talec.seed` ammessa.
FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3w-0 | Bozza + [#62](https://github.com/gpicchiarelli/TALE/issues/62) | **Fatto** |
| F3w-1 | Vettori + `verifica-f3w-tale` | **Fatto** |
| F3w-norma | Accettazione PNT-0039 | **Chiuso** — Accettata |
| F3w-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; quinto operando nome|letterale.
2. Path canone: `exit42-due-sia-catena5-nome.tale.txt`.
3. Tre binding e sesto nome: fuori F3w.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3t+F3v.
- F2…F3v restano ammessi.

### 6.2 Proprietà non garantite

- Quinto nome su N=3; sesto nome; parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3w-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #62

Conformità: INDICE = Accettata; F3w-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | has_bind=2; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3v restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3w. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0038](PNT-0038-sottoinsieme-talec-f3v-quinto-nome.md),
  [PNT-0036](PNT-0036-sottoinsieme-talec-f3t-due-sia-quarto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/62
