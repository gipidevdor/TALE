---
pnt: 0102
titolo: "Sottoinsieme TALE F3ch — ventunesimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/125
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
---

# PNT-0102 — Sottoinsieme TALE F3ch — ventunesimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0102 |
| Titolo | Sottoinsieme TALE F3ch — ventunesimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/125 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0101 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ch-0/1/norma/codice: oracolo + Seed + prove |

## 2. Abstract

Questa proposta, in stato **Accettata**, estende F3cg ([PNT-0101](PNT-0101-sottoinsieme-talec-f3cg-ventunesimo-nome.md))
e F3cd ([PNT-0098](PNT-0098-sottoinsieme-talec-f3cd-due-sia-ventesimo-nome.md)) con un
**ventunesimo** operando che può essere **uno dei due** nomi bound. Associatività a sinistra;
M in **0…255**. Nessuna parentesi, nessun ventiduesimo, nessun terzo binding in coda.

## 3. Motivazione

### 3.1 Problema

F3cg ammette ventunesimo nome su un binding; F3cd ammette ventesimo su due. Manca il ventunesimo su due.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook `has_bind=2` su `F3cfDopoVentesimoOp` (env già threadato da F3cg).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tre binding | Separato (F3ci) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ch)

1. programma F3ch → `talec` emette canone **42**;
2. F2…F3cg restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3ch

Come F3cd + F3cg.

### 5.3 Grammatica LL(1) F3ch

```text
ModuloF3ch ::= Binding Binding { Scarto } PeriodoCatena21Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena21Nome ::= 'restituisce' Operando (Op Operando){20} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0101/0098; unbound → SEMANTICA-002; overflow → SEMANTICA-001; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3ch

[`docs/normativa/vettori/exit42-due-sia-catena21-nome.tale.txt`](../vettori/exit42-due-sia-catena21-nome.tale.txt)

Oracolo: `make verifica-f3ch-tale`. Seed: `AnalizzaTaleF3chConVentunesimoNome`.

### 5.7 Diagnostiche

Eredita PNT-0016…0101.

### 5.8 Gate codice

Accettata: F3ch in `talec.seed`. FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ch-0/1 | Bozza + vettori + oracolo | Chiusa |
| F3ch-norma | Accettazione PNT-0102 | **Questa tranche** |
| F3ch-codice | `talec` + prove | **Questa tranche** |

### 5.10 Decisioni chiuse

1. Due binding; ventunesimo = uno dei due nomi bound o letterale.
2. Path canone: `exit42-due-sia-catena21-nome.tale.txt`.
3. Tre binding e ventiduesimo+: fuori F3ch.

## 6. Proprietà

Garantite: estensione minima F3cg+F3cd; F2…F3cg ammessi.
Non garantite: tre binding; parentesi; ventiduesimo+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ch-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #125

Conformità: INDICE = Accettata; Seed con F3ch.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già threadato (F3cg); §5.8 host-primary |
| Confusione oracolo/talec | Oracolo ≠ talec |

## 9. Evoluzione e compatibilità

F2…F3cg restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ch (post-Accettata). Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0101](PNT-0101-sottoinsieme-talec-f3cg-ventunesimo-nome.md),
  [PNT-0098](PNT-0098-sottoinsieme-talec-f3cd-due-sia-ventesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/125
