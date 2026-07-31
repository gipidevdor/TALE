---
pnt: 0078
titolo: "Sottoinsieme TALE F3bj — quindicesimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/101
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
---

# PNT-0078 — Sottoinsieme TALE F3bj — quindicesimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0078 |
| Titolo | Sottoinsieme TALE F3bj — quindicesimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/101 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0077 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bj-codice: `talec.seed` quindicesimo nome su 2 binding; oracolo `verifica-f3bj-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bi ([PNT-0077](PNT-0077-sottoinsieme-talec-f3bi-quindicesimo-nome.md))
e F3bf ([PNT-0074](PNT-0074-sottoinsieme-talec-f3bf-due-sia-quattordicesimo-nome.md)) con un
**quindicesimo** operando nome su **due** binding `sia`. Associatività a sinistra; M in
**0…255**. Nessuna parentesi, nessun sedicesimo, nessun terzo binding in coda.

## 3. Motivazione

### 3.1 Problema

F3bi ammette quindicesimo nome su un binding; F3bf ammette quattordicesimo su due.
Manca il quindicesimo nome su due binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bhDopoQuattordicesimoOp` con `has_bind=2`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tre binding | Separato (F3bk) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bj)

1. programma F3bj → `talec` emette canone **42**;
2. F2…F3bi restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bj

Come F3bf + F3bi.

### 5.3 Grammatica LL(1) F3bj

```text
ModuloF3bj ::= Binding Binding { Scarto } PeriodoCatena15Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena15Nome ::= 'restituisce' Operando (Op Operando){14} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0077/0074; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3bj

[`docs/normativa/vettori/exit42-due-sia-catena15-nome.tale.txt`](../vettori/exit42-due-sia-catena15-nome.tale.txt)

Oracolo: `make verifica-f3bj-tale`. Attuazione: `src/seed/talec.seed` (`has_bind=2`).

### 5.7 Diagnostiche

Eredita PNT-0016…0077.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bj in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bj-0 | Bozza + [#101](https://github.com/gpicchiarelli/TALE/issues/101) | **Fatto** |
| F3bj-1 | Vettori + `verifica-f3bj-tale` | **Fatto** |
| F3bj-norma | Accettazione PNT-0078 | **Chiuso** — Accettata |
| F3bj-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Due binding; quindicesimo = nome bound o letterale.
2. Path canone: `exit42-due-sia-catena15-nome.tale.txt`.
3. Tre binding e sedici+: fuori F3bj.

## 6. Proprietà

Garantite: estensione minima F3bf+F3bi; F2…F3bi ammessi.
Non garantite: tre binding; parentesi; sedici+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bj-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #101

Conformità: INDICE = Accettata; F3bj-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | `has_bind=2` su F3bhDopo; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bi restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bj. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0077](PNT-0077-sottoinsieme-talec-f3bi-quindicesimo-nome.md),
  [PNT-0074](PNT-0074-sottoinsieme-talec-f3bf-due-sia-quattordicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/101
