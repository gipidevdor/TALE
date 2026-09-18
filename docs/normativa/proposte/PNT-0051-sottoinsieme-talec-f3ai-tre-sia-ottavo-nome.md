---
pnt: 0051
titolo: "Sottoinsieme TALE F3ai — ottavo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/74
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
---

# PNT-0051 — Sottoinsieme TALE F3ai — ottavo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0051 |
| Titolo | Sottoinsieme TALE F3ai — ottavo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/74 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0050 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ai-codice: `talec.seed` ottavo nome su tre binding; oracolo `verifica-f3ai-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ah ([PNT-0050](PNT-0050-sottoinsieme-talec-f3ah-due-sia-ottavo-nome.md))
sul path a **tre** binding (F3ae): l’**ottavo** operando può essere un
`Identificatore` coincidente con uno dei tre nomi bound, oltre che un
`LetteraleIntero`. Nessun nono operando.

## 3. Motivazione

### 3.1 Problema

F3ah ammette l’ottavo nome solo con due binding. Con tre `sia` (F3ae) manca lo
stesso passo sulla coda a otto.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3afDopoSettimoOp` con `has_bind=3`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena a nove | Separato |
| Parentesi | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ai)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ai (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ah restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ai

Come F3ae + F3ah.

### 5.3 Grammatica LL(1) F3ai

```text
ModuloF3ai ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena8 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena8 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando8 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando8 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **tre** binding; nomi distinti; `Operando8` nome ∈
{nome₁, nome₂, nome₃} oppure letterale; niente nono.

### 5.4 Forma TALE-0 F3ai

Come PNT-0047 / PNT-0050, con ottavo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3ai

[`docs/normativa/vettori/exit42-tre-sia-catena8-nome.tale.txt`](../vettori/exit42-tre-sia-catena8-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 35 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ai-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0050. SEMANTICA-002 se ottavo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ai in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ai-0 | Bozza + [#74](https://github.com/gpicchiarelli/TALE/issues/74) | **Fatto** |
| F3ai-1 | Vettori + `verifica-f3ai-tale` | **Fatto** |
| F3ai-norma | Accettazione PNT-0051 | **Chiuso** — Accettata |
| F3ai-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; ottavo operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena8-nome.tale.txt`.
3. Nove+ e parentesi: fuori F3ai.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ae+F3ah.
- F2…F3ah restano ammessi.

### 6.2 Proprietà non garantite

- Parentesi; nove+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ai-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #74

Conformità: INDICE = Accettata; F3ai-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3afDopoSettimoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ah restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ai. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0050](PNT-0050-sottoinsieme-talec-f3ah-due-sia-ottavo-nome.md),
  [PNT-0047](PNT-0047-sottoinsieme-talec-f3ae-tre-sia-settimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/74
