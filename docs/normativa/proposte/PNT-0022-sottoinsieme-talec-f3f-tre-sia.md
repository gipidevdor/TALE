---
pnt: 0022
titolo: "Sottoinsieme TALE F3f — tre binding sia e restituisce su nome"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/45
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
---

# PNT-0022 — Sottoinsieme TALE F3f — tre binding `sia` e `restituisce` su nome

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0022 |
| Titolo | Sottoinsieme TALE F3f — tre binding sia e restituisce su nome |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/45 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0021 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3f-codice: `talec.seed` analizza tre `sia`; oracolo `verifica-f3f-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3b
([PNT-0018](PNT-0018-sottoinsieme-talec-f3b-due-sia.md)): esattamente **tre**
binding immutabili `sia nome: Intero = N.` e un `restituisce` su **uno** dei
tre nomi. Nessuna espressione in questo passo (F3c–F3e restano a due binding);
nessuna mutabilità, nessuna RI.

## 3. Motivazione

### 3.1 Problema

PNT-0018 §4 rinviava «N binding arbitrari»; F3c–F3e fissano due binding per le
espressioni. Serve un passo minimo di binding multipli oltre due, senza aprire
N arbitrario né espressioni su tre operandi.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

I binding multipli sono norma di linguaggio (PNT-0001 §5, §49) e contratto di
ingresso di `talec` (PNT-0005).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| N binding arbitrari in un colpo | Scope creep; prova e LL(1) più pesanti |
| Tre binding + `più`/`meno`/`per` | Oltre F3f minimo; PNT dedicata |
| Espressioni miste / a catena | Premature |
| Mutabilità / procedure | Fuori Onda F corta |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3f)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3f (§5.2–§5.6);
2. `talec` → `taleas`/`taleld` → Mach-O con uscita = valore del binding
   referenziato da `restituisce` (canone di regressione: **42**);
3. F2…F3e restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3f

Come F3b (PNT-0018 §5.2): `sia`, `Intero`, `restituisce`, identificatori
(solo lettere ASCII), letterali, `.`, `:`, `=`, commenti `;`, scarto.
Gli operatori `più` / `meno` / `per` non compaiono in un modulo F3f.

### 5.3 Grammatica LL(1) F3f

```text
ModuloF3f     ::= { Scarto } Binding { Scarto } Binding { Scarto } Binding
                  { Scarto } PeriodoNome { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoNome   ::= 'restituisce' Identificatore '.'
Identificatore ::= Lettera { Lettera }
```

Invarianti:

1. Esattamente **tre** `Binding` e **un** `PeriodoNome` per modulo F3f.
2. I tre identificatori di binding sono **a coppie distinti** (altrimenti
   `TALE-E-TALEC-SEMANTICA-003`).
3. L’identificatore di `restituisce` coincide con uno dei tre binding;
   altrimenti `TALE-E-TALEC-SEMANTICA-002`.
4. Moduli F2…F3e restano ammessi (look-ahead: dopo il secondo binding, se
   segue un terzo `sia` → F3f; se segue `restituisce` → F3b o F3c–F3e secondo
   il periodo).

### 5.4 Forma TALE-0 F3f

```text
Modulo
  binding1: BindingIntero
  binding2: BindingIntero
  binding3: BindingIntero
  corpo: RestituzioneNome
    nome: Identificatore
```

Semantica: `RestituzioneProcesso(val(nome))` con `nome` bound. Nessuna RI.

### 5.5 Tipi e letterali

Come PNT-0017 §5.5.

### 5.6 Programma canone F3f

File normativo:

[`docs/normativa/vettori/exit42-tre-sia.tale.txt`](../vettori/exit42-tre-sia.tale.txt)

```text
sia a: Intero = 0.
sia b: Intero = 0.
sia uscita: Intero = 42.
restituisce uscita.
```

Abbassamento obbligatorio: funzionale a exit42 (stessi vettori A64/TALO/Mach-O
del canone F2 quando il valore referenziato è 42).

Oracolo host (≠ solo prodotto VM): `make verifica-f3f-tale`.
Attuazione Seed: `AnalizzaTale` / `Talec` su ingresso F3f.

### 5.7 Diagnostiche

Eredita PNT-0016…0021. Riusa:

| Codice | Quando |
| --- | --- |
| `TALE-E-TALEC-SEMANTICA-002` | Nome di `restituisce` non bound |
| `TALE-E-TALEC-SEMANTICA-003` | Binding con identificatori non a coppie distinti |
| `TALE-E-TALEC-SINTASSI-002` | Modulo non F3f (es. due soli binding) |
| `TALE-E-TALEC-SEMANTICA-001` | Letterale fuori **0…255** |
| `TALE-E-TALEC-TIPO-001` | Tipo ≠ `Intero` |

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3f in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3f-0 | Bozza + [#45](https://github.com/gpicchiarelli/TALE/issues/45) | **Fatto** |
| F3f-1 | Vettori + `verifica-f3f-tale` | **Fatto** |
| F3f-norma | Accettazione PNT-0022 | **Chiuso** — Accettata |
| F3f-codice | `talec` + prove canone F3f | §5.1 |

### 5.10 Decisioni chiuse (ex proposte)

1. Esattamente tre binding (non N arbitrario).
2. Solo `PeriodoNome` (niente `più`/`meno`/`per` in F3f).
3. Path canone: `docs/normativa/vettori/exit42-tre-sia.tale.txt`.
4. Duplicati a coppie → SEMANTICA-003; nome assente → SEMANTICA-002.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima, LL(1), lessico chiuso.
- F2 ⊆ … ⊆ F3f per accettazione ingressi.
- Nessuna chiusura §50 non dichiarata.

### 6.2 Proprietà non garantite

- N>3 binding, catene/miste: oltre F3g; [PNT-0023](PNT-0023-sottoinsieme-talec-f3g-tre-sia-ops.md)
  Accettata copre tre binding + un OP; mutabilità, RI, Fase 7, parità C2 fuori scope.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8 compiuti; §5.10 chiuso
- [x] Oracolo `verifica-f3f-tale` + vettori
- [x] Nessuna duplicazione di PNT-0001
- [x] Attuazione `talec.seed` F3f + `prova-talec-exit42`
- [x] Consenso maintainer; chiusura #45

Conformità: INDICE = Accettata; F3f-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3b e F3f | Look-ahead terzo `sia` |
| Slot Seed (64) | Estrazione procedure come F3e |
| Scope creep N arbitrario | §4 / §5.10 |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3e restano ammessi.
- Nessuna deprecazione.
- Accettazione non richiede bump C2.

## 10. Profili

Obbligatoria per il profilo `talec` F3f. Non applicabile a
Seed v1 né a concorrenza (PNT-0011 Bozza).

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0018](PNT-0018-sottoinsieme-talec-f3b-due-sia.md),
  [PNT-0017](PNT-0017-sottoinsieme-talec-f3-sia.md),
  [PNT-0021](PNT-0021-sottoinsieme-talec-f3e-per.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/45
