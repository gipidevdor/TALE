---
pnt: 0025
titolo: "Sottoinsieme TALE F3i — due binding e periodo misto"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/48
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
---

# PNT-0025 — Sottoinsieme TALE F3i — due binding e periodo misto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0025 |
| Titolo | Sottoinsieme TALE F3i — due binding e periodo misto |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/48 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0024 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3i-codice: `talec.seed` due `sia` + misto; oracolo `verifica-f3i-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3h
([PNT-0024](PNT-0024-sottoinsieme-talec-f3h-sia-misto.md)): esattamente **due**
binding `sia` e un periodo `restituisce Operando OP Operando.` con
OP ∈ {`più`, `meno`, `per`}, ciascun operando un **nome** bound oppure un
**letterale** in 0…255, e **almeno un** letterale; risultato in **0…255**.
Nessuna catena, nessuna mutabilità, nessuna RI.

## 3. Motivazione

### 3.1 Problema

F3h fissa un solo binding; F3c–F3e ammettono due binding ma solo nomi.
Serve collegare l’ambiente a due nomi agli operandi misti già Accettati in F3h.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4), con
ambiente F3b/F3c e operandi misti.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Solo un letterale obbligatorio a destra | Simmetria F3h (sx/dx) già utile |
| Misto su tre binding | Scope creep; slice successiva |
| Catene / parentesi | Oltre F3i minimo |
| Deprecare F3c (solo nomi) | F3c resta ammesso (senza letterale) |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3i)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3i (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3h restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3i

Come F3b più gli operatori F3c–F3e e letterali operando (F3h).

### 5.3 Grammatica LL(1) F3i

```text
ModuloF3i     ::= { Scarto } Binding Binding { Scarto } PeriodoMisto { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoMisto  ::= 'restituisce' Operando Op Operando '.'
Operando      ::= Identificatore | LetteraleIntero
Op            ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **due** `Binding` (identificatori a coppie distinti) e **un**
   `PeriodoMisto`.
2. Almeno un `Operando` è `LetteraleIntero` (altrimenti F3c–F3e se entrambi nomi).
3. Ogni `Identificatore` in `PeriodoMisto` è uno dei due nomi bound; altrimenti
   SEMANTICA-002.
4. Risultato fuori **0…255** → SEMANTICA-001 (1004).
5. Look-ahead: dopo due binding e `restituisce` + operando, se OP e ≥1 letterale
   → F3i; se OP e due nomi → F3c–F3e; se `.` dopo un nome → F3b.

### 5.4 Forma TALE-0 F3i

```text
Modulo
  binding1..2: BindingIntero
  corpo: RestituzioneBinaria
    op: più | meno | per
    sinistro / destro: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5. Letterali operando in **0…255**.

### 5.6 Programma canone F3i

[`docs/normativa/vettori/exit42-due-sia-piu-lit.tale.txt`](../vettori/exit42-due-sia-piu-lit.tale.txt)

```text
sia a: Intero = 40.
sia b: Intero = 0.
restituisce a più 2.
```

Oracolo: `make verifica-f3i-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0024. SEMANTICA-003 su duplicati di binding; stessi codici F3h
sull’ambiente a due.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3i in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 (host-primary per `abbassa-talec` oltre 64 KiB).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3i-0 | Bozza + [#48](https://github.com/gpicchiarelli/TALE/issues/48) | **Fatto** |
| F3i-1 | Vettori + `verifica-f3i-tale` | **Fatto** |
| F3i-norma | Accettazione PNT-0025 | **Chiuso** — Accettata |
| F3i-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; periodo misto con ≥1 letterale.
2. Path canone: `exit42-due-sia-piu-lit.tale.txt`.
3. Binding inutilizzato ammesso.
4. Nessuna catena; niente misto a tre in questo passo.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso F3h + F3b/F3c.
- F2…F3h restano ammessi.

### 6.2 Proprietà non garantite

- Misto su tre binding: [PNT-0026](PNT-0026-sottoinsieme-talec-f3j-tre-sia-misto.md) Accettata;
  catene, mutabilità, RI, Fase 7, parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3i-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #48

Conformità: INDICE = Accettata; F3i-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3c e F3i | ≥1 letterale vs due nomi |
| Slot Seed / FILE_CAP | Estrazione; host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3h restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3i. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0024](PNT-0024-sottoinsieme-talec-f3h-sia-misto.md),
  [PNT-0018](PNT-0018-sottoinsieme-talec-f3b-due-sia.md),
  [PNT-0019](PNT-0019-sottoinsieme-talec-f3c-piu.md)…[PNT-0021](PNT-0021-sottoinsieme-talec-f3e-per.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/48
