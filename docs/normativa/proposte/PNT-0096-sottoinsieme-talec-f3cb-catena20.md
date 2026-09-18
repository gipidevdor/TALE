---
pnt: 0096
titolo: "Sottoinsieme TALE F3cb — catena a venti operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/119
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
---

# PNT-0096 — Sottoinsieme TALE F3cb — catena a venti operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0096 |
| Titolo | Sottoinsieme TALE F3cb — catena a venti operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/119 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0095 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3cb-codice: `talec.seed` catena 20 lit; oracolo `verifica-f3cb-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bx ([PNT-0092](PNT-0092-sottoinsieme-talec-f3bx-catena19.md))
con una catena a **venti** operandi letterali (nessun binding; peek su `F3bxChiudi`).
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun nome in coda, nessun ventunesimo.

## 3. Motivazione

### 3.1 Problema

F3bx ammette diciannove letterali. Il passo minimo successivo è un
ventesimo letterale (senza binding).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bxChiudi` → peek OP19 → `F3cbDopoDiciannovesimoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Ventesimo nome | Separato (F3cc+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3cb)

1. programma F3cb → `talec` emette canone **42**;
2. F2…F3ca restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3cb

Come F3bx.

### 5.3 Grammatica LL(1) F3cb

```text
ModuloF3cb ::= { Scarto } PeriodoCatena20 { Scarto }
PeriodoCatena20 ::= 'restituisce' LetteraleIntero (Op LetteraleIntero){19} '.'
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0092, con un letterale in più; overflow → SEMANTICA-001.

### 5.6 Programma canone F3cb

[`docs/normativa/vettori/exit42-lit-catena20.tale.txt`](../vettori/exit42-lit-catena20.tale.txt)

```text
restituisce 23 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3cb-tale`. Attuazione: `src/seed/talec.seed` (peek su `F3bxChiudi`).

### 5.7 Diagnostiche

Eredita PNT-0016…0095.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3cb in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3cb-0 | Bozza + [#119](https://github.com/gpicchiarelli/TALE/issues/119) | **Fatto** |
| F3cb-1 | Vettori + `verifica-f3cb-tale` | **Fatto** |
| F3cb-norma | Accettazione PNT-0096 | **Chiuso** — Accettata |
| F3cb-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Solo letterali in coda a venti.
2. Path canone: `exit42-lit-catena20.tale.txt`.
3. Nomi e ventunesimo+: fuori F3cb.

## 6. Proprietà

Garantite: estensione minima sul path F3bx; F2…F3ca ammessi.
Non garantite: binding in coda; parentesi; ventunesimo+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3cb-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #119

Conformità: INDICE = Accettata; F3cb-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3bxChiudi; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3ca restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3cb. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0092](PNT-0092-sottoinsieme-talec-f3bx-catena19.md),
  [PNT-0095](PNT-0095-sottoinsieme-talec-f3ca-tre-sia-diciannovesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/119
