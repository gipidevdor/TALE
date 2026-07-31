---
pnt: 0056
titolo: "Sottoinsieme TALE F3an — catena a dieci operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/79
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
---

# PNT-0056 — Sottoinsieme TALE F3an — catena a dieci operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0056 |
| Titolo | Sottoinsieme TALE F3an — catena a dieci operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/79 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0055 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3an-codice: `talec.seed` catena a 10; oracolo `verifica-f3an-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3aj ([PNT-0052](PNT-0052-sottoinsieme-talec-f3aj-catena9.md))
con un **decimo** operando **letterale** e un nono operatore OP ∈ {`più`,
`meno`, `per`}, associatività **a sinistra**. J è sempre `LetteraleIntero` in
**0…255**. Nessuna parentesi, nessun undicesimo operando, nessun decimo nome.
**Bozza ≠ Accettata**: niente F3an in `talec.seed` finché Accettata.

## 3. Motivazione

### 3.1 Problema

F3aj / F3ak…F3am fissano al più nove operandi. Serve lo stesso passo minimo
verso catene a dieci, partendo dai soli letterali (come F3aj rispetto a F3af).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook sulla chiusura F3aj (`F3ajChiudi` → `F3ajOppureF3an`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Undicesimo+ operando | Oltre F3an minimo |
| Decimo operando nome | Scope; F3ao+ |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3an)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3an (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3am restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3an

Come F3aj / F3af.

### 5.3 Grammatica LL(1) F3an

```text
ModuloF3anCanone ::= { Scarto } PeriodoCatena10Lit { Scarto }
PeriodoCatena10Lit ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: zero binding sul canone; dieci letterali; nove OP; niente undicesimo.

### 5.4 Forma TALE-0 F3an

Come PNT-0052, con decimo letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001.

### 5.6 Programma canone F3an

[`docs/normativa/vettori/exit42-lit-catena10.tale.txt`](../vettori/exit42-lit-catena10.tale.txt)

```text
restituisce 33 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3an-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0055.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3an in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3an-0 | Bozza + [#79](https://github.com/gpicchiarelli/TALE/issues/79) | **Fatto** |
| F3an-1 | Vettori + `verifica-f3an-tale` | **Fatto** |
| F3an-norma | Accettazione PNT-0056 | **Chiuso** — Accettata |
| F3an-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Dieci letterali; nove OP; zero binding sul canone.
2. Path canone: `exit42-lit-catena10.tale.txt`.
3. Decimo nome e undici+: fuori F3an.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3aj.
- F2…F3am restano ammessi.

### 6.2 Proprietà non garantite

- Decimo nome; parentesi; undici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3an-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #79

Conformità: INDICE = Accettata; F3an-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3ajChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3am restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3an. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0052](PNT-0052-sottoinsieme-talec-f3aj-catena9.md),
  [PNT-0055](PNT-0055-sottoinsieme-talec-f3am-tre-sia-nono-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/79
