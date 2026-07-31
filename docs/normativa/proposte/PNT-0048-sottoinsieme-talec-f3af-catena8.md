---
pnt: 0048
titolo: "Sottoinsieme TALE F3af — catena a otto operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/71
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
---

# PNT-0048 — Sottoinsieme TALE F3af — catena a otto operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0048 |
| Titolo | Sottoinsieme TALE F3af — catena a otto operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/71 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0047 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3af-codice: `talec.seed` catena a 8; oracolo `verifica-f3af-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ab ([PNT-0044](PNT-0044-sottoinsieme-talec-f3ab-catena7.md))
con un **ottavo** operando **letterale** e un settimo operatore OP ∈ {`più`,
`meno`, `per`}, associatività **a sinistra**. H è sempre `LetteraleIntero` in
**0…255**. Nessuna parentesi, nessun nono operando, nessun ottavo nome.

## 3. Motivazione

### 3.1 Problema

F3ab / F3ac…F3ae fissano al più sette operandi. Serve lo stesso passo minimo
verso catene a otto, partendo dai soli letterali (come F3ab rispetto a F3r).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook sulla chiusura F3ab (`F3abChiudi`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Nono+ operando | Oltre F3af minimo; [PNT-0052](PNT-0052-sottoinsieme-talec-f3aj-catena9.md) F3aj |
| Ottavo operando nome | Scope; [PNT-0049](PNT-0049-sottoinsieme-talec-f3ag-ottavo-nome.md) F3ag+ |
| Precedenza / parentesi | Premature |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3af)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3af (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3ae restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3af

Come F3ab / F3r.

### 5.3 Grammatica LL(1) F3af

```text
ModuloF3afCanone ::= { Scarto } PeriodoCatena8Lit { Scarto }
PeriodoCatena8Lit ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **otto** letterali e **sette** OP; associatività a sinistra.
2. Ogni letterale e ogni mid intermedio ∈ **0…255**.
3. Look-ahead: dopo mid a sette, OP → F3af; `.` → F3ab.

### 5.4 Forma TALE-0 F3af

Come PNT-0017 §5.4 / PNT-0044, con otto letterali.

### 5.5 Semantica

Come PNT-0017 §5.5 / PNT-0044.

### 5.6 Programma canone F3af

[`docs/normativa/vettori/exit42-lit-catena8.tale.txt`](../vettori/exit42-lit-catena8.tale.txt)

```text
restituisce 35 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3af-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0047. SEMANTICA-001 su overflow; SINTASSI-002 se ottavo
non letterale o catena troppo corta per l’oracolo F3af.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3af in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3af-0 | Bozza + [#71](https://github.com/gpicchiarelli/TALE/issues/71) | **Fatto** |
| F3af-1 | Vettori + `verifica-f3af-tale` | **Fatto** |
| F3af-norma | Accettazione PNT-0048 | **Chiuso** — Accettata |
| F3af-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Otto letterali; settimo OP; associatività a sinistra.
2. Path canone: `exit42-lit-catena8.tale.txt`.
3. Ottavo nome e nove+: fuori F3af.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ab.
- F2…F3ae restano ammessi.

### 6.2 Proprietà non garantite

- Ottavo nome; parentesi; nove+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3af-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #71

Conformità: INDICE = Accettata; F3af-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek in F3abChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3ae restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3af. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0044](PNT-0044-sottoinsieme-talec-f3ab-catena7.md),
  [PNT-0034](PNT-0034-sottoinsieme-talec-f3r-catena6.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/71
