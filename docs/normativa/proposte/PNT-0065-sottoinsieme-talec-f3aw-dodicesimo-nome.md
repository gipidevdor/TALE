---
pnt: 0065
titolo: "Sottoinsieme TALE F3aw — dodicesimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/88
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
---

# PNT-0065 — Sottoinsieme TALE F3aw — dodicesimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0065 |
| Titolo | Sottoinsieme TALE F3aw — dodicesimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/88 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0064 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3aw-codice: `talec.seed` dodicesimo nome su un binding; oracolo `verifica-f3aw-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3av ([PNT-0064](PNT-0064-sottoinsieme-talec-f3av-catena12.md))
sul path a **un** binding (come F3as su F3ar): il **dodicesimo** operando può essere
un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun tredicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3as…F3au ammettono nomi in coda a undici; F3av ammette dodici operandi ma solo
letterali in coda. Con un binding, il dodicesimo nome è il passo minimo.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3arChiudi` → `F3avDopoUndicesimoOp` con `has_bind=1` (env threadato).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Dodicesimo nome su due/tre binding | Scope; F3ax+ |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3aw)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3aw (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3av restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3aw

Come F3as + F3av.

### 5.3 Grammatica LL(1) F3aw

```text
ModuloF3aw ::= { Scarto } Binding { Scarto } PeriodoCatena12 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena12 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando12 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando12 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando12` nome = nome bound oppure letterale; niente tredicesimo.

### 5.4 Forma TALE-0 F3aw

Come PNT-0064 / PNT-0061, con dodicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002.

### 5.6 Programma canone F3aw

[`docs/normativa/vettori/exit42-sia-catena12-nome.tale.txt`](../vettori/exit42-sia-catena12-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 31 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3aw-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0064. SEMANTICA-002 se dodicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3aw in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3aw-0 | Bozza + [#88](https://github.com/gpicchiarelli/TALE/issues/88) | **Fatto** |
| F3aw-1 | Vettori + `verifica-f3aw-tale` | **Fatto** |
| F3aw-norma | Accettazione PNT-0065 | **Chiuso** — Accettata |
| F3aw-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Un binding; dodicesimo operando nome|letterale.
2. Path canone: `exit42-sia-catena12-nome.tale.txt`.
3. Due/tre binding e tredici+: fuori F3aw.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3as+F3av.
- F2…F3av restano ammessi.

### 6.2 Proprietà non garantite

- Dodicesimo nome su N=2/3; parentesi; tredici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3aw-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #88

Conformità: INDICE = Accettata; F3aw-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env attraverso F3arChiudi; §5.8 host-primary |

## 9. Evoluzione e compatibilità

- F2…F3av restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3aw. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0061](PNT-0061-sottoinsieme-talec-f3as-undicesimo-nome.md),
  [PNT-0064](PNT-0064-sottoinsieme-talec-f3av-catena12.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/88
