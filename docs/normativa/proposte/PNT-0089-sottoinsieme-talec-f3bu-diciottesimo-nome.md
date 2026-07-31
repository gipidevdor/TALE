---
pnt: 0089
titolo: "Sottoinsieme TALE F3bu — diciottesimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/112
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
---

# PNT-0089 — Sottoinsieme TALE F3bu — diciottesimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0089 |
| Titolo | Sottoinsieme TALE F3bu — diciottesimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/112 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0088 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bu-codice: `talec.seed` diciottesimo nome; oracolo `verifica-f3bu-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bt ([PNT-0088](PNT-0088-sottoinsieme-talec-f3bt-catena18.md))
e F3bq ([PNT-0085](PNT-0085-sottoinsieme-talec-f3bq-diciassettesimo-nome.md)) con un
**diciottesimo** operando che può essere il **nome** del binding `sia` (un solo binding).
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun diciannovesimo,
nessun secondo binding in coda.

## 3. Motivazione

### 3.1 Problema

F3bt ammette diciotto letterali; F3bq ammette diciassettesimo nome. Manca il diciottesimo nome su un binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3btDopoDiciassettesimoOp` con `has_bind=1` (env threadato anche sul path lit17 → peek OP17).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Due/tre binding | Separati (F3bv/F3bw) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bu)

1. programma F3bu → `talec` emette canone **42**;
2. F2…F3bt restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bu

Come F3bq + F3bt.

### 5.3 Grammatica LL(1) F3bu

```text
ModuloF3bu ::= Binding { Scarto } PeriodoCatena18Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena18Nome ::= 'restituisce' Operando (Op Operando){17} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0088/0085; unbound → SEMANTICA-002; overflow → SEMANTICA-001.

### 5.6 Programma canone F3bu

[`docs/normativa/vettori/exit42-sia-catena18-nome.tale.txt`](../vettori/exit42-sia-catena18-nome.tale.txt)

Oracolo: `make verifica-f3bu-tale`. Attuazione: `src/seed/talec.seed` (env su lit17; `has_bind=1`).

### 5.7 Diagnostiche

Eredita PNT-0016…0088.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bu in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bu-0 | Bozza + [#112](https://github.com/gpicchiarelli/TALE/issues/112) | **Fatto** |
| F3bu-1 | Vettori + `verifica-f3bu-tale` | **Fatto** |
| F3bu-norma | Accettazione PNT-0089 | **Chiuso** — Accettata |
| F3bu-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Un solo binding; diciottesimo = nome bound o letterale.
2. Path canone: `exit42-sia-catena18-nome.tale.txt`.
3. Due/tre binding e diciannove+: fuori F3bu.

## 6. Proprietà

Garantite: estensione minima F3bq+F3bt; F2…F3bt ammessi.
Non garantite: due/tre binding; parentesi; diciannove+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bu-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #112

Conformità: INDICE = Accettata; F3bu-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit17; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bt restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bu. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0088](PNT-0088-sottoinsieme-talec-f3bt-catena18.md),
  [PNT-0085](PNT-0085-sottoinsieme-talec-f3bq-diciassettesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/112
