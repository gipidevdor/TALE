---
pnt: 0042
titolo: "Sottoinsieme TALE F3z — sesto operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/65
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
---

# PNT-0042 — Sottoinsieme TALE F3z — sesto operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0042 |
| Titolo | Sottoinsieme TALE F3z — sesto operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/65 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0041 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3z-codice: `talec.seed` sesto nome su due binding; oracolo `verifica-f3z-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3y ([PNT-0041](PNT-0041-sottoinsieme-talec-f3y-sesto-nome.md))
sul path a **due** binding (F3w): il **sesto** operando di una catena può
essere un `Identificatore` coincidente con uno dei due nomi bound, oltre che
un `LetteraleIntero`. Nessun settimo operando.

## 3. Motivazione

### 3.1 Problema

F3y ammette il sesto nome solo con un binding. Con due `sia` (F3w) manca lo
stesso collegamento in coda a sei.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook: `has_bind=2` in `F3rDopoQuintoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Sesto nome su tre binding | Scope; [PNT-0043](PNT-0043-sottoinsieme-talec-f3aa-tre-sia-sesto-nome.md) F3aa |
| Catena a sette | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3z)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3z (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3y restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3z

Come F3w + F3y / F3r.

### 5.3 Grammatica LL(1) F3z

```text
ModuloF3z ::= { Scarto } Binding Binding { Scarto } PeriodoCatena6 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena6 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando6 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando6 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **due** binding distinti; `Operando6` nome ∈ {n1,n2}
oppure letterale; niente settimo.

### 5.4 Forma TALE-0 F3z

```text
Modulo
  binding1..2: BindingIntero
  corpo: RestituzioneCatena6
    f: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0034.

### 5.6 Programma canone F3z

[`docs/normativa/vettori/exit42-due-sia-catena6-nome.tale.txt`](../vettori/exit42-due-sia-catena6-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 37 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3z-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0041. SEMANTICA-002 se sesto nome unbound;
SEMANTICA-003 se nomi binding coincidenti.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3z in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3z-0 | Bozza + [#65](https://github.com/gpicchiarelli/TALE/issues/65) | **Fatto** |
| F3z-1 | Vettori + `verifica-f3z-tale` | **Fatto** |
| F3z-norma | Accettazione PNT-0042 | **Chiuso** — Accettata |
| F3z-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; sesto operando nome|letterale.
2. Path canone: `exit42-due-sia-catena6-nome.tale.txt`.
3. Tre binding e sette+: fuori F3z.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3w+F3y.
- F2…F3y restano ammessi.

### 6.2 Proprietà non garantite

- Sesto nome su N=3; parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3z-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #65

Conformità: INDICE = Accettata; F3z-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | has_bind=2 in F3rDopoQuintoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3y restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3z. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0041](PNT-0041-sottoinsieme-talec-f3y-sesto-nome.md),
  [PNT-0039](PNT-0039-sottoinsieme-talec-f3w-due-sia-quinto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/65
