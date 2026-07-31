---
pnt: 0030
titolo: "Sottoinsieme TALE F3n — letterali e operatore senza binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/53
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
---

# PNT-0030 — Sottoinsieme TALE F3n — letterali e operatore senza binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0030 |
| Titolo | Sottoinsieme TALE F3n — letterali e operatore senza binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/53 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0029 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3n-codice: `talec.seed` letterale OP letterale; oracolo `verifica-f3n-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3m
([PNT-0029](PNT-0029-sottoinsieme-talec-f3m-tre-sia-catena.md)): **zero** binding
`sia` e un periodo `restituisce Letterale OP Letterale.` con
OP ∈ {`più`, `meno`, `per`}; letterali e risultato in **0…255**. Chiude il
differimento esplicito di PNT-0019 §4 e PNT-0024 §5.10. Nessuna catena, nessuna
parentesi, nessuna RI. Attuazione in `talec.seed` ammessa.

## 3. Motivazione

### 3.1 Problema

F2 ammette `restituisce N.`; F3c–F3m ammettono operatori solo con binding.
`Letterale OP Letterale` senza `sia` resta fuori canone prodotto, pur essendo
il caso aritmetico più semplice.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catene di soli letterali | Oltre F3n minimo |
| Misto nome/letterale senza `sia` | Nome unbound → già SEMANTICA-002; non è F3n |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3n)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3n (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3m restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3n

Come F2 (PNT-0016) più operatori `più` / `meno` / `per` (PNT-0019…0021).

### 5.3 Grammatica LL(1) F3n

```text
ModuloF3n     ::= { Scarto } PeriodoLitOp { Scarto }
PeriodoLitOp  ::= 'restituisce' LetteraleIntero Op LetteraleIntero '.'
Op            ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. **Zero** `Binding`; esattamente un `PeriodoLitOp`.
2. Entrambi gli operandi sono letterali in **0…255**; risultato in **0…255**
   (altrimenti SEMANTICA-001 / 1004).
3. Look-ahead: dopo `restituisce` + letterale, se segue OP → F3n; se segue `.`
   → F2.

### 5.4 Forma TALE-0 F3n

```text
Modulo
  corpo: RestituzioneBinaria
    op: più | meno | per
    a / b: Letterale
```

### 5.5 Tipi e letterali

Come PNT-0016 §5.5. Letterali operando in **0…255**.

### 5.6 Programma canone F3n

[`docs/normativa/vettori/exit42-piu-lit.tale.txt`](../vettori/exit42-piu-lit.tale.txt)

```text
restituisce 40 più 2.
```

Oracolo: `make verifica-f3n-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0029. Nessun SEMANTICA-002/003 (nessun nome).

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3n in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 (host-primary per `abbassa-talec` oltre 64 KiB).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3n-0 | Bozza + [#53](https://github.com/gpicchiarelli/TALE/issues/53) | **Fatto** |
| F3n-1 | Vettori + `verifica-f3n-tale` | **Fatto** |
| F3n-norma | Accettazione PNT-0030 | **Chiuso** — Accettata |
| F3n-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Zero binding; esattamente un OP; due letterali.
2. Path canone: `exit42-piu-lit.tale.txt`.
3. Catene di soli letterali: [PNT-0031](PNT-0031-sottoinsieme-talec-f3o-letterali-catena.md) Accettata.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso F2 + calcolo F3h.
- F2…F3m restano ammessi.

### 6.2 Proprietà non garantite

- Catene più lunghe, parentesi, mutabilità, RI, Fase 7, parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3n-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #53

Conformità: INDICE = Accettata; F3n-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F2 e F3n | Look-ahead OP vs `.` |
| Slot Seed / FILE_CAP | Estrazione; host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3m restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3n. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0019](PNT-0019-sottoinsieme-talec-f3c-piu.md) §4,
  [PNT-0024](PNT-0024-sottoinsieme-talec-f3h-sia-misto.md) §5.10,
  [PNT-0029](PNT-0029-sottoinsieme-talec-f3m-tre-sia-catena.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/53
