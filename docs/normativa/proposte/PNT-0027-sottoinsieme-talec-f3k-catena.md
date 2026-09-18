---
pnt: 0027
titolo: "Sottoinsieme TALE F3k — catena a tre operandi"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/50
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
---

# PNT-0027 — Sottoinsieme TALE F3k — catena a tre operandi

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0027 |
| Titolo | Sottoinsieme TALE F3k — catena a tre operandi |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/50 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0026 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3k-codice: `talec.seed` un `sia` + catena; oracolo `verifica-f3k-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3j
([PNT-0026](PNT-0026-sottoinsieme-talec-f3j-tre-sia-misto.md)): esattamente
**un** binding `sia` e un periodo
`restituisce Operando OP Operando OP Operando.` con due operatori
OP ∈ {`più`, `meno`, `per`} (anche distinti), associatività **a sinistra**,
ciascun operando un **nome** bound oppure un **letterale** in 0…255;
risultato intermedio e finale in **0…255**. Nessuna parentesi, nessuna
precedenza, nessuna RI.

## 3. Motivazione

### 3.1 Problema

F3h–F3j ammettono un solo operatore binario. Serve il minimo di **catena**
senza aprire N>1 binding né grammatiche con parentesi.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4), con
valutazione sinistra-associativa di due applicazioni.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena su due/tre binding | Scope creep; riuso F3h sufficiente |
| Solo letterali senza `sia` | Non esercita binding; differito |
| Catene di lunghezza >3 | Oltre F3k minimo |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3k)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3k (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3j restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3k

Come F3h (PNT-0024 §5.2).

### 5.3 Grammatica LL(1) F3k

```text
ModuloF3k     ::= { Scarto } Binding { Scarto } PeriodoCatena { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena ::= 'restituisce' Operando Op Operando Op Operando '.'
Operando      ::= Identificatore | LetteraleIntero
Op            ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **un** `Binding` e **un** `PeriodoCatena` (due `Op`).
2. Ogni `Identificatore` è il nome del binding; altrimenti SEMANTICA-002.
3. Valutazione: `((L OP1 M) OP2 R)`; ogni risultato parziale fuori **0…255** →
   SEMANTICA-001 (1004).
4. Look-ahead: dopo un binding e `restituisce` + due operandi e un OP, se segue
   un secondo OP → F3k; se segue `.` → F3h (un solo OP).

### 5.4 Forma TALE-0 F3k

```text
Modulo
  binding: BindingIntero
  corpo: RestituzioneCatena
    op1 / op2: più | meno | per
    a / b / c: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5. Letterali operando in **0…255**.

### 5.6 Programma canone F3k

[`docs/normativa/vettori/exit42-sia-catena.tale.txt`](../vettori/exit42-sia-catena.tale.txt)

```text
sia a: Intero = 40.
restituisce a più 1 più 1.
```

Oracolo: `make verifica-f3k-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0026. Stessi codici F3h sulla catena (overflow a ogni passo).

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3k in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 (host-primary per `abbassa-talec` oltre 64 KiB).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3k-0 | Bozza + [#50](https://github.com/gpicchiarelli/TALE/issues/50) | **Fatto** |
| F3k-1 | Vettori + `verifica-f3k-tale` | **Fatto** |
| F3k-norma | Accettazione PNT-0027 | **Chiuso** — Accettata |
| F3k-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un binding; esattamente due operatori; tre operandi.
2. Associatività a sinistra; nessun precedenza.
3. Path canone: `exit42-sia-catena.tale.txt`.
4. OP possono essere distinti.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso F3h + F3hCalcola.
- F2…F3j restano ammessi.

### 6.2 Proprietà non garantite

- Catene su N>1: [PNT-0028](PNT-0028-sottoinsieme-talec-f3l-due-sia-catena.md) Accettata; catene più lunghe, parentesi, mutabilità, RI, Fase 7, parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3k-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #50

Conformità: INDICE = Accettata; F3k-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3h e F3k | Look-ahead secondo OP vs `.` |
| Slot Seed / FILE_CAP | Estrazione; host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3j restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3k. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0024](PNT-0024-sottoinsieme-talec-f3h-sia-misto.md),
  [PNT-0026](PNT-0026-sottoinsieme-talec-f3j-tre-sia-misto.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/50
