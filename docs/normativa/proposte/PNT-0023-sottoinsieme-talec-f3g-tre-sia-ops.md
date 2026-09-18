---
pnt: 0023
titolo: "Sottoinsieme TALE F3g — tre binding e periodo aritmetico"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/46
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
---

# PNT-0023 — Sottoinsieme TALE F3g — tre binding e periodo aritmetico

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0023 |
| Titolo | Sottoinsieme TALE F3g — tre binding e periodo aritmetico |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/46 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0022 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3g-codice: `talec.seed` tre `sia` + `più`/`meno`/`per`; oracolo `verifica-f3g-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende il sottoinsieme `talec` dopo F3f
([PNT-0022](PNT-0022-sottoinsieme-talec-f3f-tre-sia.md)): esattamente **tre**
binding `sia` e un periodo `restituisce nome1 OP nome2.` con
OP ∈ {`più`, `meno`, `per`} (già Accettati in PNT-0019…0021) e entrambi gli
operandi tra i tre nomi bound; risultato denotato in **0…255**. Nessuna
espressione a catena, nessuna mutabilità, nessuna RI.

## 3. Motivazione

### 3.1 Problema

F3c–F3e fissano due binding; F3f ammette tre binding ma solo `PeriodoNome`.
Serve collegare binding multipli agli operatori già canone senza aprire N
arbitrario né catene.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione di F3c–F3e verso `RestituzioneProcesso` (PNT-0016
§5.4), con ambiente di binding ampliato a tre.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Solo un operatore (es. solo `più`) | Gli altri sono già Accettati; stesso look-ahead |
| Espressioni a tre operandi | Oltre F3g minimo |
| N>3 binding | Scope creep |
| Binding inutilizzati vietati | Non richiesto; F3b/F3f li ammettono |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3g)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3g (§5.2–§5.6);
2. `talec` → uscita = valore denotato dell’operazione (canone: **42** via `più`);
3. F2…F3f restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3g

Come F3f più gli operatori F3c–F3e: `più`, `meno`, `per`.

### 5.3 Grammatica LL(1) F3g

```text
ModuloF3g     ::= { Scarto } Binding Binding Binding { Scarto } PeriodoOp { Scarto }
Binding       ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoOp     ::= 'restituisce' Identificatore Op Identificatore '.'
Op            ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **tre** `Binding` e **un** `PeriodoOp`.
2. Identificatori di binding a coppie distinti (SEMANTICA-003).
3. Entrambi gli operandi bound (ordine libero; stesso nome due volte ammesso);
   altrimenti SEMANTICA-002.
4. Risultato fuori **0…255** (overflow somma/prodotto; underflow differenza) →
   SEMANTICA-001 (1004).
5. Look-ahead: dopo il terzo binding e `restituisce` nome, se segue OP → F3g;
   se segue `.` → F3f.

### 5.4 Forma TALE-0 F3g

```text
Modulo
  binding1..3: BindingIntero
  corpo: RestituzioneBinaria
    op: più | meno | per
    sinistro / destro: Identificatore
```

Semantica come PNT-0019…0021 sull’ambiente a tre binding.

### 5.5 Tipi e letterali

Come PNT-0017 §5.5. Operandini solo nomi bound.

### 5.6 Programma canone F3g

[`docs/normativa/vettori/exit42-tre-sia-piu.tale.txt`](../vettori/exit42-tre-sia-piu.tale.txt)

```text
sia a: Intero = 40.
sia b: Intero = 2.
sia c: Intero = 0.
restituisce a più b.
```

Oracolo: `make verifica-f3g-tale`. Attuazione Seed: `AnalizzaTale` / `Talec` in
`src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0022. Stessi codici di F3c–F3e/F3f applicati all’ambiente a tre.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3g in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3g-0 | Bozza + [#46](https://github.com/gpicchiarelli/TALE/issues/46) | **Fatto** |
| F3g-1 | Vettori + `verifica-f3g-tale` | **Fatto** |
| F3g-norma | Accettazione PNT-0023 | **Chiuso** — Accettata |
| F3g-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding + un solo OP binario (`più`|`meno`|`per`).
2. Path canone: `exit42-tre-sia-piu.tale.txt` (solo `più`; meno/per via prove).
3. Binding terzo può essere inutilizzato.
4. Nessuna catena (`a più b più c`).

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima; riuso operatori Accettati.
- F2…F3f restano ammessi.

### 6.2 Proprietà non garantite

- Misto su N>1, catene, mutabilità, RI, Fase 7, parità C2.
  [PNT-0024](PNT-0024-sottoinsieme-talec-f3h-sia-misto.md) Accettata copre un
  binding + letterale.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3g-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #46

Conformità: INDICE = Accettata; F3g-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere F3f e F3g | Look-ahead OP vs `.` |
| Slot Seed 64 | Estrazione procedure |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3f restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3g. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 12. Riferimenti

- [PNT-0022](PNT-0022-sottoinsieme-talec-f3f-tre-sia.md),
  [PNT-0019](PNT-0019-sottoinsieme-talec-f3c-piu.md)…[PNT-0021](PNT-0021-sottoinsieme-talec-f3e-per.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/46
