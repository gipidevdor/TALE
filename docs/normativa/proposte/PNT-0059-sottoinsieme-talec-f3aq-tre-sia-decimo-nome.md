---
pnt: 0059
titolo: "Sottoinsieme TALE F3aq — decimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/82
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
---

# PNT-0059 — Sottoinsieme TALE F3aq — decimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0059 |
| Titolo | Sottoinsieme TALE F3aq — decimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/82 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0058 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3aq-codice: `talec.seed` decimo nome su tre binding; oracolo `verifica-f3aq-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ap ([PNT-0058](PNT-0058-sottoinsieme-talec-f3ap-due-sia-decimo-nome.md))
sul path a **tre** binding (F3am): il **decimo** operando può essere un
`Identificatore` coincidente con uno dei tre nomi bound, oltre che un
`LetteraleIntero`. Nessun undicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3ap ammette il decimo nome solo con due binding. Con tre `sia` (F3am) manca lo
stesso passo sulla coda a dieci.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3anDopoNonoOp` con `has_bind=3`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena a undici | Separato |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3aq)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3aq (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ap restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3aq

Come F3am + F3ap.

### 5.3 Grammatica LL(1) F3aq

```text
ModuloF3aq ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena10 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena10 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando10 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando10 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **tre** binding; nomi distinti; `Operando10` nome ∈
{nome₁, nome₂, nome₃} oppure letterale; niente undicesimo.

### 5.4 Forma TALE-0 F3aq

Come PNT-0055 / PNT-0058, con decimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3aq

[`docs/normativa/vettori/exit42-tre-sia-catena10-nome.tale.txt`](../vettori/exit42-tre-sia-catena10-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 33 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3aq-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0058. SEMANTICA-002 se decimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3aq in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3aq-0 | Bozza + [#82](https://github.com/gpicchiarelli/TALE/issues/82) | **Fatto** |
| F3aq-1 | Vettori + `verifica-f3aq-tale` | **Fatto** |
| F3aq-norma | Accettazione PNT-0059 | **Chiuso** — Accettata |
| F3aq-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; decimo operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena10-nome.tale.txt`.
3. Undici+: fuori F3aq.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3am+F3ap.
- F2…F3ap restano ammessi.

### 6.2 Proprietà non garantite

- Parentesi; undici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3aq-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #82

Conformità: INDICE = Accettata; F3aq-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3anDopoNonoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ap restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3aq. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0058](PNT-0058-sottoinsieme-talec-f3ap-due-sia-decimo-nome.md),
  [PNT-0055](PNT-0055-sottoinsieme-talec-f3am-tre-sia-nono-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/82
