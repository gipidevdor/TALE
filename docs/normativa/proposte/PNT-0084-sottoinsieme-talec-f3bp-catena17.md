---
pnt: 0084
titolo: "Sottoinsieme TALE F3bp — catena a diciassette operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/107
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
  - 0076
  - 0077
  - 0078
  - 0079
  - 0080
  - 0081
  - 0082
  - 0083
---

# PNT-0084 — Sottoinsieme TALE F3bp — catena a diciassette operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0084 |
| Titolo | Sottoinsieme TALE F3bp — catena a diciassette operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/107 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0083 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bp-codice: `talec.seed` catena a 17; oracolo `verifica-f3bp-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bl ([PNT-0080](PNT-0080-sottoinsieme-talec-f3bl-catena16.md))
con un **diciassettesimo** operando **letterale** e un sedicesimo OP ∈ {`più`, `meno`, `per`},
associatività **a sinistra**. M in **0…255**. Nessuna parentesi, nessun diciottesimo,
nessun diciassettesimo nome.

## 3. Motivazione

### 3.1 Problema

F3bl…F3bo ammettono fino a sedici operandi. Il passo minimo successivo è un
diciassettesimo letterale in coda (come F3bl su F3bh).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3blChiudi` → peek OP → `F3bpDopoSedicesimoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Diciassettesimo nome | Separato (F3bq+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bp)

1. programma F3bp → `talec` emette canone **42**;
2. F2…F3bo restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bp

Come F3bl.

### 5.3 Grammatica LL(1) F3bp

```text
ModuloF3bp ::= { Scarto } PeriodoCatena17 { Scarto }
PeriodoCatena17 ::= 'restituisce' LetteraleIntero (Op LetteraleIntero){16} '.'
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0080, con un letterale in più; overflow → SEMANTICA-001.

### 5.6 Programma canone F3bp

[`docs/normativa/vettori/exit42-lit-catena17.tale.txt`](../vettori/exit42-lit-catena17.tale.txt)

```text
restituisce 26 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3bp-tale`. Attuazione: `src/seed/talec.seed` (peek su `F3blChiudi`).

### 5.7 Diagnostiche

Eredita PNT-0016…0083.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bp in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bp-0 | Bozza + [#107](https://github.com/gpicchiarelli/TALE/issues/107) | **Fatto** |
| F3bp-1 | Vettori + `verifica-f3bp-tale` | **Fatto** |
| F3bp-norma | Accettazione PNT-0084 | **Chiuso** — Accettata |
| F3bp-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Solo letterali in coda a diciassette.
2. Path canone: `exit42-lit-catena17.tale.txt`.
3. Nomi e diciotto+: fuori F3bp.

## 6. Proprietà

Garantite: estensione minima sul path F3bl; F2…F3bo ammessi.
Non garantite: diciassettesimo nome; parentesi; diciotto+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bp-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #107

Conformità: INDICE = Accettata; F3bp-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3blChiudi; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bo restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bp. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0080](PNT-0080-sottoinsieme-talec-f3bl-catena16.md),
  [PNT-0076](PNT-0076-sottoinsieme-talec-f3bh-catena15.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/107
