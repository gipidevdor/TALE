---
pnt: 0031
titolo: "Sottoinsieme TALE F3o — catena di soli letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/54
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
---

# PNT-0031 — Sottoinsieme TALE F3o — catena di soli letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0031 |
| Titolo | Sottoinsieme TALE F3o — catena di soli letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/54 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0030 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3o-codice: `talec.seed` catena letterali; oracolo `verifica-f3o-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3n
([PNT-0030](PNT-0030-sottoinsieme-talec-f3n-letterali-op.md)): **zero** binding
e un periodo `restituisce Letterale OP Letterale OP Letterale.` con due
operatori OP ∈ {`più`, `meno`, `per`} (anche distinti), associatività
**a sinistra**, letterali e risultati intermedi/finali in **0…255**. Simmetrico
a F3k senza binding. Nessuna parentesi, nessuna RI. Gate: Accettazione prima di
toccare `talec.seed`.

## 3. Motivazione

### 3.1 Problema

F3n fissa un solo OP su letterali; F3k–F3m ammettono catene solo con binding.
Serve la stessa catena minima su soli letterali.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catene più lunghe | Oltre F3o minimo |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3o)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3o (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3n restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3o

Come F3n (PNT-0030 §5.2).

### 5.3 Grammatica LL(1) F3o

```text
ModuloF3o     ::= { Scarto } PeriodoCatenaLit { Scarto }
PeriodoCatenaLit ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op            ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. **Zero** `Binding`; esattamente un `PeriodoCatenaLit`.
2. Valutazione: `((A OP1 B) OP2 C)`; ogni risultato parziale fuori **0…255** →
   SEMANTICA-001 (1004).
3. Look-ahead: dopo `restituisce` + due letterali e un OP, se segue un secondo
   OP → F3o; se segue `.` → F3n.

### 5.4 Forma TALE-0 F3o

```text
Modulo
  corpo: RestituzioneCatena
    op1 / op2: più | meno | per
    a / b / c: Letterale
```

### 5.5 Tipi e letterali

Come PNT-0016 §5.5. Letterali operando in **0…255**.

### 5.6 Programma canone F3o

[`docs/normativa/vettori/exit42-lit-catena.tale.txt`](../vettori/exit42-lit-catena.tale.txt)

```text
restituisce 40 più 1 più 1.
```

Oracolo: `make verifica-f3o-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0030. Nessun SEMANTICA-002/003.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3o in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 (host-primary per `abbassa-talec` oltre 64 KiB).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3o-0 | Bozza + [#54](https://github.com/gpicchiarelli/TALE/issues/54) | **Fatto** |
| F3o-1 | Vettori + `verifica-f3o-tale` | **Fatto** |
| F3o-norma | Accettazione PNT-0031 | **Chiuso** — Accettata |
| F3o-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Zero binding; esattamente due operatori; tre letterali.
2. Associatività a sinistra; nessun precedenza.
3. Path canone: `exit42-lit-catena.tale.txt`.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso F3n + F3kConTerzoLit.
- F2…F3n restano ammessi.

### 6.2 Proprietà non garantite

- Catene a 5+, parentesi, mutabilità, RI, Fase 7, parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3o-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #54

Conformità: INDICE = Accettata; F3o-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3n e F3o | Look-ahead secondo OP vs `.` |
| Slot Seed / FILE_CAP | Estrazione; host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3n restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3o. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0030](PNT-0030-sottoinsieme-talec-f3n-letterali-op.md),
  [PNT-0027](PNT-0027-sottoinsieme-talec-f3k-catena.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/54
