---
pnt: 0073
titolo: "Sottoinsieme TALE F3be — quattordicesimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/96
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
---

# PNT-0073 — Sottoinsieme TALE F3be — quattordicesimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0073 |
| Titolo | Sottoinsieme TALE F3be — quattordicesimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/96 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0072 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3be-codice: `talec.seed` quattordicesimo nome su un binding; oracolo `verifica-f3be-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bd ([PNT-0072](PNT-0072-sottoinsieme-talec-f3bd-catena14.md))
sul path a **un** binding (come F3ba su F3az): il **quattordicesimo** operando può essere
un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun quindicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3ba…F3bc ammettono nomi in coda a tredici; F3bd ammette quattordici operandi ma solo
letterali in coda. Con un binding, il quattordicesimo nome è il passo minimo.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3azChiudi` → `F3bdDopoTredicesimoOp` con `has_bind=1` (env threadato).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Due/tre binding | Scope; F3bf+ |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3be)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3be (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3bd restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3be

Come F3ba + F3bd.

### 5.3 Grammatica LL(1) F3be

```text
ModuloF3be ::= { Scarto } Binding { Scarto } PeriodoCatena14 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena14 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando14 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando14 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando14` nome = nome bound oppure letterale; niente quindicesimo.

### 5.4 Forma TALE-0 F3be

Come PNT-0072 / PNT-0069, con quattordicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002.

### 5.6 Programma canone F3be

[`docs/normativa/vettori/exit42-sia-catena14-nome.tale.txt`](../vettori/exit42-sia-catena14-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 29 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3be-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0072. SEMANTICA-002 se quattordicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3be in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3be-0 | Bozza + [#96](https://github.com/gpicchiarelli/TALE/issues/96) | **Fatto** |
| F3be-1 | Vettori + `verifica-f3be-tale` | **Fatto** |
| F3be-norma | Accettazione PNT-0073 | **Chiuso** — Accettata |
| F3be-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Un binding; quattordicesimo operando nome|letterale.
2. Path canone: `exit42-sia-catena14-nome.tale.txt`.
3. Due/tre binding e quindici+: fuori F3be.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ba+F3bd.
- F2…F3bd restano ammessi.

### 6.2 Proprietà non garantite

- Quattordicesimo nome su N=2/3; parentesi; quindici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3be-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #96

Conformità: INDICE = Accettata; F3be-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env attraverso F3azChiudi; §5.8 host-primary |

## 9. Evoluzione e compatibilità

- F2…F3bd restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3be. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0069](PNT-0069-sottoinsieme-talec-f3ba-tredicesimo-nome.md),
  [PNT-0072](PNT-0072-sottoinsieme-talec-f3bd-catena14.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/96
