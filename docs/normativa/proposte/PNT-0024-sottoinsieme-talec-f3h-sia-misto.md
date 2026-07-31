---
pnt: 0024
titolo: "Sottoinsieme TALE F3h — un binding e periodo misto"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/47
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
---

# PNT-0024 — Sottoinsieme TALE F3h — un binding e periodo misto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0024 |
| Titolo | Sottoinsieme TALE F3h — un binding e periodo misto |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/47 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0023 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3h-codice: `talec.seed` un `sia` + misto; oracolo `verifica-f3h-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3g
([PNT-0023](PNT-0023-sottoinsieme-talec-f3g-tre-sia-ops.md)): esattamente **un**
binding `sia` e un periodo `restituisce Operando OP Operando.` con
OP ∈ {`più`, `meno`, `per`}, ciascun operando un **nome** bound oppure un
**letterale** in 0…255, e **almeno un** letterale; risultato in **0…255**.
Nessuna catena, nessuna mutabilità, nessuna RI.

## 3. Motivazione

### 3.1 Problema

F3c–F3e/F3g ammettono solo nomi bound; F3a solo `PeriodoNome`. Serve un passo
minimo che colleghi un binding agli operatori Accettati con un letterale
(es. `a più 2`), senza aprire N>1 in questo slice né catene.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4), con
operandi misti sul profilo a un binding.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Solo `Letterale OP Letterale` (senza `sia`) | Non esercita i binding (già valutato in PNT-0019 §4) |
| Misto su due/tre binding | Scope creep; riuso F3c–F3g in slice successive |
| Catene / parentesi | Oltre F3h minimo |
| N>1 binding obbligatorio | Coperti da F3c–F3g |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3h)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3h (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3g restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3h

Come F3a più gli operatori F3c–F3e: `più`, `meno`, `per`.

### 5.3 Grammatica LL(1) F3h

```text
ModuloF3h     ::= { Scarto } Binding { Scarto } PeriodoMisto { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoMisto  ::= 'restituisce' Operando Op Operando '.'
Operando      ::= Identificatore | LetteraleIntero
Op            ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **un** `Binding` e **un** `PeriodoMisto`.
2. Almeno un `Operando` è `LetteraleIntero`.
3. Ogni `Identificatore` in `PeriodoMisto` è il nome del binding; altrimenti
   SEMANTICA-002.
4. Risultato fuori **0…255** → SEMANTICA-001 (1004).
5. Look-ahead: dopo `restituisce` e un operando, se segue OP → F3h; se segue
   `.` dopo un solo nome → F3a.

### 5.4 Forma TALE-0 F3h

```text
Modulo
  binding: BindingIntero
  corpo: RestituzioneBinaria
    op: più | meno | per
    sinistro / destro: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5. Letterali operando in **0…255**.

### 5.6 Programma canone F3h

[`docs/normativa/vettori/exit42-sia-piu-lit.tale.txt`](../vettori/exit42-sia-piu-lit.tale.txt)

```text
sia a: Intero = 40.
restituisce a più 2.
```

Oracolo: `make verifica-f3h-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0023. Stessi codici applicati al profilo a un binding + misti.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3h in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

`abbassa-talec.seedbc` supera FILE_CAP seed-vm (64 KiB) con il canone F3h
incorporato: parità obbligatoria = `AbbassaFixtureTalec` su host ≡
`talec.seedbc`; `verifica-seed-lower-talec` / emit `--abbassa-talec --write`
saltano il golden VM oltre FILE_CAP (nessun bump C2).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3h-0 | Bozza + [#47](https://github.com/gpicchiarelli/TALE/issues/47) | **Fatto** |
| F3h-1 | Vettori + `verifica-f3h-tale` | **Fatto** |
| F3h-norma | Accettazione PNT-0024 | **Chiuso** — Accettata |
| F3h-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un solo binding; periodo misto con ≥1 letterale.
2. Path canone: `exit42-sia-piu-lit.tale.txt` (solo `più`; meno/per via prove).
3. `Letterale OP Letterale` senza `sia`: [PNT-0030](PNT-0030-sottoinsieme-talec-f3n-letterali-op.md) Accettata.
4. Nessuna catena.
5. FILE_CAP: host-primary per fixture talec oltre 64 KiB (§5.8).

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso operatori Accettati.
- F2…F3g restano ammessi.

### 6.2 Proprietà non garantite

- Misto su N>1: [PNT-0025](PNT-0025-sottoinsieme-talec-f3i-due-sia-misto.md) Accettata
  (due binding); catene, mutabilità, RI, Fase 7, parità C2, FILE_CAP illimitato
  sulla VM per `abbassa-talec`.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3h-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #47

Conformità: INDICE = Accettata; F3h-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3a e F3h | Look-ahead OP vs `.` |
| FILE_CAP `abbassa-talec` | §5.8 host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3g restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3h. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0023](PNT-0023-sottoinsieme-talec-f3g-tre-sia-ops.md),
  [PNT-0017](PNT-0017-sottoinsieme-talec-f3-sia.md),
  [PNT-0019](PNT-0019-sottoinsieme-talec-f3c-piu.md)…[PNT-0021](PNT-0021-sottoinsieme-talec-f3e-per.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/47
