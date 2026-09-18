---
pnt: 0062
titolo: "Sottoinsieme TALE F3at — undicesimo operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/85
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
---

# PNT-0062 — Sottoinsieme TALE F3at — undicesimo operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0062 |
| Titolo | Sottoinsieme TALE F3at — undicesimo operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/85 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0061 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3at-codice: `talec.seed` undicesimo nome su due binding; oracolo `verifica-f3at-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3as ([PNT-0061](PNT-0061-sottoinsieme-talec-f3as-undicesimo-nome.md))
sul path a **due** binding (F3ap): l’**undicesimo** operando può essere un
`Identificatore` coincidente con uno dei due nomi bound, oltre che un
`LetteraleIntero`. Nessun dodicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3as ammette l’undicesimo nome solo con un binding. Con due `sia` (F3ap) manca lo
stesso passo sulla coda a undici.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3arDopoDecimoOp` con `has_bind=2`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Undicesimo nome su tre binding | Scope; F3au |
| Catena a dodici | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3at)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3at (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3as restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3at

Come F3ap + F3as.

### 5.3 Grammatica LL(1) F3at

```text
ModuloF3at ::= { Scarto } Binding Binding { Scarto } PeriodoCatena11 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena11 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando11 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando11 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding; nomi distinti; `Operando11` nome ∈
{nome₁, nome₂} oppure letterale; niente dodicesimo.

### 5.4 Forma TALE-0 F3at

Come PNT-0058 / PNT-0061, con undicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3at

[`docs/normativa/vettori/exit42-due-sia-catena11-nome.tale.txt`](../vettori/exit42-due-sia-catena11-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 32 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3at-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0061. SEMANTICA-002 se undicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3at in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3at-0 | Bozza + [#85](https://github.com/gpicchiarelli/TALE/issues/85) | **Fatto** |
| F3at-1 | Vettori + `verifica-f3at-tale` | **Fatto** |
| F3at-norma | Accettazione PNT-0062 | **Chiuso** — Accettata |
| F3at-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; undicesimo operando nome|letterale.
2. Path canone: `exit42-due-sia-catena11-nome.tale.txt`.
3. Tre binding e dodici+: fuori F3at.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ap+F3as.
- F2…F3as restano ammessi.

### 6.2 Proprietà non garantite

- Undicesimo nome su N=3; parentesi; dodici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3at-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #85

Conformità: INDICE = Accettata; F3at-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3arDopoDecimoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3as restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3at. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0061](PNT-0061-sottoinsieme-talec-f3as-undicesimo-nome.md),
  [PNT-0058](PNT-0058-sottoinsieme-talec-f3ap-due-sia-decimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/85
