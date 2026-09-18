---
pnt: 0063
titolo: "Sottoinsieme TALE F3au — undicesimo operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/86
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
---

# PNT-0063 — Sottoinsieme TALE F3au — undicesimo operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0063 |
| Titolo | Sottoinsieme TALE F3au — undicesimo operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/86 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0062 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3au-codice: `talec.seed` undicesimo nome su tre binding; oracolo `verifica-f3au-tale`; FILE_CAP `talec-talo` host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3at ([PNT-0062](PNT-0062-sottoinsieme-talec-f3at-due-sia-undicesimo-nome.md))
sul path a **tre** binding (F3aq): l’**undicesimo** operando può essere un
`Identificatore` coincidente con uno dei tre nomi bound, oltre che un
`LetteraleIntero`. Nessun dodicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3at ammette l’undicesimo nome solo con due binding. Con tre `sia` (F3aq) manca lo
stesso passo sulla coda a undici.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3arDopoDecimoOp` con `has_bind=3`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena a dodici | Separato |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3au)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3au (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3at restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3au

Come F3aq + F3at.

### 5.3 Grammatica LL(1) F3au

```text
ModuloF3au ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena11 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena11 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando11 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando11 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **tre** binding; nomi distinti; `Operando11` nome ∈
{nome₁, nome₂, nome₃} oppure letterale; niente dodicesimo.

### 5.4 Forma TALE-0 F3au

Come PNT-0059 / PNT-0062, con undicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002; doppio nome → SEMANTICA-003.

### 5.6 Programma canone F3au

[`docs/normativa/vettori/exit42-tre-sia-catena11-nome.tale.txt`](../vettori/exit42-tre-sia-catena11-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 32 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3au-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0062. SEMANTICA-002 se undicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3au in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8. `talec-talo.seedbc` oltre 64 KiB → host-primary
(`TalecTaloExit42`); emit `--talec-talo --write` salta il golden VM; `talec.seedbc`
resta sotto tetto e si aggiorna.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3au-0 | Bozza + [#86](https://github.com/gpicchiarelli/TALE/issues/86) | **Fatto** |
| F3au-1 | Vettori + `verifica-f3au-tale` | **Fatto** |
| F3au-norma | Accettazione PNT-0063 | **Chiuso** — Accettata |
| F3au-codice | `talec` + prove | §5.1; FILE_CAP `talec-talo` |

### 5.10 Decisioni chiuse

1. Tre binding; undicesimo operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena11-nome.tale.txt`.
3. Dodici+: fuori F3au.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3aq+F3at.
- F2…F3at restano ammessi.

### 6.2 Proprietà non garantite

- Parentesi; dodici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3au-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #86

Conformità: INDICE = Accettata; F3au-codice verde; FILE_CAP `talec-talo` host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env già in F3arDopoDecimoOp; §5.8 host-primary `talec-talo` |

## 9. Evoluzione e compatibilità

- F2…F3at restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3au. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0062](PNT-0062-sottoinsieme-talec-f3at-due-sia-undicesimo-nome.md),
  [PNT-0059](PNT-0059-sottoinsieme-talec-f3aq-tre-sia-decimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/86
