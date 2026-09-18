---
pnt: 0043
titolo: "Sottoinsieme TALE F3aa — sesto operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/66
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
---

# PNT-0043 — Sottoinsieme TALE F3aa — sesto operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0043 |
| Titolo | Sottoinsieme TALE F3aa — sesto operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/66 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0042 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3aa-codice: `talec.seed` sesto nome su tre binding; oracolo `verifica-f3aa-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3z ([PNT-0042](PNT-0042-sottoinsieme-talec-f3z-due-sia-sesto-nome.md))
sul path a **tre** binding (F3x): il **sesto** operando di una catena può
essere un `Identificatore` coincidente con uno dei tre nomi bound, oltre che
un `LetteraleIntero`. Nessun settimo operando.

## 3. Motivazione

### 3.1 Problema

F3z ammette il sesto nome solo con due binding. Con tre `sia` (F3x) manca lo
stesso collegamento in coda a sei.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook: `has_bind=3` in `F3rDopoQuintoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Catena a sette | Scope; [PNT-0044](PNT-0044-sottoinsieme-talec-f3ab-catena7.md) F3ab |
| Parentesi | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3aa)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3aa (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3z restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3aa

Come F3x + F3z / F3r.

### 5.3 Grammatica LL(1) F3aa

```text
ModuloF3aa ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena6 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena6 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando6 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando6 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **tre** binding distinti; `Operando6` nome ∈ {n1,n2,n3}
oppure letterale; niente settimo.

### 5.4 Forma TALE-0 F3aa

```text
Modulo
  binding1..3: BindingIntero
  corpo: RestituzioneCatena6
    f: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0034.

### 5.6 Programma canone F3aa

[`docs/normativa/vettori/exit42-tre-sia-catena6-nome.tale.txt`](../vettori/exit42-tre-sia-catena6-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 37 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3aa-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0042. SEMANTICA-002 se sesto nome unbound;
SEMANTICA-003 se nomi binding coincidenti.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3aa in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3aa-0 | Bozza + [#66](https://github.com/gpicchiarelli/TALE/issues/66) | **Fatto** |
| F3aa-1 | Vettori + `verifica-f3aa-tale` | **Fatto** |
| F3aa-norma | Accettazione PNT-0043 | **Chiuso** — Accettata |
| F3aa-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; sesto operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena6-nome.tale.txt`.
3. Sette+: fuori F3aa.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3x+F3z.
- F2…F3z restano ammessi.

### 6.2 Proprietà non garantite

- Parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3aa-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #66

Conformità: INDICE = Accettata; F3aa-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | has_bind=3 in F3rDopoQuintoOp; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3z restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3aa. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0042](PNT-0042-sottoinsieme-talec-f3z-due-sia-sesto-nome.md),
  [PNT-0040](PNT-0040-sottoinsieme-talec-f3x-tre-sia-quinto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/66
