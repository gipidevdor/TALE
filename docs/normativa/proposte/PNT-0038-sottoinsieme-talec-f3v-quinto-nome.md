---
pnt: 0038
titolo: "Sottoinsieme TALE F3v — quinto operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/61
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
---

# PNT-0038 — Sottoinsieme TALE F3v — quinto operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0038 |
| Titolo | Sottoinsieme TALE F3v — quinto operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/61 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0037 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3v-codice: `talec.seed` quinto nome; oracolo `verifica-f3v-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3q ([PNT-0033](PNT-0033-sottoinsieme-talec-f3q-catena5.md))
sul path a **un** binding (F3k/F3s): il **quinto** operando di una catena può
essere un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Associatività a sinistra invariata; sesto resta solo
letterale. Gate: Accettazione prima di toccare `talec.seed`.

## 3. Motivazione

### 3.1 Problema

F3s…F3u ammettono il quarto operando nome; F3q ammette cinque operandi ma solo
letterali in coda. Con un binding già presente, il quinto nome è il passo
minimo verso coda mista oltre il quarto.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3pChiudi` → `F3qDopoQuartoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quinto nome su due/tre binding | Scope; [PNT-0039](PNT-0039-sottoinsieme-talec-f3w-due-sia-quinto-nome.md) F3w+ |
| Sesto nome | Oltre F3v minimo |
| Catena a sette | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3v)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3v (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3u restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3v

Come F3k + F3q / F3s.

### 5.3 Grammatica LL(1) F3v

```text
ModuloF3v ::= { Scarto } Binding { Scarto } PeriodoCatena5 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena5 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando5 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando5 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **un** `Binding`; il `Identificatore` in `Operando5`, se presente,
   coincide con quel nome (altrimenti SEMANTICA-002 / 1005).
2. Prefisso a quattro operandi come F3s/F3p; poi OP e quinto operando come sopra;
   eventuale F3r (sesto) resta letterale.
3. Look-ahead F3q invariato; dopo OP del quinto, digit → letterale, lettera → nome.

### 5.4 Forma TALE-0 F3v

```text
Modulo
  binding1: BindingIntero
  corpo: RestituzioneCatena5
    e: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0033.

### 5.6 Programma canone F3v

[`docs/normativa/vettori/exit42-sia-catena5-nome.tale.txt`](../vettori/exit42-sia-catena5-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 38 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3v-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0037. SEMANTICA-002 se quinto nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3v in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3v-0 | Bozza + [#61](https://github.com/gpicchiarelli/TALE/issues/61) | **Fatto** |
| F3v-1 | Vettori + `verifica-f3v-tale` | **Fatto** |
| F3v-norma | Accettazione PNT-0038 | **Chiuso** — Accettata |
| F3v-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un solo binding; quinto operando nome|letterale.
2. Path canone: `exit42-sia-catena5-nome.tale.txt`.
3. Due/tre binding e sesto nome: fuori F3v.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3k+F3q/F3s.
- F2…F3u restano ammessi.

### 6.2 Proprietà non garantite

- Quinto nome su N>1 binding; sesto nome; parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3v-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #61

Conformità: INDICE = Accettata; F3v-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env attraverso F3pChiudi→F3q; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3u restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3v. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0033](PNT-0033-sottoinsieme-talec-f3q-catena5.md),
  [PNT-0035](PNT-0035-sottoinsieme-talec-f3s-quarto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/61
