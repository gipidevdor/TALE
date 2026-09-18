---
pnt: 0061
titolo: "Sottoinsieme TALE F3as — undicesimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/84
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
---

# PNT-0061 — Sottoinsieme TALE F3as — undicesimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0061 |
| Titolo | Sottoinsieme TALE F3as — undicesimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/84 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0060 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3as-codice: `talec.seed` undicesimo nome; oracolo `verifica-f3as-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ar ([PNT-0060](PNT-0060-sottoinsieme-talec-f3ar-catena11.md))
sul path a **un** binding (come F3ao su F3an): l’**undicesimo** operando può essere
un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun dodicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3ao…F3aq ammettono il decimo nome; F3ar ammette undici operandi ma solo letterali
in coda. Con un binding, l’undicesimo nome è il passo minimo oltre il decimo.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3anChiudi` → `F3arDopoDecimoOp` con `has_bind=1` (env threadato).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Undicesimo nome su due/tre binding | Scope; F3at+ |
| Catena a dodici | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3as)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3as (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ar restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3as

Come F3ao + F3ar.

### 5.3 Grammatica LL(1) F3as

```text
ModuloF3as ::= { Scarto } Binding { Scarto } PeriodoCatena11 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena11 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando11 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando11 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando11` nome = nome bound oppure
letterale; niente dodicesimo.

### 5.4 Forma TALE-0 F3as

Come PNT-0057 / PNT-0060, con undicesimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002.

### 5.6 Programma canone F3as

[`docs/normativa/vettori/exit42-sia-catena11-nome.tale.txt`](../vettori/exit42-sia-catena11-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 32 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3as-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0060. SEMANTICA-002 se undicesimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3as in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3as-0 | Bozza + [#84](https://github.com/gpicchiarelli/TALE/issues/84) | **Fatto** |
| F3as-1 | Vettori + `verifica-f3as-tale` | **Fatto** |
| F3as-norma | Accettazione PNT-0061 | **Chiuso** — Accettata |
| F3as-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un binding; undicesimo operando nome|letterale.
2. Path canone: `exit42-sia-catena11-nome.tale.txt`.
3. Due/tre binding e dodici+: fuori F3as.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ao+F3ar.
- F2…F3ar restano ammessi.

### 6.2 Proprietà non garantite

- Undicesimo nome su N=2/3; parentesi; dodici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3as-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #84

Conformità: INDICE = Accettata; F3as-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato in F3anChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ar restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3as. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0060](PNT-0060-sottoinsieme-talec-f3ar-catena11.md),
  [PNT-0057](PNT-0057-sottoinsieme-talec-f3ao-decimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/84
