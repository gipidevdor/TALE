---
pnt: 0069
titolo: "Sottoinsieme TALE F3ba — tredicesimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/92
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
---

# PNT-0069 — Sottoinsieme TALE F3ba — tredicesimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0069 |
| Titolo | Sottoinsieme TALE F3ba — tredicesimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/92 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0068 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ba-codice: `talec.seed` tredicesimo nome su un binding; oracolo `verifica-f3ba-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3az ([PNT-0068](PNT-0068-sottoinsieme-talec-f3az-catena13.md))
sul path a **un** binding (come F3aw su F3av): il **tredicesimo** operando può essere
un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun quattordicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3aw…F3ay ammettono nomi in coda a dodici; F3az ammette tredici operandi ma solo
letterali in coda. Con un binding, il tredicesimo nome è il passo minimo.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3avChiudi` → `F3azDopoDodicesimoOp` con `has_bind=1` (env threadato).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Tredicesimo nome su due/tre binding | Scope; F3bb+ |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ba)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ba (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3az restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ba

Come F3aw + F3az.

### 5.3 Grammatica LL(1) F3ba

```text
ModuloF3ba ::= { Scarto } Binding { Scarto } PeriodoCatena13 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena13 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando13 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando13 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando13` nome = nome bound oppure letterale; niente quattordicesimo.

### 5.4 Forma TALE-0 F3ba

Come PNT-0068 / PNT-0065, con tredicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002.

### 5.6 Programma canone F3ba

[`docs/normativa/vettori/exit42-sia-catena13-nome.tale.txt`](../vettori/exit42-sia-catena13-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 30 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ba-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0068. SEMANTICA-002 se tredicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ba in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ba-0 | Bozza + [#92](https://github.com/gpicchiarelli/TALE/issues/92) | **Fatto** |
| F3ba-1 | Vettori + `verifica-f3ba-tale` | **Fatto** |
| F3ba-norma | Accettazione PNT-0069 | **Chiuso** — Accettata |
| F3ba-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Un binding; tredicesimo operando nome|letterale.
2. Path canone: `exit42-sia-catena13-nome.tale.txt`.
3. Due/tre binding e quattordici+: fuori F3ba.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3aw+F3az.
- F2…F3az restano ammessi.

### 6.2 Proprietà non garantite

- Tredicesimo nome su N=2/3; parentesi; quattordici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ba-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #92

Conformità: INDICE = Accettata; F3ba-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env attraverso F3avChiudi; §5.8 host-primary |

## 9. Evoluzione e compatibilità

- F2…F3az restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ba. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0065](PNT-0065-sottoinsieme-talec-f3aw-dodicesimo-nome.md),
  [PNT-0068](PNT-0068-sottoinsieme-talec-f3az-catena13.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/92
