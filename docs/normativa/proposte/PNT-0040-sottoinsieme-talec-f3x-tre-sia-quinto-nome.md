---
pnt: 0040
titolo: "Sottoinsieme TALE F3x — quinto operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/63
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
---

# PNT-0040 — Sottoinsieme TALE F3x — quinto operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0040 |
| Titolo | Sottoinsieme TALE F3x — quinto operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/63 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0039 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3x-codice: `talec.seed` quinto nome su tre binding; oracolo `verifica-f3x-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3w ([PNT-0039](PNT-0039-sottoinsieme-talec-f3w-due-sia-quinto-nome.md))
sul path a **tre** binding (F3u): il **quinto** operando di una catena può
essere un `Identificatore` coincidente con uno dei tre nomi bound, oltre che
un `LetteraleIntero`. Il sesto resta solo letterale. Gate: Accettazione prima
di toccare `talec.seed`.

## 3. Motivazione

### 3.1 Problema

F3w ammette il quinto nome su due binding; con tre `sia` (F3u) manca lo stesso
collegamento in coda a cinque.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Sesto nome | Scope; [PNT-0041](PNT-0041-sottoinsieme-talec-f3y-sesto-nome.md) F3y+ |
| Catena a sette | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3x)

1. programma nel sottoinsieme F3x (§5.2–§5.6);
2. `talec` → **42**;
3. F2…F3w restano ammessi;
4. nessun bump C2 silenzioso.

### 5.2 Lessico F3x

Come F3u + F3q / F3w.

### 5.3 Grammatica LL(1) F3x

```text
ModuloF3x ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena5 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena5 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando5 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando5 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **tre** binding distinti a coppie; `Operando5` nome ∈
{n1,n2,n3} oppure letterale; sesto resta letterale.

### 5.4 Forma TALE-0 F3x

```text
Modulo
  binding1..3: BindingIntero
  corpo: RestituzioneCatena5
    e: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0033.

### 5.6 Programma canone F3x

[`docs/normativa/vettori/exit42-tre-sia-catena5-nome.tale.txt`](../vettori/exit42-tre-sia-catena5-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 38 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3x-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0039. SEMANTICA-002 se quinto nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3x in `talec.seed` ammessa.
FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3x-0 | Bozza + [#63](https://github.com/gpicchiarelli/TALE/issues/63) | **Fatto** |
| F3x-1 | Vettori + `verifica-f3x-tale` | **Fatto** |
| F3x-norma | Accettazione PNT-0040 | **Chiuso** — Accettata |
| F3x-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; quinto operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena5-nome.tale.txt`.
3. Sesto nome: fuori F3x.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3u+F3w.
- F2…F3w restano ammessi.

### 6.2 Proprietà non garantite

- Sesto nome; parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3x-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #63

Conformità: INDICE = Accettata; F3x-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | has_bind=3; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3w restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3x. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0039](PNT-0039-sottoinsieme-talec-f3w-due-sia-quinto-nome.md),
  [PNT-0037](PNT-0037-sottoinsieme-talec-f3u-tre-sia-quarto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/63
