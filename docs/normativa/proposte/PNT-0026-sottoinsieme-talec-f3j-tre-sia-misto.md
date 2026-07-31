---
pnt: 0026
titolo: "Sottoinsieme TALE F3j — tre binding e periodo misto"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/49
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
---

# PNT-0026 — Sottoinsieme TALE F3j — tre binding e periodo misto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0026 |
| Titolo | Sottoinsieme TALE F3j — tre binding e periodo misto |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/49 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0025 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3j-codice: `talec.seed` tre `sia` + misto; oracolo `verifica-f3j-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3i
([PNT-0025](PNT-0025-sottoinsieme-talec-f3i-due-sia-misto.md)): esattamente
**tre** binding `sia` e un periodo `restituisce Operando OP Operando.` con
OP ∈ {`più`, `meno`, `per`}, ciascun operando un **nome** bound oppure un
**letterale** in 0…255, e **almeno un** letterale; risultato in **0…255**.
Nessuna catena, nessuna mutabilità, nessuna RI.

## 3. Motivazione

### 3.1 Problema

F3i fissa due binding; F3g ammette tre binding ma solo nomi. Serve collegare
l’ambiente a tre nomi agli operandi misti già Accettati in F3h/F3i.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4), con
ambiente F3f/F3g e operandi misti.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Solo letterale a destra | Simmetria F3h/F3i già utile |
| Catene / parentesi | Oltre F3j minimo |
| Deprecare F3g (solo nomi) | F3g resta ammesso (senza letterale) |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3j)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3j (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3i restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3j

Come F3f più gli operatori F3c–F3e e letterali operando (F3h/F3i).

### 5.3 Grammatica LL(1) F3j

```text
ModuloF3j     ::= { Scarto } Binding Binding Binding { Scarto } PeriodoMisto { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoMisto  ::= 'restituisce' Operando Op Operando '.'
Operando      ::= Identificatore | LetteraleIntero
Op            ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **tre** `Binding` (identificatori a coppie distinti) e **un**
   `PeriodoMisto`.
2. Almeno un `Operando` è `LetteraleIntero` (altrimenti F3g se entrambi nomi).
3. Ogni `Identificatore` in `PeriodoMisto` è uno dei tre nomi bound; altrimenti
   SEMANTICA-002.
4. Risultato fuori **0…255** → SEMANTICA-001 (1004).
5. Look-ahead: dopo tre binding e `restituisce` + operando, se OP e ≥1 letterale
   → F3j; se OP e due nomi → F3g; se `.` dopo un nome → F3f.

### 5.4 Forma TALE-0 F3j

```text
Modulo
  binding1..3: BindingIntero
  corpo: RestituzioneBinaria
    op: più | meno | per
    sinistro / destro: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5. Letterali operando in **0…255**.

### 5.6 Programma canone F3j

[`docs/normativa/vettori/exit42-tre-sia-piu-lit.tale.txt`](../vettori/exit42-tre-sia-piu-lit.tale.txt)

```text
sia a: Intero = 40.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce a più 2.
```

Oracolo: `make verifica-f3j-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0025. SEMANTICA-003 su duplicati di binding; stessi codici
F3i sull’ambiente a tre.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3j in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 (host-primary per `abbassa-talec` oltre 64 KiB).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3j-0 | Bozza + [#49](https://github.com/gpicchiarelli/TALE/issues/49) | **Fatto** |
| F3j-1 | Vettori + `verifica-f3j-tale` | **Fatto** |
| F3j-norma | Accettazione PNT-0026 | **Chiuso** — Accettata |
| F3j-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; periodo misto con ≥1 letterale.
2. Path canone: `exit42-tre-sia-piu-lit.tale.txt`.
3. Binding inutilizzati ammessi.
4. Nessuna catena.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso F3i + F3f/F3g.
- F2…F3i restano ammessi.

### 6.2 Proprietà non garantite

- Catene: [PNT-0027](PNT-0027-sottoinsieme-talec-f3k-catena.md) Accettata; mutabilità, RI, Fase 7, parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3j-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #49

Conformità: INDICE = Accettata; F3j-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3g e F3j | ≥1 letterale vs due nomi |
| Slot Seed / FILE_CAP | Estrazione; host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3i restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3j. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0025](PNT-0025-sottoinsieme-talec-f3i-due-sia-misto.md),
  [PNT-0023](PNT-0023-sottoinsieme-talec-f3g-tre-sia-ops.md),
  [PNT-0022](PNT-0022-sottoinsieme-talec-f3f-tre-sia.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/49
