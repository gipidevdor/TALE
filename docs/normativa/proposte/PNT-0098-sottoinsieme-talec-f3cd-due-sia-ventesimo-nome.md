---
pnt: 0098
titolo: "Sottoinsieme TALE F3cd — ventesimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/121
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
---

# PNT-0098 — Sottoinsieme TALE F3cd — ventesimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0098 |
| Titolo | Sottoinsieme TALE F3cd — ventesimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/121 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0097 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3cd-0/1/norma/codice: oracolo + Seed + prove |

## 2. Abstract

Questa proposta, in stato **Accettata**, estende F3cc ([PNT-0097](PNT-0097-sottoinsieme-talec-f3cc-ventesimo-nome.md))
e F3bz ([PNT-0094](PNT-0094-sottoinsieme-talec-f3bz-due-sia-diciannovesimo-nome.md)) con un
**ventesimo** operando che può essere **uno dei due** nomi bound. Associatività a sinistra;
M in **0…255**. Nessuna parentesi, nessun ventunesimo, nessun terzo binding in coda.

## 3. Motivazione

### 3.1 Problema

F3cc ammette ventesimo nome su un binding; F3bz ammette diciannovesimo su due.
Manca il ventesimo nome su due binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook `has_bind=2` su `F3cbDopoDiciannovesimoOp` (env già threadato da F3cc).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tre binding | Separato (F3ce) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3cd)

1. programma F3cd → `talec` emette canone **42**;
2. F2…F3cc restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3cd

Come F3bz + F3cc.

### 5.3 Grammatica LL(1) F3cd

```text
ModuloF3cd ::= Binding Binding { Scarto } PeriodoCatena20Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena20Nome ::= 'restituisce' Operando (Op Operando){19} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0097/0094; unbound → SEMANTICA-002; overflow → SEMANTICA-001; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3cd

[`docs/normativa/vettori/exit42-due-sia-catena20-nome.tale.txt`](../vettori/exit42-due-sia-catena20-nome.tale.txt)

Oracolo: `make verifica-f3cd-tale`. Seed: `AnalizzaTaleF3cdConVentesimoNome`.

### 5.7 Diagnostiche

Eredita PNT-0016…0097.

### 5.8 Gate codice

Accettata: F3cd in `talec.seed`. FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3cd-0/1 | Bozza + vettori + oracolo | Chiusa |
| F3cd-norma | Accettazione PNT-0098 | **Questa tranche** |
| F3cd-codice | `talec` + prove | **Questa tranche** |

### 5.10 Decisioni chiuse

1. Due binding; ventesimo = uno dei due nomi bound o letterale.
2. Path canone: `exit42-due-sia-catena20-nome.tale.txt`.
3. Tre binding e ventunesimo+: fuori F3cd.

## 6. Proprietà

Garantite: estensione minima F3cc+F3bz; F2…F3cc ammessi.
Non garantite: tre binding; parentesi; ventunesimo+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3cd-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #121

Conformità: INDICE = Accettata; Seed con F3cd.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già threadato (F3cc); §5.8 host-primary |
| Confusione oracolo/talec | Oracolo ≠ talec |

## 9. Evoluzione e compatibilità

F2…F3cc restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3cd (post-Accettata). Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0097](PNT-0097-sottoinsieme-talec-f3cc-ventesimo-nome.md),
  [PNT-0094](PNT-0094-sottoinsieme-talec-f3bz-due-sia-diciannovesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/121
