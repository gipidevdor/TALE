---
pnt: 0052
titolo: "Sottoinsieme TALE F3aj — catena a nove operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/75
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
---

# PNT-0052 — Sottoinsieme TALE F3aj — catena a nove operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0052 |
| Titolo | Sottoinsieme TALE F3aj — catena a nove operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/75 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0051 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3aj-codice: `talec.seed` catena a 9; oracolo `verifica-f3aj-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3af ([PNT-0048](PNT-0048-sottoinsieme-talec-f3af-catena8.md))
con un **nono** operando **letterale** e un ottavo operatore OP ∈ {`più`,
`meno`, `per`}, associatività **a sinistra**. I è sempre `LetteraleIntero` in
**0…255**. Nessuna parentesi, nessun decimo operando, nessun nono nome.

## 3. Motivazione

### 3.1 Problema

F3af / F3ag…F3ai fissano al più otto operandi. Serve lo stesso passo minimo
verso catene a nove, partendo dai soli letterali (come F3af rispetto a F3ab).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook sulla chiusura F3af (`F3afChiudi` → `F3afOppureF3aj`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Decimo+ operando | Oltre F3aj minimo; [PNT-0056](PNT-0056-sottoinsieme-talec-f3an-catena10.md) F3an |
| Nono operando nome | Scope; [PNT-0053](PNT-0053-sottoinsieme-talec-f3ak-nono-nome.md) F3ak |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3aj)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3aj (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ai restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3aj

Come F3af / F3ab.

### 5.3 Grammatica LL(1) F3aj

```text
ModuloF3ajCanone ::= { Scarto } PeriodoCatena9Lit { Scarto }
PeriodoCatena9Lit ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: zero binding sul canone; nove letterali; otto OP; niente decimo.

### 5.4 Forma TALE-0 F3aj

Come PNT-0048, con nono letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001.

### 5.6 Programma canone F3aj

[`docs/normativa/vettori/exit42-lit-catena9.tale.txt`](../vettori/exit42-lit-catena9.tale.txt)

```text
restituisce 34 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3aj-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0051.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3aj in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3aj-0 | Bozza + [#75](https://github.com/gpicchiarelli/TALE/issues/75) | **Fatto** |
| F3aj-1 | Vettori + `verifica-f3aj-tale` | **Fatto** |
| F3aj-norma | Accettazione PNT-0052 | **Chiuso** — Accettata |
| F3aj-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Nove letterali; otto OP; zero binding sul canone.
2. Path canone: `exit42-lit-catena9.tale.txt`.
3. Nono nome e dieci+: fuori F3aj.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3af.
- F2…F3ai restano ammessi.

### 6.2 Proprietà non garantite

- Nono nome; parentesi; dieci+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3aj-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #75

Conformità: INDICE = Accettata; F3aj-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3afChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ai restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3aj. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0048](PNT-0048-sottoinsieme-talec-f3af-catena8.md),
  [PNT-0051](PNT-0051-sottoinsieme-talec-f3ai-tre-sia-ottavo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/75
