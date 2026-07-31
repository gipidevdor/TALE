---
pnt: 0020
titolo: "Sottoinsieme TALE F3d — restituisce nome meno nome"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/43
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0013
  - 0016
  - 0017
  - 0018
  - 0019
---

# PNT-0020 — Sottoinsieme TALE F3d — `restituisce` nome `meno` nome

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0020 |
| Titolo | Sottoinsieme TALE F3d — restituisce nome meno nome |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/43 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016, PNT-0017, PNT-0018, PNT-0019 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3d-codice: `talec.seed` analizza `meno`; oracolo `verifica-f3d-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3c
([PNT-0019](PNT-0019-sottoinsieme-talec-f3c-piu.md)): esattamente **due**
binding `sia` e un periodo `restituisce nome1 meno nome2.` dove entrambi i nomi
sono bound a `Intero` e la differenza denotata sta in **0…255**. Secondo
operatore aritmetico del profilo F3; nessuna mutabilità, nessun altro operatore,
nessuna RI.

## 3. Motivazione

### 3.1 Problema

PNT-0019 §4 / §6.2 rinviava `meno` a PNT dedicate. Serve il passo simmetrico
all’addizione senza aprire `per`, N>2 binding né §50.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

La sottrazione di `Intero` è norma di linguaggio (PNT-0001) e contratto di
emissione di `talec` verso `RestituzioneProcesso(differenza)` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Solo letterali (`44 meno 2`) | Non esercita i binding |
| Operatore `per` nello stesso passo | Scope creep; PNT dedicata |
| Espressioni miste `più`/`meno` | Oltre F3d minimo |
| Precedenza / parentesi | Premature |
| Sinonimi ASCII di `meno` | Vietati da PNT-0001 §5 |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3d)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3d (§5.2–§5.6);
2. `talec` → `taleas`/`taleld` → Mach-O con uscita = differenza dei due valori
   bound (canone di regressione: **42**);
3. F2…F3c restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3d

Oltre F3c (PNT-0019 §5.2):

| Classe | Forma | Note |
| --- | --- | --- |
| Operatore binario | `meno` | ASCII lettere; non glue; nessun sinonimo |

Restano: `sia`, `Intero`, `restituisce`, `più` (F3c), identificatori (solo
lettere ASCII), letterali, `.`, `:`, `=`, commenti `;`, scarto.

### 5.3 Grammatica LL(1) F3d

```text
ModuloF3d     ::= { Scarto } Binding { Scarto } Binding { Scarto } PeriodoMeno { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoMeno   ::= 'restituisce' Identificatore 'meno' Identificatore '.'
Identificatore ::= Lettera { Lettera }
```

Invarianti:

1. Esattamente **due** `Binding` e **un** `PeriodoMeno` per modulo F3d.
2. I due identificatori di binding sono **distinti** (come F3b; altrimenti
   `TALE-E-TALEC-SEMANTICA-003`).
3. Entrambi gli operandi di `meno` coincidono con binding esistenti (ordine
   libero; stesso nome due volte ammesso se bound una volta);
   operando assente → `TALE-E-TALEC-SEMANTICA-002`.
4. Differenza denotata fuori **0…255** (incluso risultato negativo) →
   `TALE-E-TALEC-SEMANTICA-001` (codice Seed **1004**).
5. Moduli F2…F3c restano ammessi (look-ahead: dopo `restituisce` nome, se
   segue `meno` → F3d; se segue `più` → F3c; se segue `.` → F3a/F3b).

### 5.4 Forma TALE-0 F3d

```text
Modulo
  binding1: BindingIntero
  binding2: BindingIntero
  corpo: RestituzioneDifferenza
    sinistro: Identificatore
    destro: Identificatore
```

Semantica: `RestituzioneProcesso(val(sinistro) − val(destro))` con sottrazione
su naturali e controllo intervallo **0…255**. Nessuna RI.

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 per i binding. Gli operandi di `meno` sono nomi, non
letterali.

### 5.6 Programma canone F3d

File normativo:

[`docs/normativa/vettori/exit42-meno.tale.txt`](../vettori/exit42-meno.tale.txt)

```text
sia a: Intero = 44.
sia b: Intero = 2.
restituisce a meno b.
```

Abbassamento obbligatorio: funzionale a exit42 (stessi vettori A64/TALO/Mach-O
del canone F2 quando la differenza è 42).

Oracolo host (≠ solo prodotto VM): `make verifica-f3d-tale`.
Attuazione Seed: `AnalizzaTale` / `Talec` su ingresso F3d.

### 5.7 Diagnostiche

Eredita PNT-0016…0019. Riusa:

| Codice | Quando |
| --- | --- |
| `TALE-E-TALEC-LESSICO-001` | Token `meno` malformato / glue |
| `TALE-E-TALEC-SINTASSI-002` | `PeriodoMeno` malformato |
| `TALE-E-TALEC-SEMANTICA-002` | Operando non bound |
| `TALE-E-TALEC-SEMANTICA-001` | Differenza fuori **0…255** (1004) |
| `TALE-E-TALEC-SEMANTICA-003` | Binding duplicati (come F3b) |

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3d in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3d-0 | Bozza + [#43](https://github.com/gpicchiarelli/TALE/issues/43) | **Fatto** |
| F3d-1 | Vettori + `verifica-f3d-tale` | **Fatto** |
| F3d-norma | Accettazione PNT-0020 | **Chiuso** — Accettata |
| F3d-codice | `talec` + prove canone F3d | §5.1 |

### 5.10 Decisioni chiuse (ex proposte)

1. Unico nuovo operatore: `meno` (nessun `per`; `più` resta F3c).
2. Esattamente due binding (riuso F3b); non tre operandi.
3. Operandini solo nomi bound (non letterali misti).
4. Path canone: `docs/normativa/vettori/exit42-meno.tale.txt`.
5. Differenza fuori intervallo (anche negativa) → **1004** (SEMANTICA-001).
6. `restituisce b meno a` ammesso; `a meno a` ammesso se `a` bound una volta
   (differenza 0).

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima, LL(1), lessico chiuso.
- F2 ⊆ F3a ⊆ F3b ⊆ F3c ⊆ F3d per accettazione ingressi.
- Nessuna chiusura §50 non dichiarata.

### 6.2 Proprietà non garantite

- Espressioni miste, N>2 binding, mutabilità, procedure, tipi non-`Intero`, RI,
  Fase 7, parità byte con golden C2. `per`: [PNT-0021](PNT-0021-sottoinsieme-talec-f3e-per.md) Accettata.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8 compiuti; §5.10 chiuso
- [x] Oracolo `verifica-f3d-tale` + vettori
- [x] Nessuna duplicazione di PNT-0001
- [x] Attuazione `talec.seed` F3d + `prova-talec-exit42`
- [x] Consenso maintainer; chiusura #43

Conformità: INDICE = Accettata; F3d-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3c e F3d | Look-ahead `meno` vs `più` dopo il primo nome |
| Underflow differenza | SEMANTICA-001 / 1004 |
| Scope creep operatori | §4 / §5.10 |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3c restano ammessi.
- Nessuna deprecazione.
- Accettazione non richiede bump C2.

## 10. Profili

Obbligatoria per il profilo `talec` F3d. Non applicabile a
Seed v1 né a concorrenza (PNT-0011 Bozza).

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0019](PNT-0019-sottoinsieme-talec-f3c-piu.md),
  [PNT-0018](PNT-0018-sottoinsieme-talec-f3b-due-sia.md),
  [PNT-0017](PNT-0017-sottoinsieme-talec-f3-sia.md),
  [PNT-0016](PNT-0016-sottoinsieme-talec-f2.md),
  [PNT-0013](PNT-0013-talec-fase6.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/43
