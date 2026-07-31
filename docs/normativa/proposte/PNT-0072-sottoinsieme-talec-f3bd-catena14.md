---
pnt: 0072
titolo: "Sottoinsieme TALE F3bd — catena a quattordici operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/95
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
---

# PNT-0072 — Sottoinsieme TALE F3bd — catena a quattordici operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0072 |
| Titolo | Sottoinsieme TALE F3bd — catena a quattordici operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/95 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0071 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bd-codice: `talec.seed` catena a 14; oracolo `verifica-f3bd-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3az ([PNT-0068](PNT-0068-sottoinsieme-talec-f3az-catena13.md))
con un **quattordicesimo** operando **letterale** e un tredicesimo operatore OP ∈ {`più`,
`meno`, `per`}, associatività **a sinistra**. M è sempre `LetteraleIntero` in
**0…255**. Nessuna parentesi, nessun quindicesimo operando, nessun quattordicesimo nome.

## 3. Motivazione

### 3.1 Problema

F3az…F3bc ammettono fino a tredici operandi. Il passo minimo successivo è un
quattordicesimo letterale in coda (come F3az su F3av).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3azChiudi` → peek OP → `F3bdDopoTredicesimoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quattordicesimo nome | Separato (F3be+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bd)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3bd (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3bc restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3bd

Come F3az.

### 5.3 Grammatica LL(1) F3bd

```text
ModuloF3bd ::= { Scarto } PeriodoCatena14 { Scarto }
PeriodoCatena14 ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: zero binding; quattordici letterali; tredici OP; niente quindicesimo.

### 5.4 Forma TALE-0 F3bd

Come PNT-0068, con un operando letterale in più.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001.

### 5.6 Programma canone F3bd

[`docs/normativa/vettori/exit42-lit-catena14.tale.txt`](../vettori/exit42-lit-catena14.tale.txt)

```text
restituisce 29 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3bd-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0071.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bd in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bd-0 | Bozza + [#95](https://github.com/gpicchiarelli/TALE/issues/95) | **Fatto** |
| F3bd-1 | Vettori + `verifica-f3bd-tale` | **Fatto** |
| F3bd-norma | Accettazione PNT-0072 | **Chiuso** — Accettata |
| F3bd-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Solo letterali in coda a quattordici.
2. Path canone: `exit42-lit-catena14.tale.txt`.
3. Nomi e quindici+: fuori F3bd.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3az.
- F2…F3bc restano ammessi.

### 6.2 Proprietà non garantite

- Quattordicesimo nome; parentesi; quindici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bd-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #95

Conformità: INDICE = Accettata; F3bd-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3azChiudi; §5.8 host-primary |

## 9. Evoluzione e compatibilità

- F2…F3bc restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bd. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0068](PNT-0068-sottoinsieme-talec-f3az-catena13.md),
  [PNT-0064](PNT-0064-sottoinsieme-talec-f3av-catena12.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/95
