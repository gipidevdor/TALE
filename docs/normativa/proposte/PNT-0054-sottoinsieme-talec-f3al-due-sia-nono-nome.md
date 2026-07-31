---
pnt: 0054
titolo: "Sottoinsieme TALE F3al — nono operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/77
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
---

# PNT-0054 — Sottoinsieme TALE F3al — nono operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0054 |
| Titolo | Sottoinsieme TALE F3al — nono operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/77 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0053 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3al-codice: `talec.seed` nono nome su due binding; oracolo `verifica-f3al-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ak ([PNT-0053](PNT-0053-sottoinsieme-talec-f3ak-nono-nome.md))
sul path a **due** binding (F3ah): il **nono** operando può essere un
`Identificatore` coincidente con uno dei due nomi bound, oltre che un
`LetteraleIntero`. Nessun decimo operando. **Bozza ≠ Accettata**: niente F3al
in `talec.seed` finché Accettata.

## 3. Motivazione

### 3.1 Problema

F3ak ammette il nono nome solo con un binding. Con due `sia` (F3ah) manca lo
stesso passo sulla coda a nove.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3ajDopoOttavoOp` con `has_bind=2`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Nono nome su tre binding | Scope; [PNT-0055](PNT-0055-sottoinsieme-talec-f3am-tre-sia-nono-nome.md) F3am |
| Catena a dieci | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3al)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3al (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ak restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3al

Come F3ah + F3ak.

### 5.3 Grammatica LL(1) F3al

```text
ModuloF3al ::= { Scarto } Binding Binding { Scarto } PeriodoCatena9 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena9 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando9 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando9 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding; nomi distinti; `Operando9` nome ∈
{nome₁, nome₂} oppure letterale; niente decimo.

### 5.4 Forma TALE-0 F3al

Come PNT-0050 / PNT-0053, con nono operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3al

[`docs/normativa/vettori/exit42-due-sia-catena9-nome.tale.txt`](../vettori/exit42-due-sia-catena9-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 34 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3al-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0053. SEMANTICA-002 se nono nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3al in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3al-0 | Bozza + [#77](https://github.com/gpicchiarelli/TALE/issues/77) | **Fatto** |
| F3al-1 | Vettori + `verifica-f3al-tale` | **Fatto** |
| F3al-norma | Accettazione PNT-0054 | **Chiuso** — Accettata |
| F3al-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; nono operando nome|letterale.
2. Path canone: `exit42-due-sia-catena9-nome.tale.txt`.
3. Tre binding e dieci+: fuori F3al.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ah+F3ak.
- F2…F3ak restano ammessi.

### 6.2 Proprietà non garantite

- Nono nome su N=3; parentesi; dieci+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3al-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #77

Conformità: INDICE = Accettata; F3al-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3ajDopoOttavoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ak restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3al. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0053](PNT-0053-sottoinsieme-talec-f3ak-nono-nome.md),
  [PNT-0050](PNT-0050-sottoinsieme-talec-f3ah-due-sia-ottavo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/77
