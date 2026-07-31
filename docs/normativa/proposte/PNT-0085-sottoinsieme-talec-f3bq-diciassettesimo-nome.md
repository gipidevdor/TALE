---
pnt: 0085
titolo: "Sottoinsieme TALE F3bq — diciassettesimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/108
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
---

# PNT-0085 — Sottoinsieme TALE F3bq — diciassettesimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0085 |
| Titolo | Sottoinsieme TALE F3bq — diciassettesimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/108 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0084 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bq-codice: `talec.seed` diciassettesimo nome; oracolo `verifica-f3bq-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bp ([PNT-0084](PNT-0084-sottoinsieme-talec-f3bp-catena17.md))
e F3bm ([PNT-0081](PNT-0081-sottoinsieme-talec-f3bm-sedicesimo-nome.md)) con un
**diciassettesimo** operando che può essere il **nome** del binding `sia` (un solo binding).
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun diciottesimo,
nessun secondo binding in coda.

## 3. Motivazione

### 3.1 Problema

F3bp ammette diciassette letterali; F3bm ammette sedicesimo nome. Manca il diciassettesimo nome su un binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bpDopoSedicesimoOp` con `has_bind=1` (env threadato anche sul path lit16 → peek OP16).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Due/tre binding | Separati (F3br/F3bs) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bq)

1. programma F3bq → `talec` emette canone **42**;
2. F2…F3bp restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bq

Come F3bm + F3bp.

### 5.3 Grammatica LL(1) F3bq

```text
ModuloF3bq ::= Binding { Scarto } PeriodoCatena17Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena17Nome ::= 'restituisce' Operando (Op Operando){16} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0084/0081; unbound → SEMANTICA-002; overflow → SEMANTICA-001.

### 5.6 Programma canone F3bq

[`docs/normativa/vettori/exit42-sia-catena17-nome.tale.txt`](../vettori/exit42-sia-catena17-nome.tale.txt)

Oracolo: `make verifica-f3bq-tale`. Attuazione: `src/seed/talec.seed` (env su lit16; `has_bind=1`).

### 5.7 Diagnostiche

Eredita PNT-0016…0084.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bq in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bq-0 | Bozza + [#108](https://github.com/gpicchiarelli/TALE/issues/108) | **Fatto** |
| F3bq-1 | Vettori + `verifica-f3bq-tale` | **Fatto** |
| F3bq-norma | Accettazione PNT-0085 | **Chiuso** — Accettata |
| F3bq-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Un solo binding; diciassettesimo = nome bound o letterale.
2. Path canone: `exit42-sia-catena17-nome.tale.txt`.
3. Due/tre binding e diciotto+: fuori F3bq.

## 6. Proprietà

Garantite: estensione minima F3bm+F3bp; F2…F3bp ammessi.
Non garantite: due/tre binding; parentesi; diciotto+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bq-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #108

Conformità: INDICE = Accettata; F3bq-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit16; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bp restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bq. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0084](PNT-0084-sottoinsieme-talec-f3bp-catena17.md),
  [PNT-0081](PNT-0081-sottoinsieme-talec-f3bm-sedicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/108
