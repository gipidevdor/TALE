---
pnt: 0094
titolo: "Sottoinsieme TALE F3bz — diciannovesimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/117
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
---

# PNT-0094 — Sottoinsieme TALE F3bz — diciannovesimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0094 |
| Titolo | Sottoinsieme TALE F3bz — diciannovesimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/117 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0093 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bz-codice: `talec.seed` diciannovesimo nome su 2 binding; oracolo `verifica-f3bz-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3by ([PNT-0093](PNT-0093-sottoinsieme-talec-f3by-diciannovesimo-nome.md))
e F3bv ([PNT-0090](PNT-0090-sottoinsieme-talec-f3bv-due-sia-diciottesimo-nome.md)) con un
**diciannovesimo** operando nome su **due** binding `sia`.
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun ventesimo,
nessun terzo binding in coda.


## 3. Motivazione

### 3.1 Problema

F3by ammette diciannovesimo nome su un binding; F3bv ammette diciottesimo su due. Manca il diciannovesimo nome su due binding.


### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bxDopoDiciottesimoOp` con `has_bind=2` (env già threadato da F3by).


## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tre binding | Separato (F3ca) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bz)

1. programma F3bz → `talec` emette canone **42**;
2. F2…F3by restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bz

Come F3by + F3bv.

### 5.3 Grammatica LL(1) F3bz

```text
ModuloF3bz ::= Binding Binding { Scarto } PeriodoCatena19Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena19Nome ::= 'restituisce' Operando (Op Operando){18} '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0093/0090; unbound → SEMANTICA-002; overflow → SEMANTICA-001; nomi duplicati → SEMANTICA-003.

### 5.6 Programma canone F3bz

[`docs/normativa/vettori/exit42-due-sia-catena19-nome.tale.txt`](../vettori/exit42-due-sia-catena19-nome.tale.txt)

Oracolo: `make verifica-f3bz-tale`. Attuazione: `src/seed/talec.seed` (`has_bind=2`).

### 5.7 Diagnostiche

Eredita PNT-0016…0093.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bz in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bz-0 | Bozza + [#117](https://github.com/gpicchiarelli/TALE/issues/117) | **Fatto** |
| F3bz-1 | Vettori + `verifica-f3bz-tale` | **Fatto** |
| F3bz-norma | Accettazione PNT-0094 | **Chiuso** — Accettata |
| F3bz-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Due binding; diciannovesimo = nome bound o letterale.
2. Path canone: `exit42-due-sia-catena19-nome.tale.txt`.
3. Tre binding e ventesimo+: fuori F3bz.

## 6. Proprietà

Garantite: estensione minima F3by+F3bv; F2…F3by ammessi.
Non garantite: tre binding; parentesi; ventesimo+; parità C2.


## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bz-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #117

Conformità: INDICE = Accettata; F3bz-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit16; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3by restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bz. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0093](PNT-0093-sottoinsieme-talec-f3by-diciannovesimo-nome.md),
  [PNT-0090](PNT-0090-sottoinsieme-talec-f3bv-due-sia-diciottesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/117
