---
pnt: 0050
titolo: "Sottoinsieme TALE F3ah — ottavo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/73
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
---

# PNT-0050 — Sottoinsieme TALE F3ah — ottavo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0050 |
| Titolo | Sottoinsieme TALE F3ah — ottavo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/73 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0049 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ah-codice: `talec.seed` ottavo nome su due binding; oracolo `verifica-f3ah-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ag ([PNT-0049](PNT-0049-sottoinsieme-talec-f3ag-ottavo-nome.md))
sul path a **due** binding (F3ad): l’**ottavo** operando può essere un
`Identificatore` coincidente con uno dei due nomi bound, oltre che un
`LetteraleIntero`. Nessun nono operando.

## 3. Motivazione

### 3.1 Problema

F3ag ammette l’ottavo nome solo con un binding. Con due `sia` (F3ad) manca lo
stesso passo sulla coda a otto.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3afDopoSettimoOp` con `has_bind=2`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Ottavo nome su tre binding | Scope; [PNT-0051](PNT-0051-sottoinsieme-talec-f3ai-tre-sia-ottavo-nome.md) F3ai |
| Catena a nove | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ah)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ah (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ag restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ah

Come F3ad + F3ag.

### 5.3 Grammatica LL(1) F3ah

```text
ModuloF3ah ::= { Scarto } Binding Binding { Scarto } PeriodoCatena8 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena8 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando8 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando8 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding; nomi distinti; `Operando8` nome ∈
{nome₁, nome₂} oppure letterale; niente nono.

### 5.4 Forma TALE-0 F3ah

Come PNT-0046 / PNT-0049, con ottavo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3ah

[`docs/normativa/vettori/exit42-due-sia-catena8-nome.tale.txt`](../vettori/exit42-due-sia-catena8-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 35 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ah-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0049. SEMANTICA-002 se ottavo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ah in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ah-0 | Bozza + [#73](https://github.com/gpicchiarelli/TALE/issues/73) | **Fatto** |
| F3ah-1 | Vettori + `verifica-f3ah-tale` | **Fatto** |
| F3ah-norma | Accettazione PNT-0050 | **Chiuso** — Accettata |
| F3ah-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; ottavo operando nome|letterale.
2. Path canone: `exit42-due-sia-catena8-nome.tale.txt`.
3. Tre binding e nove+: fuori F3ah.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ad+F3ag.
- F2…F3ag restano ammessi.

### 6.2 Proprietà non garantite

- Ottavo nome su N=3; parentesi; nove+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ah-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #73

Conformità: INDICE = Accettata; F3ah-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3afDopoSettimoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ag restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ah. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0049](PNT-0049-sottoinsieme-talec-f3ag-ottavo-nome.md),
  [PNT-0046](PNT-0046-sottoinsieme-talec-f3ad-due-sia-settimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/73
