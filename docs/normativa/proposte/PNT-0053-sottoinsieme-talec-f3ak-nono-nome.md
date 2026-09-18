---
pnt: 0053
titolo: "Sottoinsieme TALE F3ak — nono operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/76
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
---

# PNT-0053 — Sottoinsieme TALE F3ak — nono operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0053 |
| Titolo | Sottoinsieme TALE F3ak — nono operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/76 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0052 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ak-codice: `talec.seed` nono nome; oracolo `verifica-f3ak-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3aj ([PNT-0052](PNT-0052-sottoinsieme-talec-f3aj-catena9.md))
sul path a **un** binding (come F3ag su F3af): il **nono** operando può essere
un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun decimo operando. **Bozza ≠ Accettata**: niente F3ak
in `talec.seed` finché Accettata.

## 3. Motivazione

### 3.1 Problema

F3ag…F3ai ammettono l’ottavo nome; F3aj ammette nove operandi ma solo letterali
in coda. Con un binding, il nono nome è il passo minimo oltre l’ottavo.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3afChiudi` → `F3ajDopoOttavoOp` con `has_bind=1` (env threadato).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Nono nome su due/tre binding | Scope; [PNT-0054](PNT-0054-sottoinsieme-talec-f3al-due-sia-nono-nome.md) F3al+ |
| Catena a dieci | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ak)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ak (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3aj restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ak

Come F3ag + F3aj.

### 5.3 Grammatica LL(1) F3ak

```text
ModuloF3ak ::= { Scarto } Binding { Scarto } PeriodoCatena9 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena9 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando9 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando9 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando9` nome = nome bound oppure
letterale; niente decimo.

### 5.4 Forma TALE-0 F3ak

Come PNT-0049 / PNT-0052, con nono operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002.

### 5.6 Programma canone F3ak

[`docs/normativa/vettori/exit42-sia-catena9-nome.tale.txt`](../vettori/exit42-sia-catena9-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 34 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ak-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0052. SEMANTICA-002 se nono nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ak in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ak-0 | Bozza + [#76](https://github.com/gpicchiarelli/TALE/issues/76) | **Fatto** |
| F3ak-1 | Vettori + `verifica-f3ak-tale` | **Fatto** |
| F3ak-norma | Accettazione PNT-0053 | **Chiuso** — Accettata |
| F3ak-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un binding; nono operando nome|letterale.
2. Path canone: `exit42-sia-catena9-nome.tale.txt`.
3. Due/tre binding e dieci+: fuori F3ak.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ag+F3aj.
- F2…F3aj restano ammessi.

### 6.2 Proprietà non garantite

- Nono nome su N=2/3; parentesi; dieci+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ak-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #76

Conformità: INDICE = Accettata; F3ak-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato in F3afChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3aj restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ak. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0052](PNT-0052-sottoinsieme-talec-f3aj-catena9.md),
  [PNT-0049](PNT-0049-sottoinsieme-talec-f3ag-ottavo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/76
