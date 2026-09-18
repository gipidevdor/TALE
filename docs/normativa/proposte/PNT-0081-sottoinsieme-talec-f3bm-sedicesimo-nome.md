---
pnt: 0081
titolo: "Sottoinsieme TALE F3bm — sedicesimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/104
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
---

# PNT-0081 — Sottoinsieme TALE F3bm — sedicesimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0081 |
| Titolo | Sottoinsieme TALE F3bm — sedicesimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/104 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0080 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bm-codice: `talec.seed` sedicesimo nome; oracolo `verifica-f3bm-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bl ([PNT-0080](PNT-0080-sottoinsieme-talec-f3bl-catena16.md))
e F3bi ([PNT-0077](PNT-0077-sottoinsieme-talec-f3bi-quindicesimo-nome.md)) con un
**sedicesimo** operando che può essere il **nome** del binding `sia` (un solo binding).
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun diciassettesimo,
nessun secondo binding in coda.

## 3. Motivazione

### 3.1 Problema

F3bl ammette sedici letterali; F3bi ammette quindicesimo nome. Manca il sedicesimo nome su un binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3blDopoQuindicesimoOp` con `has_bind=1` (env threadato anche sul path lit15 → peek OP15).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Due/tre binding | Separati (F3bn/F3bo) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bm)

1. programma F3bm → `talec` emette canone **42**;
2. F2…F3bl restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bm

Come F3bi + F3bl.

### 5.3 Grammatica LL(1) F3bm

```text
ModuloF3bm ::= Binding { Scarto } PeriodoCatena16Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena16Nome ::= 'restituisce' Operando (Op Operando){15} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0080/0077; unbound → SEMANTICA-002; overflow → SEMANTICA-001.

### 5.6 Programma canone F3bm

[`docs/normativa/vettori/exit42-sia-catena16-nome.tale.txt`](../vettori/exit42-sia-catena16-nome.tale.txt)

Oracolo: `make verifica-f3bm-tale`. Attuazione: `src/seed/talec.seed` (env su lit15; `has_bind=1`).

### 5.7 Diagnostiche

Eredita PNT-0016…0080.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bm in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bm-0 | Bozza + [#104](https://github.com/gpicchiarelli/TALE/issues/104) | **Fatto** |
| F3bm-1 | Vettori + `verifica-f3bm-tale` | **Fatto** |
| F3bm-norma | Accettazione PNT-0081 | **Chiuso** — Accettata |
| F3bm-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Un solo binding; sedicesimo = nome bound o letterale.
2. Path canone: `exit42-sia-catena16-nome.tale.txt`.
3. Due/tre binding e diciassette+: fuori F3bm.

## 6. Proprietà

Garantite: estensione minima F3bi+F3bl; F2…F3bl ammessi.
Non garantite: due/tre binding; parentesi; diciassette+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bm-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #104

Conformità: INDICE = Accettata; F3bm-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit15; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bl restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bm. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0080](PNT-0080-sottoinsieme-talec-f3bl-catena16.md),
  [PNT-0077](PNT-0077-sottoinsieme-talec-f3bi-quindicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/104
