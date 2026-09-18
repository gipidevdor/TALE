---
pnt: 0103
titolo: "Sottoinsieme TALE F3ci — ventunesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/126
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
---

# PNT-0103 — Sottoinsieme TALE F3ci — ventunesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0103 |
| Titolo | Sottoinsieme TALE F3ci — ventunesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/126 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0102 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ci-0/1/norma/codice: oracolo + Seed + prove |

## 2. Abstract

Questa proposta, in stato **Accettata**, estende F3ch ([PNT-0102](PNT-0102-sottoinsieme-talec-f3ch-due-sia-ventunesimo-nome.md))
e F3ce ([PNT-0099](PNT-0099-sottoinsieme-talec-f3ce-tre-sia-ventesimo-nome.md)) con un
**ventunesimo** operando che può essere **uno dei tre** nomi bound. Associatività a sinistra;
M in **0…255**. Nessuna parentesi, nessun ventiduesimo.

## 3. Motivazione

### 3.1 Problema

F3ch ammette ventunesimo nome su due binding; F3ce ammette ventesimo su tre. Manca il ventunesimo su tre.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook `has_bind=3` su `F3cfDopoVentesimoOp` (env già threadato da F3cg).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena 22 | Separata (prossima onda letterali) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ci)

1. programma F3ci → `talec` emette canone **42**;
2. F2…F3ch restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3ci

Come F3ce + F3ch.

### 5.3 Grammatica LL(1) F3ci

```text
ModuloF3ci ::= Binding Binding Binding { Scarto } PeriodoCatena21Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena21Nome ::= 'restituisce' Operando (Op Operando){20} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0102/0099; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3ci

[`docs/normativa/vettori/exit42-tre-sia-catena21-nome.tale.txt`](../vettori/exit42-tre-sia-catena21-nome.tale.txt)

Oracolo: `make verifica-f3ci-tale`. Seed: `AnalizzaTaleF3ciConVentunesimoNome`.

### 5.7 Diagnostiche

Eredita PNT-0016…0102.

### 5.8 Gate codice

Accettata: F3ci in `talec.seed`. FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ci-0/1 | Bozza + vettori + oracolo | Chiusa |
| F3ci-norma | Accettazione PNT-0103 | **Questa tranche** |
| F3ci-codice | `talec` + prove | **Questa tranche** |

### 5.10 Decisioni chiuse

1. Tre binding; ventunesimo = uno dei tre nomi bound o letterale.
2. Path canone: `exit42-tre-sia-catena21-nome.tale.txt`.
3. Ventiduesimo+: fuori F3ci.

## 6. Proprietà

Garantite: estensione minima F3ch+F3ce; F2…F3ch ammessi.
Non garantite: parentesi; ventiduesimo+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ci-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #126

Conformità: INDICE = Accettata; Seed con F3ci.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già threadato (F3cg); §5.8 host-primary |
| Confusione oracolo/talec | Oracolo ≠ talec |

## 9. Evoluzione e compatibilità

F2…F3ch restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ci (post-Accettata). Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0102](PNT-0102-sottoinsieme-talec-f3ch-due-sia-ventunesimo-nome.md),
  [PNT-0099](PNT-0099-sottoinsieme-talec-f3ce-tre-sia-ventesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/126
