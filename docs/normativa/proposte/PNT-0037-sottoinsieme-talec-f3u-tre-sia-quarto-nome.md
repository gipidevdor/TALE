---
pnt: 0037
titolo: "Sottoinsieme TALE F3u — quarto operando nome su tre binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/60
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
---

# PNT-0037 — Sottoinsieme TALE F3u — quarto operando nome su tre binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0037 |
| Titolo | Sottoinsieme TALE F3u — quarto operando nome su tre binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/60 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0036 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3u-codice: `talec.seed` quarto nome su tre binding; oracolo `verifica-f3u-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3t ([PNT-0036](PNT-0036-sottoinsieme-talec-f3t-due-sia-quarto-nome.md))
sul path a **tre** binding (F3m, [PNT-0029](PNT-0029-sottoinsieme-talec-f3m-tre-sia-catena.md)):
il **quarto** operando di una catena può essere un `Identificatore` coincidente
con uno dei tre nomi bound, oltre che un `LetteraleIntero`. Associatività a
sinistra invariata; quinto e sesto restano solo letterali. Gate: Accettazione
prima di toccare `talec.seed`.

## 3. Motivazione

### 3.1 Problema

F3t collega env a due nomi alla coda nome; con tre `sia` (F3m) manca lo stesso
collegamento.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quinto/sesto nome | Scope; [PNT-0038](PNT-0038-sottoinsieme-talec-f3v-quinto-nome.md) F3v+ |
| Catena a sette | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3u)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3u (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3t restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3u

Come F3m + F3p / F3t.

### 5.3 Grammatica LL(1) F3u

```text
ModuloF3u ::= { Scarto } Binding Binding Binding { Scarto } PeriodoCatena4 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena4 ::= 'restituisce' Operando Op Operando Op Operando Op Operando4 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando4 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **tre** `Binding` con nomi distinti a coppie; il `Identificatore`
   in `Operando4`, se presente, coincide con uno dei tre nomi (altrimenti
   SEMANTICA-002 / 1005).
2. Prefisso a tre operandi come F3m; poi OP e quarto operando come sopra;
   eventuale F3q/F3r resta letterale.
3. Look-ahead F3p invariato.

### 5.4 Forma TALE-0 F3u

```text
Modulo
  binding1..3: BindingIntero
  corpo: RestituzioneCatena4
    d: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0032.

### 5.6 Programma canone F3u

[`docs/normativa/vettori/exit42-tre-sia-catena-nome.tale.txt`](../vettori/exit42-tre-sia-catena-nome.tale.txt)

```text
sia a: Intero = 1.
sia b: Intero = 0.
sia c: Intero = 0.
restituisce 39 più 1 più 1 più a.
```

Oracolo: `make verifica-f3u-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0036. SEMANTICA-002 se quarto nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3u in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3u-0 | Bozza + [#60](https://github.com/gpicchiarelli/TALE/issues/60) | **Fatto** |
| F3u-1 | Vettori + `verifica-f3u-tale` | **Fatto** |
| F3u-norma | Accettazione PNT-0037 | **Chiuso** — Accettata |
| F3u-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Tre binding; quarto operando nome|letterale.
2. Path canone: `exit42-tre-sia-catena-nome.tale.txt`.
3. Coda nome oltre il quarto: fuori F3u.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3m+F3p/F3t.
- F2…F3t restano ammessi.

### 6.2 Proprietà non garantite

- Quinto/sesto nome; parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3u-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #60

Conformità: INDICE = Accettata; F3u-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env a tre nomi attraverso `F3hCalcola`; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3t restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3u. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0036](PNT-0036-sottoinsieme-talec-f3t-due-sia-quarto-nome.md),
  [PNT-0029](PNT-0029-sottoinsieme-talec-f3m-tre-sia-catena.md),
  [PNT-0032](PNT-0032-sottoinsieme-talec-f3p-catena4.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/60
