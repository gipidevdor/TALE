---
pnt: 0066
titolo: "Sottoinsieme TALE F3ax — dodicesimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/89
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
---

# PNT-0066 — Sottoinsieme TALE F3ax — dodicesimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0066 |
| Titolo | Sottoinsieme TALE F3ax — dodicesimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/89 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0065 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ax-codice: `talec.seed` dodicesimo nome su due binding; oracolo `verifica-f3ax-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3aw ([PNT-0065](PNT-0065-sottoinsieme-talec-f3aw-dodicesimo-nome.md))
sul path a **due** binding (F3at): il **dodicesimo** operando può essere un
`Identificatore` coincidente con uno dei due nomi bound, oltre che un
`LetteraleIntero`. Nessun tredicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3aw ammette il dodicesimo nome solo con un binding. Con due `sia` (F3at) manca lo
stesso passo sulla coda a dodici.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3avDopoUndicesimoOp` con `has_bind=2`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tre binding | Separato (F3ay) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ax)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ax (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3aw restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ax

Come F3at + F3aw.

### 5.3 Grammatica LL(1) F3ax

```text
ModuloF3ax ::= { Scarto } Binding Binding { Scarto } PeriodoCatena12 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena12 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando12 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando12 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding; nomi distinti; `Operando12` nome ∈
{nome₁, nome₂} oppure letterale; niente tredicesimo.

### 5.4 Forma TALE-0 F3ax

Come PNT-0062 / PNT-0065, con dodicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3ax

[`docs/normativa/vettori/exit42-due-sia-catena12-nome.tale.txt`](../vettori/exit42-due-sia-catena12-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 31 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ax-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0065. SEMANTICA-002 se dodicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ax in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ax-0 | Bozza + [#89](https://github.com/gpicchiarelli/TALE/issues/89) | **Fatto** |
| F3ax-1 | Vettori + `verifica-f3ax-tale` | **Fatto** |
| F3ax-norma | Accettazione PNT-0066 | **Chiuso** — Accettata |
| F3ax-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Due binding; dodicesimo operando nome|letterale.
2. Path canone: `exit42-due-sia-catena12-nome.tale.txt`.
3. Tre binding e tredici+: fuori F3ax.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3at+F3aw.
- F2…F3aw restano ammessi.

### 6.2 Proprietà non garantite

- Dodicesimo nome su N=3; parentesi; tredici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ax-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #89

Conformità: INDICE = Accettata; F3ax-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3avDopo; §5.8 host-primary |

## 9. Evoluzione e compatibilità

- F2…F3aw restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ax. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0062](PNT-0062-sottoinsieme-talec-f3at-due-sia-undicesimo-nome.md),
  [PNT-0065](PNT-0065-sottoinsieme-talec-f3aw-dodicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/89
