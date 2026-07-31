---
pnt: 0064
titolo: "Sottoinsieme TALE F3av — catena a dodici operandi letterali"
stato: Accettata
tipo: Standard
creata: 2026-07-31
aggiornata: 2026-07-31
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/87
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
---

# PNT-0064 — Sottoinsieme TALE F3av — catena a dodici operandi letterali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0064 |
| Titolo | Sottoinsieme TALE F3av — catena a dodici operandi letterali |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-31 |
| Aggiornata | 2026-07-31 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/87 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0063 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3av-codice: `talec.seed` catena a 12; oracolo `verifica-f3av-tale`; FILE_CAP `talec`/`talec-talo` host-primary |

## 2. Abstract

Questa proposta, **Accettata**, estende F3ar ([PNT-0060](PNT-0060-sottoinsieme-talec-f3ar-catena11.md))
con un **dodicesimo** operando **letterale** e un undicesimo operatore OP ∈ {`più`,
`meno`, `per`}, associatività **a sinistra**. L è sempre `LetteraleIntero` in
**0…255**. Nessuna parentesi, nessun tredicesimo operando, nessun dodicesimo nome.

## 3. Motivazione

### 3.1 Problema

F3ar…F3au fissano al più undici operandi. Serve lo stesso passo minimo verso
catene a dodici, partendo dai soli letterali (come F3ar rispetto a F3an).

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook sulla chiusura F3ar (`F3arChiudi` → `F3arOppureF3av`).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Dodicesimo nome | Separato (dopo F3av) |
| Parentesi | Fuori scope Onda F minima |
| Alzare FILE_CAP seed-vm | Separato; host-primary per ora |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3av)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3av (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3au restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3av

Come F3ar (PNT-0060 §5.2).

### 5.3 Grammatica LL(1) F3av

```text
ModuloF3av ::= { Scarto } PeriodoCatena12 { Scarto }
PeriodoCatena12 ::= 'restituisce' LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero Op LetteraleIntero '.'
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: zero binding; esattamente **dodici** letterali; undici OP; niente tredicesimo.

### 5.4 Forma TALE-0 F3av

Come PNT-0060, con undicesimo OP e dodicesimo letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001.

### 5.6 Programma canone F3av

[`docs/normativa/vettori/exit42-lit-catena12.tale.txt`](../vettori/exit42-lit-catena12.tale.txt)

```text
restituisce 31 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.
```

Oracolo: `make verifica-f3av-tale`. Attuazione Seed: `talec.seed` (Accettata).

### 5.7 Diagnostiche

Eredita PNT-0016…0063.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3av in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8 / PNT-0063 §5.8. Emit `--talec` / `--talec-talo`
oltre 64 KiB → host-primary (`TalecExit42` / `TalecTaloExit42`); golden VM
congelati (post-F3au: `talec` 65232 B; `talec-talo` 65525 B).

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3av-0 | Bozza + [#87](https://github.com/gpicchiarelli/TALE/issues/87) | **Fatto** |
| F3av-1 | Vettori + `verifica-f3av-tale` | **Fatto** |
| F3av-norma | Accettazione PNT-0064 | **Chiuso** — Accettata |
| F3av-codice | `talec` + prove | §5.1; FILE_CAP host-primary |

### 5.10 Decisioni chiuse

1. Dodici letterali; undici OP; zero binding in canone.
2. Path canone: `exit42-lit-catena12.tale.txt`.
3. Dodicesimo nome e tredici+: fuori F3av.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ar letterali.
- F2…F3au restano ammessi.

### 6.2 Proprietà non garantite

- Dodicesimo nome; parentesi; tredici+; parità C2; FILE_CAP illimitato.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3av-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #87

Conformità: INDICE = Accettata; F3av-codice verde; FILE_CAP `talec`/`talec-talo` host-primary.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Peek su F3arChiudi; §5.8 host-primary `talec`/`talec-talo` |

## 9. Evoluzione e compatibilità

- F2…F3au restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3av. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0060](PNT-0060-sottoinsieme-talec-f3ar-catena11.md),
  [PNT-0063](PNT-0063-sottoinsieme-talec-f3au-tre-sia-undicesimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/87
