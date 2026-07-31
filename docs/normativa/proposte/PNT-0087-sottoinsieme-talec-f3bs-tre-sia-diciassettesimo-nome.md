---
pnt: 0087
titolo: "Sottoinsieme TALE F3bs — diciassettesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/110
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
---

# PNT-0087 — Sottoinsieme TALE F3bs — diciassettesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0087 |
| Titolo | Sottoinsieme TALE F3bs — diciassettesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/110 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0086 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bs-codice: `talec.seed` diciassettesimo nome su 3 binding; oracolo `verifica-f3bs-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3br ([PNT-0086](PNT-0086-sottoinsieme-talec-f3br-due-sia-diciassettesimo-nome.md))
e F3bo ([PNT-0083](PNT-0083-sottoinsieme-talec-f3bo-tre-sia-sedicesimo-nome.md)) con un
**diciassettesimo** operando nome su **tre** binding `sia`.
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun diciottesimo,
nessun quarto binding in coda.

## 3. Motivazione

### 3.1 Problema

F3br ammette diciassettesimo nome su due binding; F3bo ammette sedicesimo su tre. Manca il diciassettesimo nome su tre binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bpDopoSedicesimoOp` con `has_bind=3` (env già threadato da F3bq/F3br).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quattro binding / diciotto+ | Fuori Onda F minima |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bs)

1. programma F3bs → `talec` emette canone **42**;
2. F2…F3br restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bs

Come F3br + F3bo.

### 5.3 Grammatica LL(1) F3bs

```text
ModuloF3bs ::= Binding Binding Binding { Scarto } PeriodoCatena17Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena17Nome ::= 'restituisce' Operando (Op Operando){16} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0086/0083; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3bs

[`docs/normativa/vettori/exit42-tre-sia-catena17-nome.tale.txt`](../vettori/exit42-tre-sia-catena17-nome.tale.txt)

Oracolo: `make verifica-f3bs-tale`. Attuazione: `src/seed/talec.seed` (`has_bind=3`).

### 5.7 Diagnostiche

Eredita PNT-0016…0086.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bs in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bs-0 | Bozza + [#110](https://github.com/gpicchiarelli/TALE/issues/110) | **Fatto** |
| F3bs-1 | Vettori + `verifica-f3bs-tale` | **Fatto** |
| F3bs-norma | Accettazione PNT-0087 | **Chiuso** — Accettata |
| F3bs-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Tre binding; diciassettesimo = nome bound o letterale.
2. Path canone: `exit42-tre-sia-catena17-nome.tale.txt`.
3. Quattro binding e diciotto+: fuori F3bs.

## 6. Proprietà

Garantite: estensione minima F3br+F3bo; F2…F3br ammessi.
Non garantite: quattro binding; parentesi; diciotto+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bs-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #110

Conformità: INDICE = Accettata; F3bs-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit16; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3br restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bs. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0086](PNT-0086-sottoinsieme-talec-f3br-due-sia-diciassettesimo-nome.md),
  [PNT-0083](PNT-0083-sottoinsieme-talec-f3bo-tre-sia-sedicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/110
