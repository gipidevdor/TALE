---
pnt: 0060
titolo: "Sottoinsieme TALE F3ar — catena a undici operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/83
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
---

# PNT-0060 — Sottoinsieme TALE F3ar — catena a undici operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0060 |
| Titolo | Sottoinsieme TALE F3ar — catena a undici operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/83 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0059 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ar-codice: `talec.seed` catena a 11; oracolo `verifica-f3ar-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3an ([PNT-0056](PNT-0056-sottoinsieme-talec-f3an-catena10.md))
con un **undicesimo** operando **letterale** e un decimo operatore OP ∈ {`più`,
`meno`, `per`}, associatività **a sinistra**. K è sempre `LetteraleIntero` in
**0…255**. Nessuna parentesi, nessun dodicesimo operando, nessun undicesimo nome.
**Bozza ≠ Accettata**: niente F3ar in `talec.seed` finché Accettata.

## 3. Motivazione

### 3.1 Problema

F3an / F3ao…F3aq fissano al più dieci operandi. Serve lo stesso passo minimo
verso catene a undici, partendo dai soli letterali (come F3an rispetto a F3aj).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook sulla chiusura F3an (`F3anChiudi` → `F3anOppureF3ar`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Dodicesimo+ operando | Oltre F3ar minimo |
| Undicesimo operando nome | Scope; F3as+ |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ar)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ar (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3aq restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ar

Come F3an / F3aj.

### 5.3 Grammatica LL(1) F3ar

```text
ModuloF3arCanone ::= { Scarto } PeriodoCatena11Lit { Scarto }
PeriodoCatena11Lit ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: zero binding nel canone; undici letterali; dieci OP; niente dodicesimo.

### 5.4 Forma TALE-0 F3ar

Come PNT-0056, con undicesimo letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001.

### 5.6 Programma canone F3ar

[`docs/normativa/vettori/exit42-lit-catena11.tale.txt`](../vettori/exit42-lit-catena11.tale.txt)

```text
restituisce 32 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3ar-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0059.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ar in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ar-0 | Bozza + [#83](https://github.com/gpicchiarelli/TALE/issues/83) | **Fatto** |
| F3ar-1 | Vettori + `verifica-f3ar-tale` | **Fatto** |
| F3ar-norma | Accettazione PNT-0060 | **Chiuso** — Accettata |
| F3ar-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Undici letterali; dieci OP; zero binding nel canone.
2. Path canone: `exit42-lit-catena11.tale.txt`.
3. Undicesimo nome e dodici+: fuori F3ar.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3an.
- F2…F3aq restano ammessi.

### 6.2 Proprietà non garantite

- Undicesimo nome; parentesi; dodici+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ar-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #83

Conformità: INDICE = Accettata; F3ar-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3anChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3aq restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ar. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0056](PNT-0056-sottoinsieme-talec-f3an-catena10.md),
  [PNT-0052](PNT-0052-sottoinsieme-talec-f3aj-catena9.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/83
