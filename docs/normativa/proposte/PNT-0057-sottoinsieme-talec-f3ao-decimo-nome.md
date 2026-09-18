---
pnt: 0057
titolo: "Sottoinsieme TALE F3ao — decimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/80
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
---

# PNT-0057 — Sottoinsieme TALE F3ao — decimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0057 |
| Titolo | Sottoinsieme TALE F3ao — decimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/80 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0056 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ao-codice: `talec.seed` decimo nome; oracolo `verifica-f3ao-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3an ([PNT-0056](PNT-0056-sottoinsieme-talec-f3an-catena10.md))
sul path a **un** binding (come F3ak su F3aj): il **decimo** operando può essere
un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun undicesimo operando.

## 3. Motivazione

### 3.1 Problema

F3ak…F3am ammettono il nono nome; F3an ammette dieci operandi ma solo letterali
in coda. Con un binding, il decimo nome è il passo minimo oltre il nono.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3ajChiudi` → `F3anDopoNonoOp` con `has_bind=1` (env threadato).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Decimo nome su due/tre binding | Scope; F3ap+ |
| Catena a undici | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ao)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ao (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3an restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ao

Come F3ak + F3an.

### 5.3 Grammatica LL(1) F3ao

```text
ModuloF3ao ::= { Scarto } Binding { Scarto } PeriodoCatena10 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena10 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando10 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando10 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando10` nome = nome bound oppure
letterale; niente undicesimo.

### 5.4 Forma TALE-0 F3ao

Come PNT-0053 / PNT-0056, con decimo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002.

### 5.6 Programma canone F3ao

[`docs/normativa/vettori/exit42-sia-catena10-nome.tale.txt`](../vettori/exit42-sia-catena10-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 33 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ao-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0056. SEMANTICA-002 se decimo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ao in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ao-0 | Bozza + [#80](https://github.com/gpicchiarelli/TALE/issues/80) | **Fatto** |
| F3ao-1 | Vettori + `verifica-f3ao-tale` | **Fatto** |
| F3ao-norma | Accettazione PNT-0057 | **Chiuso** — Accettata |
| F3ao-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un binding; decimo operando nome|letterale.
2. Path canone: `exit42-sia-catena10-nome.tale.txt`.
3. Due/tre binding e undici+: fuori F3ao.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ak+F3an.
- F2…F3an restano ammessi.

### 6.2 Proprietà non garantite

- Decimo nome su N=2/3; parentesi; undici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ao-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #80

Conformità: INDICE = Accettata; F3ao-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato in F3ajChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3an restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ao. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0056](PNT-0056-sottoinsieme-talec-f3an-catena10.md),
  [PNT-0053](PNT-0053-sottoinsieme-talec-f3ak-nono-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/80
