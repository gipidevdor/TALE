---
pnt: 0076
titolo: "Sottoinsieme TALE F3bh — catena a quindici operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/99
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
  - 0044
  - 0045
  - 0046
  - 0047
  - 0048
  - 0049
  - 0050
  - 0051
  - 0052
  - 0053
  - 0054
  - 0055
  - 0056
  - 0057
  - 0058
  - 0059
  - 0060
  - 0061
  - 0062
  - 0063
  - 0064
  - 0065
  - 0066
  - 0067
  - 0068
  - 0069
  - 0070
  - 0071
  - 0072
  - 0073
  - 0074
  - 0075
---

# PNT-0076 — Sottoinsieme TALE F3bh — catena a quindici operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0076 |
| Titolo | Sottoinsieme TALE F3bh — catena a quindici operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/99 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0075 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bh-codice: `talec.seed` catena a 15; oracolo `verifica-f3bh-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bd ([PNT-0072](PNT-0072-sottoinsieme-talec-f3bd-catena14.md))
con un **quindicesimo** operando **letterale** e un quattordicesimo operatore OP ∈ {`più`,
`meno`, `per`}, associatività **a sinistra**. M è sempre `LetteraleIntero` in
**0…255**. Nessuna parentesi, nessun sedicesimo operando, nessun quindicesimo nome.

## 3. Motivazione

### 3.1 Problema

F3bd…F3bg ammettono fino a quattordici operandi. Il passo minimo successivo è un
quindicesimo letterale in coda (come F3bd su F3az).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3bdChiudi` → peek OP → `F3bhDopoQuattordicesimoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quindicesimo nome | Separato (F3bi+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bh)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3bh (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3bg restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3bh

Come F3bd.

### 5.3 Grammatica LL(1) F3bh

```text
ModuloF3bh ::= { Scarto } PeriodoCatena15 { Scarto }
PeriodoCatena15 ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: zero binding; quindici letterali; quattordici OP; niente sedicesimo.

### 5.4 Forma TALE-0 F3bh

Come PNT-0072, con un operando letterale in più.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001.

### 5.6 Programma canone F3bh

[`docs/normativa/vettori/exit42-lit-catena15.tale.txt`](../vettori/exit42-lit-catena15.tale.txt)

```text
restituisce 28 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3bh-tale`. Attuazione: `src/seed/talec.seed` (peek su `F3bdChiudi`).

### 5.7 Diagnostiche

Eredita PNT-0016…0075.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bh in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bh-0 | Bozza + [#99](https://github.com/gpicchiarelli/TALE/issues/99) | **Fatto** |
| F3bh-1 | Vettori + `verifica-f3bh-tale` | **Fatto** |
| F3bh-norma | Accettazione PNT-0076 | **Chiuso** — Accettata |
| F3bh-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Solo letterali in coda a quindici.
2. Path canone: `exit42-lit-catena15.tale.txt`.
3. Nomi e sedici+: fuori F3bh.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3bd.
- F2…F3bg restano ammessi.

### 6.2 Proprietà non garantite

- Quindicesimo nome; parentesi; sedici+; parità C2.

## 7. Verifica

Checklist Accettazione:

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bh-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #99

Conformità: INDICE = Accettata; F3bh-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3bdChiudi; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

- F2…F3bg restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bh. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0072](PNT-0072-sottoinsieme-talec-f3bd-catena14.md),
  [PNT-0068](PNT-0068-sottoinsieme-talec-f3az-catena13.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/99
