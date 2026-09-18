---
pnt: 0029
titolo: "Sottoinsieme TALE F3m — catena su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/52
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
---

# PNT-0029 — Sottoinsieme TALE F3m — catena su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0029 |
| Titolo | Sottoinsieme TALE F3m — catena su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/52 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0028 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3m-codice: `talec.seed` tre `sia` + catena; oracolo `verifica-f3m-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3l
([PNT-0028](PNT-0028-sottoinsieme-talec-f3l-due-sia-catena.md)): esattamente
**tre** binding `sia` e un periodo `restituisce Operando OP Operando OP Operando.`
con due operatori OP ∈ {`più`, `meno`, `per`} (anche distinti), associatività
**a sinistra**, ciascun operando un **nome** bound oppure un **letterale** in
0…255; risultato intermedio e finale in **0…255**. Nessuna parentesi, nessuna
precedenza, nessuna RI. Attuazione in `talec.seed` ammessa.

## 3. Motivazione

### 3.1 Problema

F3l fissa la catena su due binding; F3j ammette tre binding ma un solo OP.
Serve collegare l’ambiente a tre nomi alla catena già Accettata in F3k/F3l.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catene più lunghe | Oltre F3m minimo |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3m)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3m (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3l restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3m

Come F3j (PNT-0026 §5.2).

### 5.3 Grammatica LL(1) F3m

```text
ModuloF3m     ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena ::= 'restituisce' Operando Op Operando Op Operando '.'
Operando      ::= Identificatore | LetteraleIntero
Op            ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **tre** `Binding` (a coppie distinti) e **un** `PeriodoCatena`.
2. Ogni `Identificatore` è uno dei tre nomi bound; altrimenti SEMANTICA-002.
3. Valutazione: `((L OP1 M) OP2 R)`; ogni risultato parziale fuori **0…255** →
   SEMANTICA-001 (1004).
4. Look-ahead: dopo tre binding e `restituisce` + due operandi e un OP, se segue
   un secondo OP → F3m; se segue `.` → F3j (con ≥1 letterale) o F3g/F3f.

### 5.4 Forma TALE-0 F3m

```text
Modulo
  binding1..3: BindingIntero
  corpo: RestituzioneCatena
    op1 / op2: più | meno | per
    a / b / c: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5. Letterali operando in **0…255**.

### 5.6 Programma canone F3m

[`docs/normativa/vettori/exit42-tre-sia-catena.tale.txt`](../vettori/exit42-tre-sia-catena.tale.txt)

```text
sia a: Intero = 40.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce a più 1 più 1.
```

Oracolo: `make verifica-f3m-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0028. SEMANTICA-003 su duplicati; stessi codici F3l.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3m in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 (host-primary per `abbassa-talec` oltre 64 KiB).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3m-0 | Bozza + [#52](https://github.com/gpicchiarelli/TALE/issues/52) | **Fatto** |
| F3m-1 | Vettori + `verifica-f3m-tale` | **Fatto** |
| F3m-norma | Accettazione PNT-0029 | **Chiuso** — Accettata |
| F3m-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; esattamente due operatori; tre operandi.
2. Associatività a sinistra; nessun precedenza.
3. Path canone: `exit42-tre-sia-catena.tale.txt`.
4. Binding inutilizzati ammessi.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso F3j + F3l.
- F2…F3l restano ammessi.

### 6.2 Proprietà non garantite

- Catene più lunghe, parentesi, mutabilità, RI, Fase 7, parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3m-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #52

Conformità: INDICE = Accettata; F3m-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3j e F3m | Look-ahead secondo OP vs `.` |
| Slot Seed / FILE_CAP | Estrazione; host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3l restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3m. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0028](PNT-0028-sottoinsieme-talec-f3l-due-sia-catena.md),
  [PNT-0026](PNT-0026-sottoinsieme-talec-f3j-tre-sia-misto.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/52
