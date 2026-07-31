---
pnt: 0033
titolo: "Sottoinsieme TALE F3q — catena a cinque operandi"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/56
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
---

# PNT-0033 — Sottoinsieme TALE F3q — catena a cinque operandi

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0033 |
| Titolo | Sottoinsieme TALE F3q — catena a cinque operandi |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/56 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0032 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3q-codice: `talec.seed` catena a 5; oracolo `verifica-f3q-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3p
([PNT-0032](PNT-0032-sottoinsieme-talec-f3p-catena4.md)) con un **quinto**
operando **letterale** e un quarto operatore OP ∈ {`più`, `meno`, `per`},
associatività **a sinistra**:
`((((A OP1 B) OP2 C) OP3 D) OP4 E)`. E è sempre `LetteraleIntero` in **0…255**;
ogni risultato parziale/finale in **0…255**. Nessuna parentesi, nessun sesto
operando. Attuazione in `talec.seed` ammessa.

## 3. Motivazione

### 3.1 Problema

F3p fissa esattamente quattro operandi. Serve lo stesso passo minimo verso
catene a cinque senza parentesi né precedenza.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook sulla chiusura F3p (`F3pChiudi`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Sesto+ operando | Oltre F3q minimo |
| Quinto operando nome | Differito (come quarto nome in F3p) |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3q)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3q (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3p restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3q

Come F3p.

### 5.3 Grammatica LL(1) F3q

```text
ModuloF3qCanone ::= { Scarto } PeriodoCatena5Lit { Scarto }
PeriodoCatena5Lit ::= 'restituisce' LetteraleIntero Op LetteraleIntero
                      Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Prefisso ammissibile = modulo F3p **senza** il `.` finale, seguito da
   `Op LetteraleIntero '.'` (anche via path F3k/l/m/o + F3p).
2. Valutazione a sinistra; fuori **0…255** → SEMANTICA-001.
3. Look-ahead: dopo mid a quattro, se segue OP → F3q; se `.` → F3p.

### 5.4 Forma TALE-0 F3q

```text
Modulo
  [binding…]
  corpo: RestituzioneCatena5
    op1..op4: più | meno | per
    a..d: Identificatore | Letterale
    e: Letterale
```

### 5.5 Tipi e letterali

Come PNT-0016 §5.5. Quinto operando in **0…255**.

### 5.6 Programma canone F3q

[`docs/normativa/vettori/exit42-lit-catena5.tale.txt`](../vettori/exit42-lit-catena5.tale.txt)

```text
restituisce 38 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3q-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0032.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3q in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 (host-primary per `abbassa-talec` oltre 64 KiB).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3q-0 | Bozza + [#56](https://github.com/gpicchiarelli/TALE/issues/56) | **Fatto** |
| F3q-1 | Vettori + `verifica-f3q-tale` | **Fatto** |
| F3q-norma | Accettazione PNT-0033 | **Chiuso** — Accettata |
| F3q-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Quinto operando solo letterale; forma piena con quattro operatori.
2. Associatività a sinistra.
3. Path canone: `exit42-lit-catena5.tale.txt`.
4. Abilitato su path che raggiungono F3pChiudi.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso chiusura F3p.
- F2…F3p restano ammessi.

### 6.2 Proprietà non garantite

- Sette+ operandi, nomi in coda, parentesi, mutabilità, RI, Fase 7, parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3q-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #56

Conformità: INDICE = Accettata; F3q-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3p e F3q | Look-ahead quarto OP vs `.` |
| Slot Seed / FILE_CAP | Estrazione; host-primary |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3p restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3q. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0032](PNT-0032-sottoinsieme-talec-f3p-catena4.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/56
