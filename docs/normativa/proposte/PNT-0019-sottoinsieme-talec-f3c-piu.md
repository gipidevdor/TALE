---
pnt: 0019
titolo: "Sottoinsieme TALE F3c — restituisce nome più nome"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/42
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0013
  - 0016
  - 0017
  - 0018
---

# PNT-0019 — Sottoinsieme TALE F3c — `restituisce` nome `più` nome

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0019 |
| Titolo | Sottoinsieme TALE F3c — restituisce nome più nome |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/42 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016, PNT-0017, PNT-0018 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3c-codice: `talec.seed` analizza `più`; oracolo `verifica-f3c-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3b
([PNT-0018](PNT-0018-sottoinsieme-talec-f3b-due-sia.md)): esattamente **due**
binding `sia` e un periodo `restituisce nome1 più nome2.` dove entrambi i nomi
sono bound a `Intero` e la somma denotata sta in **0…255**. Prima espressione
aritmetica del profilo F3; nessuna mutabilità, nessun altro operatore, nessuna RI.

## 3. Motivazione

### 3.1 Problema

PNT-0018 §6.2 rinviava le espressioni. Serve un passo minimo oltre il solo
`restituisce` su un nome, senza aprire l’algebra completa né §50.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

L’addizione di `Intero` è norma di linguaggio (PNT-0001) e contratto di
emissione di `talec` verso `RestituzioneProcesso(somma)` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Solo letterali in espressione (`40 più 2`) | Differito; poi [PNT-0030](PNT-0030-sottoinsieme-talec-f3n-letterali-op.md) Accettata |
| Operatori `meno` / `per` nello stesso passo | Scope creep; PNT dedicate |
| Espressioni a più di due operandi | Oltre F3c minimo |
| Precedenza / parentesi | Premature |
| Sinonimi di `più` (es. ASCII `piu`) | Vietati da PNT-0001 §5 |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3c)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3c (§5.2–§5.6);
2. `talec` → `taleas`/`taleld` → Mach-O con uscita = somma dei due valori bound
   (canone di regressione: **42**);
3. F2, F3a e F3b restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3c

Oltre F3b (PNT-0018 §5.2):

| Classe | Forma | Note |
| --- | --- | --- |
| Operatore binario | `più` | UTF-8 NFC: `p` `i` U+00F9 (`C3 B9`); non glue; nessun sinonimo ASCII |

Restano: `sia`, `Intero`, `restituisce`, identificatori (solo lettere ASCII),
letterali, `.`, `:`, `=`, commenti `;`, scarto.

### 5.3 Grammatica LL(1) F3c

```text
ModuloF3c     ::= { Scarto } Binding { Scarto } Binding { Scarto } PeriodoPiù { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoPiù    ::= 'restituisce' Identificatore 'più' Identificatore '.'
Identificatore ::= Lettera { Lettera }
```

Invarianti:

1. Esattamente **due** `Binding` e **un** `PeriodoPiù` per modulo F3c.
2. I due identificatori di binding sono **distinti** (come F3b; altrimenti
   `TALE-E-TALEC-SEMANTICA-003`).
3. Entrambi gli operandi di `più` coincidono con binding esistenti (ordine
   libero; stesso nome due volte ammesso se bound una volta);
   operando assente → `TALE-E-TALEC-SEMANTICA-002`.
4. Somma denotata fuori **0…255** → `TALE-E-TALEC-SEMANTICA-001` (codice Seed
   **1004**).
5. Moduli F2 / F3a / F3b restano ammessi (look-ahead: dopo `restituisce` nome,
   se segue `più` → F3c; se segue `.` → F3a/F3b).

### 5.4 Forma TALE-0 F3c

```text
Modulo
  binding1: BindingIntero
  binding2: BindingIntero
  corpo: RestituzioneSomma
    sinistro: Identificatore
    destro: Identificatore
```

Semantica: `RestituzioneProcesso(val(sinistro) + val(destro))` con addizione
su naturali e controllo intervallo **0…255**. Nessuna RI.

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 per i binding. Gli operandi di `più` sono nomi, non letterali.

### 5.6 Programma canone F3c

File normativo:

[`docs/normativa/vettori/exit42-piu.tale.txt`](../vettori/exit42-piu.tale.txt)

```text
sia a: Intero = 40.
sia b: Intero = 2.
restituisce a più b.
```

Abbassamento obbligatorio: funzionale a exit42 (stessi vettori A64/TALO/Mach-O
del canone F2 quando la somma è 42).

Oracolo host (≠ solo prodotto VM): `make verifica-f3c-tale`.
Attuazione Seed: `AnalizzaTale` / `Talec` su ingresso F3c.

### 5.7 Diagnostiche

Eredita PNT-0016/0017/0018. Riusa:

| Codice | Quando |
| --- | --- |
| `TALE-E-TALEC-LESSICO-001` | Token `più` malformato / glue |
| `TALE-E-TALEC-SINTASSI-002` | `PeriodoPiù` malformato |
| `TALE-E-TALEC-SEMANTICA-002` | Operando non bound |
| `TALE-E-TALEC-SEMANTICA-001` | Somma fuori **0…255** (1004) |
| `TALE-E-TALEC-SEMANTICA-003` | Binding duplicati (come F3b) |

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3c in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3c-0 | Bozza + [#42](https://github.com/gpicchiarelli/TALE/issues/42) | **Fatto** |
| F3c-1 | Vettori + `verifica-f3c-tale` | **Fatto** |
| F3c-norma | Accettazione PNT-0019 | **Chiuso** — Accettata |
| F3c-codice | `talec` + prove canone F3c | §5.1 |

### 5.10 Decisioni chiuse (ex proposte)

1. Unico operatore: `più` UTF-8 (nessun `meno`/`per`; nessun `piu` ASCII).
2. Esattamente due binding (riuso F3b); non tre operandi.
3. Operandini solo nomi bound (non letterali misti).
4. Path canone: `docs/normativa/vettori/exit42-piu.tale.txt`.
5. Somma fuori intervallo → **1004** (SEMANTICA-001).
6. `restituisce b più a` ammesso; `a più a` ammesso se `a` bound una volta.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima, LL(1), lessico chiuso.
- F2 ⊆ F3a ⊆ F3b ⊆ F3c per accettazione ingressi.
- Nessuna chiusura §50 non dichiarata.

### 6.2 Proprietà non garantite

- Altri operatori (`per`), N>2 binding, mutabilità, procedure, tipi non-`Intero`, RI,
  Fase 7, parità byte con golden C2. `meno`: [PNT-0020](PNT-0020-sottoinsieme-talec-f3d-meno.md) Accettata.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8 compiuti; §5.10 chiuso
- [x] Oracolo `verifica-f3c-tale` + vettori
- [x] Nessuna duplicazione di PNT-0001
- [x] Attuazione `talec.seed` F3c + `prova-talec-exit42`
- [x] Consenso maintainer; chiusura #42

Conformità: INDICE = Accettata; F3c-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3b e F3c | Look-ahead `più` dopo il primo nome in `restituisce` |
| Overflow somma | SEMANTICA-001 / 1004 |
| Scope creep operatori | §4 / §5.10 |
| Encoding `ù` | Solo UTF-8 NFC `C3 B9` |

## 9. Evoluzione e compatibilità

- F2 / F3a / F3b restano ammessi.
- Nessuna deprecazione.
- Accettazione non richiede bump C2.

## 10. Profili

Obbligatoria per il profilo `talec` F3c. Non applicabile a Seed v1 né a
concorrenza (PNT-0011 Bozza).

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0018](PNT-0018-sottoinsieme-talec-f3b-due-sia.md),
  [PNT-0017](PNT-0017-sottoinsieme-talec-f3-sia.md),
  [PNT-0016](PNT-0016-sottoinsieme-talec-f2.md),
  [PNT-0013](PNT-0013-talec-fase6.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/42
