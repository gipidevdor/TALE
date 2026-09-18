---
pnt: 0055
titolo: "Sottoinsieme TALE F3am — nono operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/78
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
---

# PNT-0055 — Sottoinsieme TALE F3am — nono operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0055 |
| Titolo | Sottoinsieme TALE F3am — nono operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/78 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0054 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3am-codice: `talec.seed` nono nome su tre binding; oracolo `verifica-f3am-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3al ([PNT-0054](PNT-0054-sottoinsieme-talec-f3al-due-sia-nono-nome.md))
sul path a **tre** binding (F3ai): il **nono** operando può essere un
`Identificatore` coincidente con uno dei tre nomi bound, oltre che un
`LetteraleIntero`. Nessun decimo operando. **Bozza ≠ Accettata**: niente F3am
in `talec.seed` finché Accettata.

## 3. Motivazione

### 3.1 Problema

F3al ammette il nono nome solo con due binding. Con tre `sia` (F3ai) manca lo
stesso passo sulla coda a nove.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3ajDopoOttavoOp` con `has_bind=3`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena a dieci | Separato |
| Parentesi | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3am)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3am (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3al restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3am

Come F3ai + F3al.

### 5.3 Grammatica LL(1) F3am

```text
ModuloF3am ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena9 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena9 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando9 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando9 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **tre** binding; nomi distinti; `Operando9` nome ∈
{nome₁, nome₂, nome₃} oppure letterale; niente decimo.

### 5.4 Forma TALE-0 F3am

Come PNT-0051 / PNT-0054, con nono operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3am

[`docs/normativa/vettori/exit42-tre-sia-catena9-nome.tale.txt`](../vettori/exit42-tre-sia-catena9-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 34 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3am-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0054. SEMANTICA-002 se nono nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3am in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3am-0 | Bozza + [#78](https://github.com/gpicchiarelli/TALE/issues/78) | **Fatto** |
| F3am-1 | Vettori + `verifica-f3am-tale` | **Fatto** |
| F3am-norma | Accettazione PNT-0055 | **Chiuso** — Accettata |
| F3am-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; nono operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena9-nome.tale.txt`.
3. Dieci+ e parentesi: fuori F3am.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ai+F3al.
- F2…F3al restano ammessi.

### 6.2 Proprietà non garantite

- Parentesi; dieci+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3am-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #78

Conformità: INDICE = Accettata; F3am-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3ajDopoOttavoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3al restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3am. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0054](PNT-0054-sottoinsieme-talec-f3al-due-sia-nono-nome.md),
  [PNT-0051](PNT-0051-sottoinsieme-talec-f3ai-tre-sia-ottavo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/78
