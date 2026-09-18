---
pnt: 0068
titolo: "Sottoinsieme TALE F3az — catena a tredici operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/91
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
---

# PNT-0068 — Sottoinsieme TALE F3az — catena a tredici operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0068 |
| Titolo | Sottoinsieme TALE F3az — catena a tredici operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/91 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0067 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3az-codice: `talec.seed` catena a 13; oracolo `verifica-f3az-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3av ([PNT-0064](PNT-0064-sottoinsieme-talec-f3av-catena12.md))
con un **tredicesimo** operando **letterale** e un dodicesimo operatore OP ∈ {`più`,
`meno`, `per`}, associatività **a sinistra**. M è sempre `LetteraleIntero` in
**0…255**. Nessuna parentesi, nessun quattordicesimo operando, nessun tredicesimo nome.

## 3. Motivazione

### 3.1 Problema

F3av…F3ay fissano al più dodici operandi. Serve lo stesso passo minimo verso
catene a tredici, partendo dai soli letterali (come F3av rispetto a F3ar).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook sulla chiusura F3av (`F3avChiudi` → `F3avOppureF3az`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tredicesimo nome | Separato (dopo F3az) |
| Parentesi | Fuori scope Onda F minima |
| Alzare FILE_CAP seed-vm | Separato; host-primary per ora |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3az)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3az (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ay restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3az

Come F3av (PNT-0064 §5.2).

### 5.3 Grammatica LL(1) F3az

```text
ModuloF3az ::= { Scarto } PeriodoCatena13 { Scarto }
PeriodoCatena13 ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: zero binding; esattamente **tredici** letterali; dodici OP; niente quattordicesimo.

### 5.4 Forma TALE-0 F3az

Come PNT-0064, con dodicesimo OP e tredicesimo letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001.

### 5.6 Programma canone F3az

[`docs/normativa/vettori/exit42-lit-catena13.tale.txt`](../vettori/exit42-lit-catena13.tale.txt)

```text
restituisce 30 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3az-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0067.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3az in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3az-0 | Bozza + [#91](https://github.com/gpicchiarelli/TALE/issues/91) | **Fatto** |
| F3az-1 | Vettori + `verifica-f3az-tale` | **Fatto** |
| F3az-norma | Accettazione PNT-0068 | **Chiuso** — Accettata |
| F3az-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Tredici letterali; dodici OP; zero binding in canone.
2. Path canone: `exit42-lit-catena13.tale.txt`.
3. Tredicesimo nome e quattordici+: fuori F3az.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3av letterali.
- F2…F3ay restano ammessi.

### 6.2 Proprietà non garantite

- Tredicesimo nome; parentesi; quattordici+; parità C2; FILE_CAP illimitato.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3az-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #91

Conformità: INDICE = Accettata; F3az-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3avChiudi; §5.8 host-primary |

## 9. Evoluzione e compatibilità

- F2…F3ay restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3az. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0064](PNT-0064-sottoinsieme-talec-f3av-catena12.md),
  [PNT-0067](PNT-0067-sottoinsieme-talec-f3ay-tre-sia-dodicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/91
