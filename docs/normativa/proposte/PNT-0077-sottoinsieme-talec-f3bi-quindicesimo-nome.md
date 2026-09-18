---
pnt: 0077
titolo: "Sottoinsieme TALE F3bi — quindicesimo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/100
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
  - 0063
  - 0064
  - 0065
  - 0066
  - 0067
  - 0068
  - 0069
  - 0070
  - 0071
  - 0072
  - 0073
  - 0074
  - 0075
  - 0076
---

# PNT-0077 — Sottoinsieme TALE F3bi — quindicesimo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0077 |
| Titolo | Sottoinsieme TALE F3bi — quindicesimo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/100 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0076 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3bi-codice: `talec.seed` quindicesimo nome; oracolo `verifica-f3bi-tale`; FILE_CAP host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3bh ([PNT-0076](PNT-0076-sottoinsieme-talec-f3bh-catena15.md))
e F3be ([PNT-0073](PNT-0073-sottoinsieme-talec-f3be-quattordicesimo-nome.md)) con un
**quindicesimo** operando che può essere il **nome** del binding `sia` (un solo
binding). Operandi intermedi restano letterali o il nome bound; associatività a
sinistra; M in **0…255**. Nessuna parentesi, nessun sedicesimo, nessun secondo
binding in coda.

## 3. Motivazione

### 3.1 Problema

F3bh ammette quindici letterali; F3be ammette quattordicesimo nome. Manca il
quindicesimo nome su un binding.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Hook su `F3bhDopoQuattordicesimoOp` con `has_bind=1` (env threadato anche sul
path lit14 → peek OP14).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Due/tre binding | Separati (F3bj/F3bk) |
| Parentesi | Fuori scope Onda F minima |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3bi)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3bi (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3bh restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3bi

Come F3be + F3bh.

### 5.3 Grammatica LL(1) F3bi

```text
ModuloF3bi ::= Binding { Scarto } PeriodoCatena15Nome { Scarto }
Binding ::= 'sia' Ident ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena15Nome ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando '.'
Operando ::= LetteraleIntero | Ident
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: un binding; quindici operandi; quattordici OP; N ∈ lit|nome bound.

### 5.4 Forma TALE-0 F3bi

Come PNT-0076/0073, con N in coda risolto dal binding.

### 5.5 Semantica

Associatività a sinistra; unbound → SEMANTICA-002; overflow → SEMANTICA-001.

### 5.6 Programma canone F3bi

[`docs/normativa/vettori/exit42-sia-catena15-nome.tale.txt`](../vettori/exit42-sia-catena15-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 28 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3bi-tale`. Attuazione: `src/seed/talec.seed` (env su lit14; `has_bind=1`).

### 5.7 Diagnostiche

Eredita PNT-0016…0076.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3bi in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0064 §5.8 (`talec`/`talec-talo` host-primary).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3bi-0 | Bozza + [#100](https://github.com/gpicchiarelli/TALE/issues/100) | **Fatto** |
| F3bi-1 | Vettori + `verifica-f3bi-tale` | **Fatto** |
| F3bi-norma | Accettazione PNT-0077 | **Chiuso** — Accettata |
| F3bi-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Un solo binding; quindicesimo = nome bound o letterale.
2. Path canone: `exit42-sia-catena15-nome.tale.txt`.
3. Due/tre binding e sedici+: fuori F3bi.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3be+F3bh.
- F2…F3bh restano ammessi.

### 6.2 Proprietà non garantite

- Due/tre binding in coda; parentesi; sedici+; parità C2.

## 7. Verifica

Checklist Accettazione:

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3bi-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #100

Conformità: INDICE = Accettata; F3bi-codice verde; FILE_CAP host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env threadato su lit14; §5.8 host-primary |
| Confusione Bozza/canone | Oracolo ≠ talec; Seed allineato |

## 9. Evoluzione e compatibilità

- F2…F3bh restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3bi. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0076](PNT-0076-sottoinsieme-talec-f3bh-catena15.md),
  [PNT-0073](PNT-0073-sottoinsieme-talec-f3be-quattordicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/100
