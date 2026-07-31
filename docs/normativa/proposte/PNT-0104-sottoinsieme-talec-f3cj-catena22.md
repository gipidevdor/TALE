---
pnt: 0104
titolo: "Sottoinsieme TALE F3cj — catena a ventidue operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/127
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
---

# PNT-0104 — Sottoinsieme TALE F3cj — catena a ventidue operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0104 |
| Titolo | Sottoinsieme TALE F3cj — catena a ventidue operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/127 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0103 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3cj-0/1/norma/codice: oracolo + Seed + prove |

## 2. Abstract

Questa proposta, in stato **Accettata**, estende F3cf ([PNT-0100](PNT-0100-sottoinsieme-talec-f3cf-catena21.md))
con una catena a **ventidue** operandi letterali (zero binding). Associatività a sinistra;
M in **0…255**. Nessuna parentesi, nessun ventitreesimo, nessun nome in coda.

## 3. Motivazione

### 3.1 Problema

F3cf ammette ventuno letterali; manca il ventiduesimo letterale.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Peek su `F3cfChiudi` → OP21 → lit22 (parallelo F3cb→F3cf).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Ventiduesimo nome | Separato (F3ck+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3cj)

1. programma F3cj → `talec` emette canone **42**;
2. F2…F3ci restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3cj

Come F3cf.

### 5.3 Grammatica LL(1) F3cj

```text
ModuloF3cj ::= PeriodoCatena22 { Scarto }
PeriodoCatena22 ::= 'restituisce' LetteraleIntero (Op LetteraleIntero){21} '.'
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0100; overflow → SEMANTICA-001.

### 5.6 Programma canone F3cj

[`docs/normativa/vettori/exit42-lit-catena22.tale.txt`](../vettori/exit42-lit-catena22.tale.txt)

Oracolo: `make verifica-f3cj-tale`. Seed: peek `F3cfOppureF3cj` / `F3cjChiudi`.

### 5.7 Diagnostiche

Eredita PNT-0016…0103.

### 5.8 Gate codice

Accettata: F3cj in `talec.seed`. FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3cj-0/1 | Bozza + vettori + oracolo | Chiusa |
| F3cj-norma | Accettazione PNT-0104 | **Questa tranche** |
| F3cj-codice | `talec` + prove | **Questa tranche** |

### 5.10 Decisioni chiuse

1. Zero binding; ventidue letterali.
2. Path canone: `exit42-lit-catena22.tale.txt`.
3. Nome e ventitreesimo+: fuori F3cj.

## 6. Proprietà

Garantite: estensione minima F3cf; F2…F3ci ammessi.
Non garantite: nomi; parentesi; ventitreesimo+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3cj-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #127

Conformità: INDICE = Accettata; Seed con F3cj.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su Chiudi esistente; §5.8 host-primary |
| Confusione oracolo/talec | Oracolo ≠ talec |

## 9. Evoluzione e compatibilità

F2…F3ci restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3cj (post-Accettata). Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0100](PNT-0100-sottoinsieme-talec-f3cf-catena21.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/127
