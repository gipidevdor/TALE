---
pnt: 0067
titolo: "Sottoinsieme TALE F3ay — dodicesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/90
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
---

# PNT-0067 — Sottoinsieme TALE F3ay — dodicesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0067 |
| Titolo | Sottoinsieme TALE F3ay — dodicesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/90 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0066 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ay-codice: `talec.seed` dodicesimo nome su tre binding; oracolo `verifica-f3ay-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ax ([PNT-0066](PNT-0066-sottoinsieme-talec-f3ax-due-sia-dodicesimo-nome.md))
sul path a **tre** binding (F3aq): il **dodicesimo** operando può essere un
`Identificatore` coincidente con uno dei tre nomi bound, oltre che un
`LetteraleIntero`. Nessun tredicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3ax ammette il dodicesimo nome solo con due binding. Con tre `sia` (F3aq) manca lo
stesso passo sulla coda a dodici.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3avDopoUndicesimoOp` con `has_bind=3`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena a tredici | Separato |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ay)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ay (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ax restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ay

Come F3aq + F3ax.

### 5.3 Grammatica LL(1) F3ay

```text
ModuloF3ay ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena12 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena12 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando12 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando12 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **tre** binding; nomi distinti; `Operando12` nome ∈
{nome₁, nome₂, nome₃} oppure letterale; niente tredicesimo.

### 5.4 Forma TALE-0 F3ay

Come PNT-0063 / PNT-0066, con dodicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3ay

[`docs/normativa/vettori/exit42-tre-sia-catena12-nome.tale.txt`](../vettori/exit42-tre-sia-catena12-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 31 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ay-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0066. SEMANTICA-002 se dodicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ay in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ay-0 | Bozza + [#90](https://github.com/gpicchiarelli/TALE/issues/90) | **Fatto** |
| F3ay-1 | Vettori + `verifica-f3ay-tale` | **Fatto** |
| F3ay-norma | Accettazione PNT-0067 | **Chiuso** — Accettata |
| F3ay-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Tre binding; dodicesimo operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena12-nome.tale.txt`.
3. Tredici+: fuori F3ay.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3aq+F3ax.
- F2…F3ax restano ammessi.

### 6.2 Proprietà non garantite

- Parentesi; tredici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ay-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #90

Conformità: INDICE = Accettata; F3ay-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3avDopo; §5.8 host-primary |

## 9. Evoluzione e compatibilità

- F2…F3ax restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ay. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0063](PNT-0063-sottoinsieme-talec-f3au-tre-sia-undicesimo-nome.md),
  [PNT-0066](PNT-0066-sottoinsieme-talec-f3ax-due-sia-dodicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/90
