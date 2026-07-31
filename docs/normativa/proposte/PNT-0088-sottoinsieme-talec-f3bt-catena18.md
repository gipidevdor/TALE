---
pnt: 0088
titolo: "Sottoinsieme TALE F3bt — catena a diciotto operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/111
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
---

# PNT-0088 — Sottoinsieme TALE F3bt — catena a diciotto operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0088 |
| Titolo | Sottoinsieme TALE F3bt — catena a diciotto operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/111 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0087 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bt-codice: `talec.seed` catena 18 lit; oracolo `verifica-f3bt-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bp ([PNT-0084](PNT-0084-sottoinsieme-talec-f3bp-catena17.md))
con una catena a **diciotto** operandi letterali (nessun binding; peek su `F3bpChiudi`).
Associatività a sinistra; M in **0…255**. Nessuna parentesi, nessun nome in coda, nessun diciannovesimo.

## 3. Motivazione

### 3.1 Problema

F3bp ammette diciassette letterali. Il passo minimo successivo è un
diciottesimo letterale in coda (come F3bp su F3bl).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bpChiudi` → peek OP17 → `F3btDopoDiciassettesimoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Diciottesimo nome | Separato (F3bu+) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bt)

1. programma F3bt → `talec` emette canone **42**;
2. F2…F3bs restano ammessi; nessun bump C2 silenzioso.

### 5.2 Lessico F3bt

Come F3bp.

### 5.3 Grammatica LL(1) F3bt

```text
ModuloF3bt ::= { Scarto } PeriodoCatena18 { Scarto }
PeriodoCatena18 ::= 'restituisce' LetteraleIntero (Op LetteraleIntero){17} '.'
Op ::= 'più' | 'meno' | 'per'
```

### 5.4–5.5 Forma / Semantica

Come PNT-0084, con un letterale in più; overflow → SEMANTICA-001.

### 5.6 Programma canone F3bt

[`docs/normativa/vettori/exit42-lit-catena18.tale.txt`](../vettori/exit42-lit-catena18.tale.txt)

```text
restituisce 25 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3bt-tale`. Attuazione: `src/seed/talec.seed` (peek su `F3bpChiudi`).

### 5.7 Diagnostiche

Eredita PNT-0016…0087.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bt in `src/seed/talec.seed` ammessa.
FILE_CAP host-primary (PNT-0064 §5.8).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bt-0 | Bozza + [#111](https://github.com/gpicchiarelli/TALE/issues/111) | **Fatto** |
| F3bt-1 | Vettori + `verifica-f3bt-tale` | **Fatto** |
| F3bt-norma | Accettazione PNT-0088 | **Chiuso** — Accettata |
| F3bt-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Solo letterali in coda a diciotto.
2. Path canone: `exit42-lit-catena18.tale.txt`.
3. Nomi e diciannove+: fuori F3bt.

## 6. Proprietà

Garantite: estensione minima sul path F3bp; F2…F3bs ammessi.
Non garantite: diciottesimo nome; parentesi; diciannove+; parità C2.

## 7. Verifica

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bt-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #111

Conformità: INDICE = Accettata; F3bt-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3bpChiudi; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

F2…F3bs restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bt. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0084](PNT-0084-sottoinsieme-talec-f3bp-catena17.md),
  [PNT-0080](PNT-0080-sottoinsieme-talec-f3bl-catena16.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/111
