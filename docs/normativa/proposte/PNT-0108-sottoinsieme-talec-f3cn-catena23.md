---
pnt: 0108
titolo: "Sottoinsieme TALE F3cn — catena a ventitré operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/131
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
  - 0107
---

# PNT-0108 — Sottoinsieme TALE F3cn — catena a ventitré operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0108 |
| Titolo | Sottoinsieme TALE F3cn — catena a ventitré operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/131 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0107 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3cn-0/1/norma/codice: oracolo + Seed + prove |

## 2. Abstract

Questa proposta, in stato **Accettata**, estende F3cj ([PNT-0104](PNT-0104-sottoinsieme-talec-f3cj-catena22.md))
con una catena a **ventitré** operandi letterali (zero binding). Associatività a sinistra;
M in **0…255**. Nessuna parentesi, nessun ventiquattresimo, nessun nome in coda.

## 3. Motivazione

### 3.1 Problema

F3cj ammette ventidue letterali; manca il ventitreesimo letterale.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Peek su `F3cjChiudi` → OP22 → lit23 (parallelo F3cf→F3cj).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Ventitreesimo nome | Separato (F3co+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3cn)

1. programma F3cn → `talec` emette canone **42**;
2. F2…F3cm restano ammessi; nessun bump C2 silenzioso.

### 5.3 Grammatica LL(1) F3cn

```text
ModuloF3cn ::= PeriodoCatena23 { Scarto }
PeriodoCatena23 ::= 'restituisce' LetteraleIntero (Op LetteraleIntero){22} '.'
Op ::= 'più' | 'meno' | 'per'
```

### 5.6 Programma canone F3cn

[`docs/normativa/vettori/exit42-lit-catena23.tale.txt`](../vettori/exit42-lit-catena23.tale.txt)

Oracolo: `make verifica-f3cn-tale`. Seed: peek `F3cjOppureF3cn` / `F3cnChiudi`.

### 5.8 Gate codice

Accettata: F3cn in `talec.seed`. FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3cn-norma/codice | Accettazione + Seed + prove | **Questa tranche** |

### 5.10 Decisioni chiuse

1. Zero binding; ventitré letterali.
2. Path canone: `exit42-lit-catena23.tale.txt`.
3. Nome e ventiquattresimo+: fuori F3cn.

## 7. Verifica

- [x] Oracolo `verifica-f3cn-tale` + vettori
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #131

Conformità: INDICE = Accettata; Seed con F3cn.

## 12. Riferimenti

- [PNT-0104](PNT-0104-sottoinsieme-talec-f3cj-catena22.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/131
