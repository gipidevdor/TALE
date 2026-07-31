---
pnt: 0095
titolo: "Sottoinsieme TALE F3ca — diciannovesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/118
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
---

# PNT-0095 — Sottoinsieme TALE F3ca — diciannovesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0095 |
| Titolo | Sottoinsieme TALE F3ca — diciannovesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/118 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0094 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ca-codice: `talec.seed` diciannovesimo nome su 3 binding; oracolo `verifica-f3ca-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bz ([PNT-0094](PNT-0094-sottoinsieme-talec-f3bz-due-sia-diciannovesimo-nome.md))
e F3bw ([PNT-0091](PNT-0091-sottoinsieme-talec-f3bw-tre-sia-diciottesimo-nome.md)) con un
**diciannovesimo** operando nome su **tre** binding `sia`.
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun ventesimo,
nessun quarto binding in coda.

## 3. Motivazione

### 3.1 Problema

F3bz ammette diciannovesimo nome su due binding; F3bw ammette diciottesimo su tre. Manca il diciannovesimo nome su tre binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bxDopoDiciottesimoOp` con `has_bind=3` (env già threadato da F3by/F3bz).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quattro binding | Fuori scope Onda F minima |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ca)

1. programma F3ca → `talec` emette canone **42**;
2. F2…F3bz restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3ca

Come F3bz + F3bw.

### 5.3 Grammatica LL(1) F3ca

```text
ModuloF3ca ::= Binding Binding Binding { Scarto } PeriodoCatena19Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena19Nome ::= 'restituisce' Operando (Op Operando){18} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0094/0091; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3ca

[`docs/normativa/vettori/exit42-tre-sia-catena19-nome.tale.txt`](../vettori/exit42-tre-sia-catena19-nome.tale.txt)

Oracolo: `make verifica-f3ca-tale`. Attuazione: `src/seed/talec.seed` (`has_bind=3`).

### 5.7 Diagnostiche

Eredita PNT-0016…0094.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ca in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ca-0 | Bozza + [#118](https://github.com/gpicchiarelli/TALE/issues/118) | **Fatto** |
| F3ca-1 | Vettori + `verifica-f3ca-tale` | **Fatto** |
| F3ca-norma | Accettazione PNT-0095 | **Chiuso** — Accettata |
| F3ca-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Tre binding; diciannovesimo = nome bound o letterale.
2. Path canone: `exit42-tre-sia-catena19-nome.tale.txt`.
3. Quattro binding e ventesimo+: fuori F3ca.

## 6. Proprietà

Garantite: estensione minima F3bz+F3bw; F2…F3bz ammessi.
Non garantite: quattro binding; parentesi; ventesimo+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ca-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #118

Conformità: INDICE = Accettata; F3ca-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit18; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bz restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ca. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0094](PNT-0094-sottoinsieme-talec-f3bz-due-sia-diciannovesimo-nome.md),
  [PNT-0091](PNT-0091-sottoinsieme-talec-f3bw-tre-sia-diciottesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/118
