---
pnt: 0044
titolo: "Sottoinsieme TALE F3ab — catena a sette operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/67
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
  - 0039
  - 0040
  - 0041
  - 0042
  - 0043
---

# PNT-0044 — Sottoinsieme TALE F3ab — catena a sette operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0044 |
| Titolo | Sottoinsieme TALE F3ab — catena a sette operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/67 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0043 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ab-codice: `talec.seed` catena a 7; oracolo `verifica-f3ab-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3r
([PNT-0034](PNT-0034-sottoinsieme-talec-f3r-catena6.md)) con un **settimo**
operando **letterale** e un sesto operatore OP ∈ {`più`, `meno`, `per`},
associatività **a sinistra**. G è sempre `LetteraleIntero` in **0…255**.
Nessuna parentesi, nessun ottavo operando, nessun settimo nome.

## 3. Motivazione

### 3.1 Problema

F3r / F3y…F3aa fissano al più sei operandi. Serve lo stesso passo minimo verso
catene a sette, partendo dai soli letterali (come F3r rispetto a F3q).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook sulla chiusura F3r (`F3rChiudi`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Ottavo+ operando | Oltre F3ab minimo; [PNT-0048](PNT-0048-sottoinsieme-talec-f3af-catena8.md) |
| Settimo operando nome | Scope; [PNT-0045](PNT-0045-sottoinsieme-talec-f3ac-settimo-nome.md) F3ac+ |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ab)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ab (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3aa restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ab

Come F3r.

### 5.3 Grammatica LL(1) F3ab

```text
ModuloF3abCanone ::= { Scarto } PeriodoCatena7Lit { Scarto }
PeriodoCatena7Lit ::= 'restituisce' LetteraleIntero Op LetteraleIntero
                      Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero
                      Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Prefisso = modulo F3r senza `.`, poi `Op LetteraleIntero '.'`.
2. Valutazione a sinistra; fuori **0…255** → SEMANTICA-001.
3. Look-ahead: dopo mid a sei, OP → F3ab; `.` → F3r.

### 5.4 Forma TALE-0 F3ab

```text
Modulo
  [binding…]
  corpo: RestituzioneCatena7
    g: Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0034.

### 5.6 Programma canone F3ab

[`docs/normativa/vettori/exit42-lit-catena7.tale.txt`](../vettori/exit42-lit-catena7.tale.txt)

```text
restituisce 36 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3ab-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0043. SEMANTICA-001 su overflow; SINTASSI-002 se settimo
non letterale o catena troppo corta per l’oracolo F3ab.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ab in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ab-0 | Bozza + [#67](https://github.com/gpicchiarelli/TALE/issues/67) | **Fatto** |
| F3ab-1 | Vettori + `verifica-f3ab-tale` | **Fatto** |
| F3ab-norma | Accettazione PNT-0044 | **Chiuso** — Accettata |
| F3ab-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Sette letterali; sesto OP; associatività a sinistra.
2. Path canone: `exit42-lit-catena7.tale.txt`.
3. Settimo nome e otto+: fuori F3ab.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3r.
- F2…F3aa restano ammessi.

### 6.2 Proprietà non garantite

- Settimo nome; parentesi; otto+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ab-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #67

Conformità: INDICE = Accettata; F3ab-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek OP in F3rChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3aa restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ab. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0034](PNT-0034-sottoinsieme-talec-f3r-catena6.md),
  [PNT-0033](PNT-0033-sottoinsieme-talec-f3q-catena5.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/67
