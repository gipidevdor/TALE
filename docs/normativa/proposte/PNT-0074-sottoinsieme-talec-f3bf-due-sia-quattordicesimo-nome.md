---
pnt: 0074
titolo: "Sottoinsieme TALE F3bf — quattordicesimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/97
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
---

# PNT-0074 — Sottoinsieme TALE F3bf — quattordicesimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0074 |
| Titolo | Sottoinsieme TALE F3bf — quattordicesimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/97 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0073 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bf-codice: `talec.seed` quattordicesimo nome su due binding; oracolo `verifica-f3bf-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3be ([PNT-0073](PNT-0073-sottoinsieme-talec-f3be-quattordicesimo-nome.md))
sul path a **due** binding (come F3bb su F3ba): il **quattordicesimo** operando può essere
un `Identificatore` coincidente con uno dei due nomi bound, oltre che un
`LetteraleIntero`. Nessun quindicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3be ammette il quattordicesimo nome solo con un binding. Con due `sia` (F3bb) manca lo
stesso passo sulla coda a quattordici.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3bdDopoTredicesimoOp` con `has_bind=2`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tre binding | Separato (F3bg) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bf)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3bf (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3be restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3bf

Come F3bb + F3be.

### 5.3 Grammatica LL(1) F3bf

```text
ModuloF3bf ::= { Scarto } Binding { Scarto } Binding { Scarto } PeriodoCatena14 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena14 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando14 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando14 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding con nomi distinti; `Operando14` nome = uno dei bound oppure letterale; niente quindicesimo.

### 5.4 Forma TALE-0 F3bf

Come PNT-0073 / PNT-0070, con quattordicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; nomi duplicati nei binding → SEMANTICA-003.

### 5.6 Programma canone F3bf

[`docs/normativa/vettori/exit42-due-sia-catena14-nome.tale.txt`](../vettori/exit42-due-sia-catena14-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 29 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3bf-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0073. SEMANTICA-002 se quattordicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bf in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bf-0 | Bozza + [#97](https://github.com/gpicchiarelli/TALE/issues/97) | **Fatto** |
| F3bf-1 | Vettori + `verifica-f3bf-tale` | **Fatto** |
| F3bf-norma | Accettazione PNT-0074 | **Chiuso** — Accettata |
| F3bf-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Due binding; quattordicesimo operando nome|letterale.
2. Path canone: `exit42-due-sia-catena14-nome.tale.txt`.
3. Tre binding e quindici+: fuori F3bf.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3be+F3bb.
- F2…F3be restano ammessi.

### 6.2 Proprietà non garantite

- Quattordicesimo nome su N=3; parentesi; quindici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bf-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #97

Conformità: INDICE = Accettata; F3bf-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Hook `has_bind=2` su F3bdDopo; §5.8 host-primary |

## 9. Evoluzione e compatibilità

- F2…F3be restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bf. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0070](PNT-0070-sottoinsieme-talec-f3bb-due-sia-tredicesimo-nome.md),
  [PNT-0073](PNT-0073-sottoinsieme-talec-f3be-quattordicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/97
