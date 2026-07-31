---
pnt: 0080
titolo: "Sottoinsieme TALE F3bl — catena a sedici operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/103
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
---

# PNT-0080 — Sottoinsieme TALE F3bl — catena a sedici operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0080 |
| Titolo | Sottoinsieme TALE F3bl — catena a sedici operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/103 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0079 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bl-codice: `talec.seed` catena a 16; oracolo `verifica-f3bl-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bh ([PNT-0076](PNT-0076-sottoinsieme-talec-f3bh-catena15.md))
con un **sedicesimo** operando **letterale** e un quindicesimo OP ∈ {`più`, `meno`, `per`},
associatività **a sinistra**. M in **0…255**. Nessuna parentesi, nessun diciassettesimo,
nessun sedicesimo nome.

## 3. Motivazione

### 3.1 Problema

F3bh…F3bk ammettono fino a quindici operandi. Il passo minimo successivo è un
sedicesimo letterale in coda (come F3bh su F3bd).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bhChiudi` → peek OP → `F3blDopoQuindicesimoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Sedicesimo nome | Separato (F3bm+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bl)

1. programma F3bl → `talec` emette canone **42**;
2. F2…F3bk restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bl

Come F3bh.

### 5.3 Grammatica LL(1) F3bl

```text
ModuloF3bl ::= { Scarto } PeriodoCatena16 { Scarto }
PeriodoCatena16 ::= 'restituisce' LetteraleIntero (Op LetteraleIntero){15} '.'
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0076, con un letterale in più; overflow → SEMANTICA-001.

### 5.6 Programma canone F3bl

[`docs/normativa/vettori/exit42-lit-catena16.tale.txt`](../vettori/exit42-lit-catena16.tale.txt)

```text
restituisce 27 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3bl-tale`. Attuazione: `src/seed/talec.seed` (peek su `F3bhChiudi`).

### 5.7 Diagnostiche

Eredita PNT-0016…0079.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bl in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bl-0 | Bozza + [#103](https://github.com/gpicchiarelli/TALE/issues/103) | **Fatto** |
| F3bl-1 | Vettori + `verifica-f3bl-tale` | **Fatto** |
| F3bl-norma | Accettazione PNT-0080 | **Chiuso** — Accettata |
| F3bl-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Solo letterali in coda a sedici.
2. Path canone: `exit42-lit-catena16.tale.txt`.
3. Nomi e diciassette+: fuori F3bl.

## 6. Proprietà

Garantite: estensione minima sul path F3bh; F2…F3bk ammessi.
Non garantite: sedicesimo nome; parentesi; diciassette+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bl-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #103

Conformità: INDICE = Accettata; F3bl-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3bhChiudi; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bk restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bl. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0076](PNT-0076-sottoinsieme-talec-f3bh-catena15.md),
  [PNT-0072](PNT-0072-sottoinsieme-talec-f3bd-catena14.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/103
