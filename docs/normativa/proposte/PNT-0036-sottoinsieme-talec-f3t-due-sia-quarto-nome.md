---
pnt: 0036
titolo: "Sottoinsieme TALE F3t — quarto operando nome su due binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/59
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
---

# PNT-0036 — Sottoinsieme TALE F3t — quarto operando nome su due binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0036 |
| Titolo | Sottoinsieme TALE F3t — quarto operando nome su due binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/59 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0035 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3t-codice: `talec.seed` quarto nome su due binding; oracolo `verifica-f3t-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3s ([PNT-0035](PNT-0035-sottoinsieme-talec-f3s-quarto-nome.md))
sul path a **due** binding (F3l, [PNT-0028](PNT-0028-sottoinsieme-talec-f3l-due-sia-catena.md)):
il **quarto** operando di una catena può essere un `Identificatore` coincidente
con uno dei due nomi bound, oltre che un `LetteraleIntero`. Associatività a
sinistra invariata; quinto e sesto restano solo letterali. Gate: Accettazione
prima di toccare `talec.seed`.

## 3. Motivazione

### 3.1 Problema

F3s ammette il quarto operando nome solo con un binding. Con due `sia` già
ammessi (F3l) e catena a quattro (F3p), manca il collegamento env↔coda nome.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quarto nome su tre binding | Scope; [PNT-0037](PNT-0037-sottoinsieme-talec-f3u-tre-sia-quarto-nome.md) F3u+ |
| Quinto/sesto nome | Oltre F3t minimo |
| Catena a sette | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3t)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3t (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3s restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3t

Come F3l + F3p / F3s.

### 5.3 Grammatica LL(1) F3t

```text
ModuloF3t ::= { Scarto } Binding Binding { Scarto } PeriodoCatena4 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena4 ::= 'restituisce' Operando Op Operando Op Operando Op Operando4 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando4 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **due** `Binding` con nomi distinti; il `Identificatore` in
   `Operando4`, se presente, coincide con uno dei due nomi (altrimenti
   SEMANTICA-002 / 1005).
2. Prefisso a tre operandi come F3l; poi OP e quarto operando come sopra;
   eventuale F3q/F3r (quinto/sesto) resta letterale.
3. Look-ahead F3p invariato; dopo OP del quarto, digit → letterale, lettera → nome.

### 5.4 Forma TALE-0 F3t

```text
Modulo
  binding1: BindingIntero
  binding2: BindingIntero
  corpo: RestituzioneCatena4
    d: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0032.

### 5.6 Programma canone F3t

[`docs/normativa/vettori/exit42-due-sia-catena-nome.tale.txt`](../vettori/exit42-due-sia-catena-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
restituisce 39 più 1 più 1 più a.
```

Oracolo: `make verifica-f3t-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0035. SEMANTICA-002 se quarto nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3t in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3t-0 | Bozza + [#59](https://github.com/gpicchiarelli/TALE/issues/59) | **Fatto** |
| F3t-1 | Vettori + `verifica-f3t-tale` | **Fatto** |
| F3t-norma | Accettazione PNT-0036 | **Chiuso** — Accettata |
| F3t-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Due binding; quarto operando nome|letterale.
2. Path canone: `exit42-due-sia-catena-nome.tale.txt`.
3. Tre binding e coda nome oltre il quarto: fuori F3t.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3l+F3p/F3s.
- F2…F3s restano ammessi.

### 6.2 Proprietà non garantite

- Quarto nome su N=3 binding; quinto/sesto nome; parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3t-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #59

Conformità: INDICE = Accettata; F3t-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env a due nomi attraverso `F3hCalcola`; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3s restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3t. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0035](PNT-0035-sottoinsieme-talec-f3s-quarto-nome.md),
  [PNT-0028](PNT-0028-sottoinsieme-talec-f3l-due-sia-catena.md),
  [PNT-0032](PNT-0032-sottoinsieme-talec-f3p-catena4.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/59
