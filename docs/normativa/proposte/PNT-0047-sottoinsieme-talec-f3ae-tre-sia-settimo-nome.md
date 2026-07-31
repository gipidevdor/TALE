---
pnt: 0047
titolo: "Sottoinsieme TALE F3ae — settimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/70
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
---

# PNT-0047 — Sottoinsieme TALE F3ae — settimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0047 |
| Titolo | Sottoinsieme TALE F3ae — settimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/70 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0046 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ae-codice: `talec.seed` settimo nome su tre binding; oracolo `verifica-f3ae-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ad ([PNT-0046](PNT-0046-sottoinsieme-talec-f3ad-due-sia-settimo-nome.md))
sul path a **tre** binding (F3aa): il **settimo** operando può essere un
`Identificatore` coincidente con uno dei tre nomi bound, oltre che un
`LetteraleIntero`. Nessun ottavo operando.

## 3. Motivazione

### 3.1 Problema

F3ad ammette il settimo nome solo con due binding. Con tre `sia` (F3aa) manca
lo stesso passo sulla coda a sette.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3abDopoSestoOp` con `has_bind=3`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena a otto | Separato; [PNT-0048](PNT-0048-sottoinsieme-talec-f3af-catena8.md) |
| Parentesi | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ae)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ae (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ad restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ae

Come F3aa + F3ad.

### 5.3 Grammatica LL(1) F3ae

```text
ModuloF3ae ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena7 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena7 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando7 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando7 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **tre** binding; nomi distinti; `Operando7` nome ∈
{nome₁, nome₂, nome₃} oppure letterale; niente ottavo.

### 5.4 Forma TALE-0 F3ae

Come PNT-0043 / PNT-0046, con settimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3ae

[`docs/normativa/vettori/exit42-tre-sia-catena7-nome.tale.txt`](../vettori/exit42-tre-sia-catena7-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 36 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ae-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0046. SEMANTICA-002 se settimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ae in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ae-0 | Bozza + [#70](https://github.com/gpicchiarelli/TALE/issues/70) | **Fatto** |
| F3ae-1 | Vettori + `verifica-f3ae-tale` | **Fatto** |
| F3ae-norma | Accettazione PNT-0047 | **Chiuso** — Accettata |
| F3ae-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; settimo operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena7-nome.tale.txt`.
3. Otto+: fuori F3ae.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3aa+F3ad.
- F2…F3ad restano ammessi.

### 6.2 Proprietà non garantite

- Parentesi; otto+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ae-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #70

Conformità: INDICE = Accettata; F3ae-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3abDopoSestoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ad restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ae. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0046](PNT-0046-sottoinsieme-talec-f3ad-due-sia-settimo-nome.md),
  [PNT-0043](PNT-0043-sottoinsieme-talec-f3aa-tre-sia-sesto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/70
