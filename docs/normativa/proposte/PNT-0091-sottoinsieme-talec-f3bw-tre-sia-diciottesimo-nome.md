---
pnt: 0091
titolo: "Sottoinsieme TALE F3bw — diciottesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/114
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
---

# PNT-0091 — Sottoinsieme TALE F3bw — diciottesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0091 |
| Titolo | Sottoinsieme TALE F3bw — diciottesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/114 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0090 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bw-codice: `talec.seed` diciottesimo nome su 3 binding; oracolo `verifica-f3bw-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bv ([PNT-0090](PNT-0090-sottoinsieme-talec-f3bv-due-sia-diciottesimo-nome.md))
e F3bs ([PNT-0087](PNT-0087-sottoinsieme-talec-f3bs-tre-sia-diciassettesimo-nome.md)) con un
**diciottesimo** operando nome su **tre** binding `sia`.
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun diciannovesimo,
nessun quarto binding in coda.

## 3. Motivazione

### 3.1 Problema

F3bv ammette diciottesimo nome su due binding; F3bs ammette diciassettesimo su tre. Manca il diciottesimo nome su tre binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3btDopoDiciassettesimoOp` con `has_bind=3` (env già threadato da F3bu/F3bv).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quattro binding / diciotto+ | Fuori Onda F minima |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bw)

1. programma F3bw → `talec` emette canone **42**;
2. F2…F3bv restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bw

Come F3bv + F3bs.

### 5.3 Grammatica LL(1) F3bw

```text
ModuloF3bw ::= Binding Binding Binding { Scarto } PeriodoCatena18Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena18Nome ::= 'restituisce' Operando (Op Operando){17} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0090/0087; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3bw

[`docs/normativa/vettori/exit42-tre-sia-catena18-nome.tale.txt`](../vettori/exit42-tre-sia-catena18-nome.tale.txt)

Oracolo: `make verifica-f3bw-tale`. Attuazione: `src/seed/talec.seed` (`has_bind=3`).

### 5.7 Diagnostiche

Eredita PNT-0016…0090.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bw in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bw-0 | Bozza + [#114](https://github.com/gpicchiarelli/TALE/issues/114) | **Fatto** |
| F3bw-1 | Vettori + `verifica-f3bw-tale` | **Fatto** |
| F3bw-norma | Accettazione PNT-0091 | **Chiuso** — Accettata |
| F3bw-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Tre binding; diciottesimo = nome bound o letterale.
2. Path canone: `exit42-tre-sia-catena18-nome.tale.txt`.
3. Quattro binding e diciannove+: fuori F3bw.

## 6. Proprietà

Garantite: estensione minima F3bv+F3bs; F2…F3bv ammessi.
Non garantite: quattro binding; parentesi; diciannove+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bw-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #114

Conformità: INDICE = Accettata; F3bw-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit16; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bv restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bw. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0090](PNT-0090-sottoinsieme-talec-f3bv-due-sia-diciottesimo-nome.md),
  [PNT-0087](PNT-0087-sottoinsieme-talec-f3bs-tre-sia-diciassettesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/114
