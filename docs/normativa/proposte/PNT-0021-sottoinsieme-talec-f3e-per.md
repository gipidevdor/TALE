---
pnt: 0021
titolo: "Sottoinsieme TALE F3e — restituisce nome per nome"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/44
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
---

# PNT-0021 — Sottoinsieme TALE F3e — `restituisce` nome `per` nome

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0021 |
| Titolo | Sottoinsieme TALE F3e — restituisce nome per nome |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/44 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016, PNT-0017, PNT-0018, PNT-0019, PNT-0020 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3e-codice: `talec.seed` analizza `per`; oracolo `verifica-f3e-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3d
([PNT-0020](PNT-0020-sottoinsieme-talec-f3d-meno.md)): esattamente **due**
binding `sia` e un periodo `restituisce nome1 per nome2.` dove entrambi i nomi
sono bound a `Intero` e il prodotto denotato sta in **0…255**. Terzo
operatore aritmetico del profilo F3; nessuna mutabilità, nessun altro operatore,
nessuna RI.

## 3. Motivazione

### 3.1 Problema

PNT-0019 §4 / PNT-0020 §6.2 rinviavano `per` a PNT dedicate. Serve il passo
moltiplicativo senza aprire N>2 binding, espressioni miste né §50.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

La moltiplicazione di `Intero` è norma di linguaggio (PNT-0001) e contratto di
emissione di `talec` verso `RestituzioneProcesso(prodotto)` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Solo letterali (`21 per 2`) | Non esercita i binding |
| Espressioni miste `più`/`meno`/`per` | Oltre F3e minimo |
| Precedenza / parentesi | Premature |
| Sinonimi ASCII di `per` (es. `*`) | Vietati da PNT-0001 §5 |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3e)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3e (§5.2–§5.6);
2. `talec` → `taleas`/`taleld` → Mach-O con uscita = prodotto dei due valori
   bound (canone di regressione: **42**);
3. F2…F3d restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3e

Oltre F3d (PNT-0020 §5.2):

| Classe | Forma | Note |
| --- | --- | --- |
| Operatore binario | `per` | ASCII lettere; non glue; nessun sinonimo |

Restano: `sia`, `Intero`, `restituisce`, `più`, `meno`, identificatori (solo
lettere ASCII), letterali, `.`, `:`, `=`, commenti `;`, scarto.

### 5.3 Grammatica LL(1) F3e

```text
ModuloF3e     ::= { Scarto } Binding { Scarto } Binding { Scarto } PeriodoPer { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoPer    ::= 'restituisce' Identificatore 'per' Identificatore '.'
Identificatore ::= Lettera { Lettera }
```

Invarianti:

1. Esattamente **due** `Binding` e **un** `PeriodoPer` per modulo F3e.
2. I due identificatori di binding sono **distinti** (come F3b; altrimenti
   `TALE-E-TALEC-SEMANTICA-003`).
3. Entrambi gli operandi di `per` coincidono con binding esistenti (ordine
   libero; stesso nome due volte ammesso se bound una volta);
   operando assente → `TALE-E-TALEC-SEMANTICA-002`.
4. Prodotto denotato fuori **0…255** → `TALE-E-TALEC-SEMANTICA-001` (codice
   Seed **1004**).
5. Moduli F2…F3d restano ammessi (look-ahead: dopo `restituisce` nome, se
   segue `per` → F3e; se segue `meno` → F3d; se segue `più` → F3c; se segue
   `.` → F3a/F3b).

### 5.4 Forma TALE-0 F3e

```text
Modulo
  binding1: BindingIntero
  binding2: BindingIntero
  corpo: RestituzioneProdotto
    sinistro: Identificatore
    destro: Identificatore
```

Semantica: `RestituzioneProcesso(val(sinistro) × val(destro))` con
moltiplicazione su naturali e controllo intervallo **0…255**. Nessuna RI.

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 per i binding. Gli operandi di `per` sono nomi, non
letterali.

### 5.6 Programma canone F3e

File normativo:

[`docs/normativa/vettori/exit42-per.tale.txt`](../vettori/exit42-per.tale.txt)

```text
sia a: Intero = 21.
sia b: Intero = 2.
restituisce a per b.
```

Abbassamento obbligatorio: funzionale a exit42 (stessi vettori A64/TALO/Mach-O
del canone F2 quando il prodotto è 42).

Oracolo host (≠ solo prodotto VM): `make verifica-f3e-tale`.
Attuazione Seed: `AnalizzaTale` / `Talec` su ingresso F3e.

### 5.7 Diagnostiche

Eredita PNT-0016…0020. Riusa:

| Codice | Quando |
| --- | --- |
| `TALE-E-TALEC-LESSICO-001` | Token `per` malformato / glue |
| `TALE-E-TALEC-SINTASSI-002` | `PeriodoPer` malformato |
| `TALE-E-TALEC-SEMANTICA-002` | Operando non bound |
| `TALE-E-TALEC-SEMANTICA-001` | Prodotto fuori **0…255** (1004) |
| `TALE-E-TALEC-SEMANTICA-003` | Binding duplicati (come F3b) |

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3e in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3e-0 | Bozza + [#44](https://github.com/gpicchiarelli/TALE/issues/44) | **Fatto** |
| F3e-1 | Vettori + `verifica-f3e-tale` | **Fatto** |
| F3e-norma | Accettazione PNT-0021 | **Chiuso** — Accettata |
| F3e-codice | `talec` + prove canone F3e | §5.1 |

### 5.10 Decisioni chiuse (ex proposte)

1. Unico nuovo operatore: `per` (`più`/`meno` restano F3c/F3d).
2. Esattamente due binding (riuso F3b); non tre operandi.
3. Operandini solo nomi bound (non letterali misti).
4. Path canone: `docs/normativa/vettori/exit42-per.tale.txt`.
5. Prodotto fuori intervallo → **1004** (SEMANTICA-001).
6. `restituisce b per a` ammesso; `a per a` ammesso se `a` bound una volta.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima, LL(1), lessico chiuso.
- F2 ⊆ F3a ⊆ F3b ⊆ F3c ⊆ F3d ⊆ F3e per accettazione ingressi.
- Nessuna chiusura §50 non dichiarata.

### 6.2 Proprietà non garantite

- Espressioni miste, N>2 binding, mutabilità, procedure, tipi non-`Intero`, RI,
  Fase 7, parità byte con golden C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8 compiuti; §5.10 chiuso
- [x] Oracolo `verifica-f3e-tale` + vettori
- [x] Nessuna duplicazione di PNT-0001
- [x] Attuazione `talec.seed` F3e + `prova-talec-exit42`
- [x] Consenso maintainer; chiusura #44

Conformità: INDICE = Accettata; F3e-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3c/F3d/F3e | Look-ahead `per` vs `meno` vs `più` |
| Overflow prodotto | SEMANTICA-001 / 1004 |
| Scope creep operatori | §4 / §5.10 |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3d restano ammessi.
- Nessuna deprecazione.
- Accettazione non richiede bump C2.

## 10. Profili

Obbligatoria per il profilo `talec` F3e. Non applicabile a
Seed v1 né a concorrenza (PNT-0011 Bozza).

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0020](PNT-0020-sottoinsieme-talec-f3d-meno.md),
  [PNT-0019](PNT-0019-sottoinsieme-talec-f3c-piu.md),
  [PNT-0018](PNT-0018-sottoinsieme-talec-f3b-due-sia.md),
  [PNT-0017](PNT-0017-sottoinsieme-talec-f3-sia.md),
  [PNT-0016](PNT-0016-sottoinsieme-talec-f2.md),
  [PNT-0013](PNT-0013-talec-fase6.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/44
