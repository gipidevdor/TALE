---
pnt: 0100
titolo: "Sottoinsieme TALE F3cf — catena a ventuno operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/123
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
---

# PNT-0100 — Sottoinsieme TALE F3cf — catena a ventuno operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0100 |
| Titolo | Sottoinsieme TALE F3cf — catena a ventuno operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/123 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0099 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3cf-0/1/norma/codice: oracolo + Seed + prove |

## 2. Abstract

Questa proposta, in stato **Accettata**, estende F3cb ([PNT-0096](PNT-0096-sottoinsieme-talec-f3cb-catena20.md))
con una catena a **ventuno** operandi letterali (zero binding). Associatività a sinistra;
M in **0…255**. Nessuna parentesi, nessun ventiduesimo, nessun nome in coda.

## 3. Motivazione

### 3.1 Problema

F3cb ammette venti letterali; manca il ventunesimo letterale.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Peek su `F3cbChiudi` → OP20 → lit21 (parallelo F3bx→F3cb).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Ventunesimo nome | Separato (F3cg+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3cf)

1. programma F3cf → `talec` emette canone **42**;
2. F2…F3ce restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3cf

Come F3cb.

### 5.3 Grammatica LL(1) F3cf

```text
ModuloF3cf ::= PeriodoCatena21 { Scarto }
PeriodoCatena21 ::= 'restituisce' LetteraleIntero (Op LetteraleIntero){20} '.'
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0096; overflow → SEMANTICA-001.

### 5.6 Programma canone F3cf

[`docs/normativa/vettori/exit42-lit-catena21.tale.txt`](../vettori/exit42-lit-catena21.tale.txt)

Oracolo: `make verifica-f3cf-tale`. Seed: peek `F3cbOppureF3cf` / `F3cfChiudi`.

### 5.7 Diagnostiche

Eredita PNT-0016…0099.

### 5.8 Gate codice

Accettata: F3cf in `talec.seed`. FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3cf-0/1 | Bozza + vettori + oracolo | Chiusa |
| F3cf-norma | Accettazione PNT-0100 | **Questa tranche** |
| F3cf-codice | `talec` + prove | **Questa tranche** |

### 5.10 Decisioni chiuse

1. Zero binding; ventuno letterali.
2. Path canone: `exit42-lit-catena21.tale.txt`.
3. Nome e ventiduesimo+: fuori F3cf.

## 6. Proprietà

Garantite: estensione minima F3cb; F2…F3ce ammessi.
Non garantite: nomi; parentesi; ventiduesimo+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3cf-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #123

Conformità: INDICE = Accettata; Seed con F3cf.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su Chiudi esistente; §5.8 host-primary |
| Confusione oracolo/talec | Oracolo ≠ talec |

## 9. Evoluzione e compatibilità

F2…F3ce restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3cf (post-Accettata). Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0096](PNT-0096-sottoinsieme-talec-f3cb-catena20.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/123
