---
pnt: 0092
titolo: "Sottoinsieme TALE F3bx — catena a diciannove operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/115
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
---

# PNT-0092 — Sottoinsieme TALE F3bx — catena a diciannove operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0092 |
| Titolo | Sottoinsieme TALE F3bx — catena a diciannove operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/115 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0091 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bx-codice: `talec.seed` catena 19 lit; oracolo `verifica-f3bx-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bt ([PNT-0088](PNT-0088-sottoinsieme-talec-f3bt-catena18.md))
con una catena a **diciannove** operandi letterali (nessun binding; peek su `F3btChiudi`).
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun nome in coda, nessun ventesimo.

## 3. Motivazione

### 3.1 Problema

F3bt ammette diciotto letterali. Il passo minimo successivo è un
diciannovesimo letterale (senza binding).


### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3btChiudi` → peek OP18 → `F3bxDopoDiciottesimoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Diciannovesimo nome | Separato (F3by+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bx)

1. programma F3bx → `talec` emette canone **42**;
2. F2…F3bw restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bx

Come F3bt.

### 5.3 Grammatica LL(1) F3bx

```text
ModuloF3bx ::= { Scarto } PeriodoCatena19 { Scarto }
PeriodoCatena19 ::= 'restituisce' LetteraleIntero (Op LetteraleIntero){18} '.'
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0088, con un letterale in più; overflow → SEMANTICA-001.

### 5.6 Programma canone F3bx

[`docs/normativa/vettori/exit42-lit-catena19.tale.txt`](../vettori/exit42-lit-catena19.tale.txt)

```text
restituisce 24 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3bx-tale`. Attuazione: `src/seed/talec.seed` (peek su `F3btChiudi`).

### 5.7 Diagnostiche

Eredita PNT-0016…0091.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bx in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bx-0 | Bozza + [#115](https://github.com/gpicchiarelli/TALE/issues/115) | **Fatto** |
| F3bx-1 | Vettori + `verifica-f3bx-tale` | **Fatto** |
| F3bx-norma | Accettazione PNT-0092 | **Chiuso** — Accettata |
| F3bx-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Solo letterali in coda a diciannove.
2. Path canone: `exit42-lit-catena19.tale.txt`.
3. Nomi e ventesimo+: fuori F3bx.

## 6. Proprietà

Garantite: estensione minima sul path F3bt; F2…F3bw ammessi.
Non garantite: diciannovesimo nome; parentesi; ventesimo+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bx-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #115

Conformità: INDICE = Accettata; F3bx-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3btChiudi; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bw restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bx. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0088](PNT-0088-sottoinsieme-talec-f3bt-catena18.md),
  [PNT-0091](PNT-0091-sottoinsieme-talec-f3bw-tre-sia-diciottesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/115
