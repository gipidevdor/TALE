---
pnt: 0083
titolo: "Sottoinsieme TALE F3bo — sedicesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/106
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
---

# PNT-0083 — Sottoinsieme TALE F3bo — sedicesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0083 |
| Titolo | Sottoinsieme TALE F3bo — sedicesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/106 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0082 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bo-codice: `talec.seed` sedicesimo nome su 3 binding; oracolo `verifica-f3bo-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bn ([PNT-0082](PNT-0082-sottoinsieme-talec-f3bn-due-sia-sedicesimo-nome.md))
e F3bk ([PNT-0079](PNT-0079-sottoinsieme-talec-f3bk-tre-sia-quindicesimo-nome.md)) con un
**sedicesimo** operando nome su **tre** binding `sia`. Associatività a sinistra; M in
**0…255**. Nessuna parentesi, nessun diciassettesimo.

## 3. Motivazione

### 3.1 Problema

F3bn ammette sedicesimo nome su due binding; F3bk ammette quindicesimo su tre. Manca il sedicesimo nome su tre binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3blDopoQuindicesimoOp` con `has_bind=3`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Diciassette letterali | Prossima catena (F3bp+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bo)

1. programma F3bo → `talec` emette canone **42**;
2. F2…F3bn restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bo

Come F3bk + F3bn.

### 5.3 Grammatica LL(1) F3bo

```text
ModuloF3bo ::= Binding Binding Binding { Scarto } PeriodoCatena16Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena16Nome ::= 'restituisce' Operando (Op Operando){15} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0082/0079; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3bo

[`docs/normativa/vettori/exit42-tre-sia-catena16-nome.tale.txt`](../vettori/exit42-tre-sia-catena16-nome.tale.txt)

Oracolo: `make verifica-f3bo-tale`. Attuazione: `src/seed/talec.seed` (`has_bind=3`).

### 5.7 Diagnostiche

Eredita PNT-0016…0082.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bo in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bo-0 | Bozza + [#106](https://github.com/gpicchiarelli/TALE/issues/106) | **Fatto** |
| F3bo-1 | Vettori + `verifica-f3bo-tale` | **Fatto** |
| F3bo-norma | Accettazione PNT-0083 | **Chiuso** — Accettata |
| F3bo-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Tre binding; sedicesimo = nome bound o letterale.
2. Path canone: `exit42-tre-sia-catena16-nome.tale.txt`.
3. Diciassette+: fuori F3bo.

## 6. Proprietà

Garantite: estensione minima F3bk+F3bn; F2…F3bn ammessi.
Non garantite: parentesi; diciassette+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bo-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #106

Conformità: INDICE = Accettata; F3bo-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | `has_bind=3` su F3blDopo; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bn restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bo. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0082](PNT-0082-sottoinsieme-talec-f3bn-due-sia-sedicesimo-nome.md),
  [PNT-0079](PNT-0079-sottoinsieme-talec-f3bk-tre-sia-quindicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/106
