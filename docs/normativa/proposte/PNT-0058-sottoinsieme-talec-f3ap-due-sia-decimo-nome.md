---
pnt: 0058
titolo: "Sottoinsieme TALE F3ap — decimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/81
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
---

# PNT-0058 — Sottoinsieme TALE F3ap — decimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0058 |
| Titolo | Sottoinsieme TALE F3ap — decimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/81 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0057 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ap-codice: `talec.seed` decimo nome su due binding; oracolo `verifica-f3ap-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ao ([PNT-0057](PNT-0057-sottoinsieme-talec-f3ao-decimo-nome.md))
sul path a **due** binding (F3al): il **decimo** operando può essere un
`Identificatore` coincidente con uno dei due nomi bound, oltre che un
`LetteraleIntero`. Nessun undicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3ao ammette il decimo nome solo con un binding. Con due `sia` (F3al) manca lo
stesso passo sulla coda a dieci.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3anDopoNonoOp` con `has_bind=2`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Decimo nome su tre binding | Scope; F3aq |
| Catena a undici | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ap)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ap (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ao restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ap

Come F3al + F3ao.

### 5.3 Grammatica LL(1) F3ap

```text
ModuloF3ap ::= { Scarto } Binding Binding { Scarto } PeriodoCatena10 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena10 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando10 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando10 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding; nomi distinti; `Operando10` nome ∈
{nome₁, nome₂} oppure letterale; niente undicesimo.

### 5.4 Forma TALE-0 F3ap

Come PNT-0054 / PNT-0057, con decimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3ap

[`docs/normativa/vettori/exit42-due-sia-catena10-nome.tale.txt`](../vettori/exit42-due-sia-catena10-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 33 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ap-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0057. SEMANTICA-002 se decimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ap in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ap-0 | Bozza + [#81](https://github.com/gpicchiarelli/TALE/issues/81) | **Fatto** |
| F3ap-1 | Vettori + `verifica-f3ap-tale` | **Fatto** |
| F3ap-norma | Accettazione PNT-0058 | **Chiuso** — Accettata |
| F3ap-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; decimo operando nome|letterale.
2. Path canone: `exit42-due-sia-catena10-nome.tale.txt`.
3. Tre binding e undici+: fuori F3ap.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3al+F3ao.
- F2…F3ao restano ammessi.

### 6.2 Proprietà non garantite

- Decimo nome su N=3; parentesi; undici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ap-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #81

Conformità: INDICE = Accettata; F3ap-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3anDopoNonoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ao restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ap. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0057](PNT-0057-sottoinsieme-talec-f3ao-decimo-nome.md),
  [PNT-0054](PNT-0054-sottoinsieme-talec-f3al-due-sia-nono-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/81
