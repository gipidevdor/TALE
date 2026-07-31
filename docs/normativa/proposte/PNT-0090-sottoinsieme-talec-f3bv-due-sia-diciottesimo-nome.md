---
pnt: 0090
titolo: "Sottoinsieme TALE F3bv — diciottesimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/113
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
---

# PNT-0090 — Sottoinsieme TALE F3bv — diciottesimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0090 |
| Titolo | Sottoinsieme TALE F3bv — diciottesimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/113 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0089 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bv-codice: `talec.seed` diciottesimo nome su 2 binding; oracolo `verifica-f3bv-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bu ([PNT-0089](PNT-0089-sottoinsieme-talec-f3bu-diciottesimo-nome.md))
e F3br ([PNT-0086](PNT-0086-sottoinsieme-talec-f3br-due-sia-diciassettesimo-nome.md)) con un
**diciottesimo** operando nome su **due** binding `sia`.
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun diciannovesimo,
nessun terzo binding in coda.

## 3. Motivazione

### 3.1 Problema

F3bu ammette diciottesimo nome su un binding; F3br ammette diciassettesimo su due. Manca il diciottesimo nome su due binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3btDopoDiciassettesimoOp` con `has_bind=2` (env già threadato da F3bu).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tre binding | Separato (F3bw) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bv)

1. programma F3bv → `talec` emette canone **42**;
2. F2…F3bu restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bv

Come F3bu + F3br.

### 5.3 Grammatica LL(1) F3bv

```text
ModuloF3bv ::= Binding Binding { Scarto } PeriodoCatena18Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena18Nome ::= 'restituisce' Operando (Op Operando){17} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0089/0086; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3bv

[`docs/normativa/vettori/exit42-due-sia-catena18-nome.tale.txt`](../vettori/exit42-due-sia-catena18-nome.tale.txt)

Oracolo: `make verifica-f3bv-tale`. Attuazione: `src/seed/talec.seed` (`has_bind=2`).

### 5.7 Diagnostiche

Eredita PNT-0016…0089.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bv in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bv-0 | Bozza + [#113](https://github.com/gpicchiarelli/TALE/issues/113) | **Fatto** |
| F3bv-1 | Vettori + `verifica-f3bv-tale` | **Fatto** |
| F3bv-norma | Accettazione PNT-0090 | **Chiuso** — Accettata |
| F3bv-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Due binding; diciottesimo = nome bound o letterale.
2. Path canone: `exit42-due-sia-catena18-nome.tale.txt`.
3. Tre binding e diciannove+: fuori F3bv.

## 6. Proprietà

Garantite: estensione minima F3bu+F3br; F2…F3bu ammessi.
Non garantite: tre binding; parentesi; diciannove+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bv-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #113

Conformità: INDICE = Accettata; F3bv-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit16; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bu restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bv. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0084](PNT-0084-sottoinsieme-talec-f3bp-catena17.md),
  [PNT-0081](PNT-0081-sottoinsieme-talec-f3bm-sedicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/108
