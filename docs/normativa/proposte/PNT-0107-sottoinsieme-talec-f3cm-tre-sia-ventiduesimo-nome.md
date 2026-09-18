---
pnt: 0107
titolo: "Sottoinsieme TALE F3cm — ventiduesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/130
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
  - 0084
  - 0085
  - 0086
  - 0087
  - 0088
  - 0089
  - 0090
  - 0091
  - 0092
  - 0093
  - 0094
  - 0095
  - 0096
  - 0097
  - 0098
  - 0099
  - 0100
  - 0101
  - 0102
  - 0103
  - 0104
  - 0105
  - 0106
---

# PNT-0107 — Sottoinsieme TALE F3cm — ventiduesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0107 |
| Titolo | Sottoinsieme TALE F3cm — ventiduesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/130 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0106 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3cm-0/1/norma/codice: oracolo + Seed + prove |

## 2. Abstract

Questa proposta, in stato **Accettata**, estende F3cl ([PNT-0106](PNT-0106-sottoinsieme-talec-f3cl-due-sia-ventiduesimo-nome.md))
e F3ci ([PNT-0103](PNT-0103-sottoinsieme-talec-f3ci-tre-sia-ventunesimo-nome.md)) con un
**ventiduesimo** operando che può essere **uno dei tre** nomi bound.

## 3. Motivazione

### 3.1 Problema

F3cl ammette ventiduesimo nome su due binding; F3ci ammette ventunesimo su tre. Manca il ventiduesimo su tre.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook `has_bind=3` su `F3cjDopoVentunesimoOp` (env già threadato da F3ck).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena 23 | Separata (prossima onda letterali) |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3cm)

1. programma F3cm → `talec` emette canone **42**;
2. F2…F3cl restano ammessi.

### 5.3 Grammatica LL(1) F3cm

```text
ModuloF3cm ::= Binding Binding Binding { Scarto } PeriodoCatena22Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena22Nome ::= 'restituisce' Operando (Op Operando){21} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.6 Programma canone F3cm

[`docs/normativa/vettori/exit42-tre-sia-catena22-nome.tale.txt`](../vettori/exit42-tre-sia-catena22-nome.tale.txt)

Oracolo: `make verifica-f3cm-tale`. Seed: `AnalizzaTaleF3cmConVentiduesimoNome`.

### 5.8 Gate codice

Accettata: F3cm in `talec.seed`. FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3cm-norma/codice | Accettazione + Seed + prove | **Questa tranche** |

### 5.10 Decisioni chiuse

1. Tre binding; ventiduesimo = uno dei tre nomi bound o letterale.
2. Path canone: `exit42-tre-sia-catena22-nome.tale.txt`.

## 7. Verifica

- [x] Oracolo `verifica-f3cm-tale` + vettori
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #130

Conformità: INDICE = Accettata; Seed con F3cm.

## 12. Riferimenti

- [PNT-0106](PNT-0106-sottoinsieme-talec-f3cl-due-sia-ventiduesimo-nome.md),
  [PNT-0103](PNT-0103-sottoinsieme-talec-f3ci-tre-sia-ventunesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/130
