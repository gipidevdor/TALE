---
pnt: 0032
titolo: "Sottoinsieme TALE F3p — catena a quattro operandi"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/55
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
---

# PNT-0032 — Sottoinsieme TALE F3p — catena a quattro operandi

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0032 |
| Titolo | Sottoinsieme TALE F3p — catena a quattro operandi |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/55 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0031 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3p-codice: `talec.seed` catena a 4; oracolo `verifica-f3p-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende le catene a tre operandi
(F3k–F3m, F3o) con un **quarto** operando **letterale** e un terzo
operatore OP ∈ {`più`, `meno`, `per`}, associatività **a sinistra**:
`(((A OP1 B) OP2 C) OP3 D)`. A/B/C restano come nella catena a tre di
provenienza; D è sempre `LetteraleIntero` in **0…255**; ogni risultato
parziale/finale in **0…255**. Nessuna parentesi, nessun quinto operando.
Attuazione in `talec.seed` ammessa.

## 3. Motivazione

### 3.1 Problema

F3k–F3m e F3o fissano esattamente tre operandi. Serve un passo minimo verso
catene più lunghe senza introdurre parentesi né precedenza.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook condiviso sulla chiusura della catena a tre (`F3hCalcola`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quinto+ operando | Oltre F3p minimo |
| Quarto operando nome | Richiede ambiente nei path condivisi; differito |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3p)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3p (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3o restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3p

Come F3o / F3k (operatori già Accettati).

### 5.3 Grammatica LL(1) F3p

```text
# Forma canone (zero binding); altre forme = prefisso F3k/l/m/o + Op Letterale
ModuloF3pCanone ::= { Scarto } PeriodoCatena4Lit { Scarto }
PeriodoCatena4Lit ::= 'restituisce' LetteraleIntero Op LetteraleIntero
                      Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Prefisso ammissibile = modulo F3k, F3l, F3m o F3o **senza** il `.` finale,
   seguito da `Op LetteraleIntero '.'`.
2. Valutazione: `(((A OP1 B) OP2 C) OP3 D)`; fuori **0…255** → SEMANTICA-001.
3. Look-ahead: dopo tre operandi (mid calcolato), se segue OP → F3p; se `.` →
   chiusura F3k/l/m/o.

### 5.4 Forma TALE-0 F3p

```text
Modulo
  [binding…]
  corpo: RestituzioneCatena4
    op1 / op2 / op3: più | meno | per
    a / b / c: Identificatore | Letterale
    d: Letterale
```

### 5.5 Tipi e letterali

Come PNT-0016 §5.5. Quarto operando in **0…255**.

### 5.6 Programma canone F3p

[`docs/normativa/vettori/exit42-lit-catena4.tale.txt`](../vettori/exit42-lit-catena4.tale.txt)

```text
restituisce 39 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3p-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0031.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3p in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 (host-primary per `abbassa-talec` oltre 64 KiB).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3p-0 | Bozza + [#55](https://github.com/gpicchiarelli/TALE/issues/55) | **Fatto** |
| F3p-1 | Vettori + `verifica-f3p-tale` | **Fatto** |
| F3p-norma | Accettazione PNT-0032 | **Chiuso** — Accettata |
| F3p-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Quarto operando solo letterale; esattamente tre operatori nella forma piena.
2. Associatività a sinistra.
3. Path canone: `exit42-lit-catena4.tale.txt`.
4. Abilitato su path F3k/l/m/o (stesso look-ahead di chiusura).

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima condivisa; riuso `F3kConTerzoLit` / chiusura.
- F2…F3o restano ammessi.

### 6.2 Proprietà non garantite

- Settimo+, quinto/sesto nome, parentesi, mutabilità, RI, Fase 7, parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3p-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #55

Conformità: INDICE = Accettata; F3p-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3o e F3p | Look-ahead terzo OP vs `.` |
| Slot Seed / FILE_CAP | Estrazione; host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3o restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3p. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0031](PNT-0031-sottoinsieme-talec-f3o-letterali-catena.md),
  [PNT-0027](PNT-0027-sottoinsieme-talec-f3k-catena.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/55
