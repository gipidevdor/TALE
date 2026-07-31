---
pnt: 0079
titolo: "Sottoinsieme TALE F3bk — quindicesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/102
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
---

# PNT-0079 — Sottoinsieme TALE F3bk — quindicesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0079 |
| Titolo | Sottoinsieme TALE F3bk — quindicesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/102 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0078 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bk-codice: `talec.seed` quindicesimo nome su 3 binding; oracolo `verifica-f3bk-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bj ([PNT-0078](PNT-0078-sottoinsieme-talec-f3bj-due-sia-quindicesimo-nome.md))
e F3bg ([PNT-0075](PNT-0075-sottoinsieme-talec-f3bg-tre-sia-quattordicesimo-nome.md)) con un
**quindicesimo** operando nome su **tre** binding `sia`. Associatività a sinistra; M in
**0…255**. Nessuna parentesi, nessun sedicesimo.

## 3. Motivazione

### 3.1 Problema

F3bj ammette quindicesimo nome su due binding; F3bg ammette quattordicesimo su tre.
Manca il quindicesimo nome su tre binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bhDopoQuattordicesimoOp` con `has_bind=3`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Sedicesimo operando | Fuori F3bk (prossima catena letterali) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bk)

1. programma F3bk → `talec` emette canone **42**;
2. F2…F3bj restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bk

Come F3bg + F3bj.

### 5.3 Grammatica LL(1) F3bk

```text
ModuloF3bk ::= Binding Binding Binding { Scarto } PeriodoCatena15Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena15Nome ::= 'restituisce' Operando (Op Operando){14} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0078/0075; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3bk

[`docs/normativa/vettori/exit42-tre-sia-catena15-nome.tale.txt`](../vettori/exit42-tre-sia-catena15-nome.tale.txt)

Oracolo: `make verifica-f3bk-tale`. Attuazione: `src/seed/talec.seed` (`has_bind=3`).

### 5.7 Diagnostiche

Eredita PNT-0016…0078.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bk in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bk-0 | Bozza + [#102](https://github.com/gpicchiarelli/TALE/issues/102) | **Fatto** |
| F3bk-1 | Vettori + `verifica-f3bk-tale` | **Fatto** |
| F3bk-norma | Accettazione PNT-0079 | **Chiuso** — Accettata |
| F3bk-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Tre binding; quindicesimo = nome bound o letterale.
2. Path canone: `exit42-tre-sia-catena15-nome.tale.txt`.
3. Sedici+: fuori F3bk.

## 6. Proprietà

Garantite: estensione minima F3bg+F3bj; F2…F3bj ammessi.
Non garantite: parentesi; sedici+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bk-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #102

Conformità: INDICE = Accettata; F3bk-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | `has_bind=3` su F3bhDopo; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bj restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bk. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0078](PNT-0078-sottoinsieme-talec-f3bj-due-sia-quindicesimo-nome.md),
  [PNT-0075](PNT-0075-sottoinsieme-talec-f3bg-tre-sia-quattordicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/102
