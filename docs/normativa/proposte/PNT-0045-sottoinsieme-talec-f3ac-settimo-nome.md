---
pnt: 0045
titolo: "Sottoinsieme TALE F3ac — settimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/68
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
---

# PNT-0045 — Sottoinsieme TALE F3ac — settimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0045 |
| Titolo | Sottoinsieme TALE F3ac — settimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/68 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0044 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ac-codice: `talec.seed` settimo nome; oracolo `verifica-f3ac-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ab ([PNT-0044](PNT-0044-sottoinsieme-talec-f3ab-catena7.md))
sul path a **un** binding (F3y): il **settimo** operando di una catena può
essere un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun ottavo operando.

## 3. Motivazione

### 3.1 Problema

F3y…F3aa ammettono il sesto nome; F3ab ammette sette operandi ma solo letterali
in coda. Con un binding, il settimo nome è il passo minimo oltre il sesto.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3rChiudi` → `F3abDopoSestoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Settimo nome su due/tre binding | Scope; F3ad+ |
| Catena a otto | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ac)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ac (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ab restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ac

Come F3y + F3ab.

### 5.3 Grammatica LL(1) F3ac

```text
ModuloF3ac ::= { Scarto } Binding { Scarto } PeriodoCatena7 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena7 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando7 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando7 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando7` nome = quel nome oppure
letterale; niente ottavo.

### 5.4 Forma TALE-0 F3ac

Come PNT-0017 §5.4 / PNT-0044, con settimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002.

### 5.6 Programma canone F3ac

[`docs/normativa/vettori/exit42-sia-catena7-nome.tale.txt`](../vettori/exit42-sia-catena7-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 36 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ac-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0044. SEMANTICA-002 se settimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ac in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ac-0 | Bozza + [#68](https://github.com/gpicchiarelli/TALE/issues/68) | **Fatto** |
| F3ac-1 | Vettori + `verifica-f3ac-tale` | **Fatto** |
| F3ac-norma | Accettazione PNT-0045 | **Chiuso** — Accettata |
| F3ac-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un solo binding; settimo operando nome|letterale.
2. Path canone: `exit42-sia-catena7-nome.tale.txt`.
3. Due/tre binding e otto+: fuori F3ac.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3y+F3ab.
- F2…F3ab restano ammessi.

### 6.2 Proprietà non garantite

- Settimo nome su N>1; parentesi; otto+; parità C2.
  (due binding: [PNT-0046](PNT-0046-sottoinsieme-talec-f3ad-due-sia-settimo-nome.md))

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ac-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #68

Conformità: INDICE = Accettata; F3ac-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env attraverso F3rChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ab restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ac. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0044](PNT-0044-sottoinsieme-talec-f3ab-catena7.md),
  [PNT-0041](PNT-0041-sottoinsieme-talec-f3y-sesto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/68
