---
pnt: 0035
titolo: "Sottoinsieme TALE F3s — quarto operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/58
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
---

# PNT-0035 — Sottoinsieme TALE F3s — quarto operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0035 |
| Titolo | Sottoinsieme TALE F3s — quarto operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/58 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0034 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3s-codice: `talec.seed` quarto nome; oracolo `verifica-f3s-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3p–F3r sul path a **un** binding
(F3k): il **quarto** operando di una catena può essere un `Identificatore`
coincidente con il nome bound, oltre che un `LetteraleIntero`. Associatività
a sinistra invariata; quinto e sesto restano solo letterali. Gate: Accettazione
prima di toccare `talec.seed`.

## 3. Motivazione

### 3.1 Problema

F3p…F3r ammettono coda solo letterale. Con un binding già presente (F3k),
il quarto operando nome è il passo minimo verso operandi misti in coda lunga.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Quarto nome su due/tre binding | Scope; [PNT-0036](PNT-0036-sottoinsieme-talec-f3t-due-sia-quarto-nome.md) F3t+ |
| Quinto/sesto nome | Oltre F3s minimo |
| Catena a sette | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3s)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3s (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3r restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3s

Come F3k + F3p.

### 5.3 Grammatica LL(1) F3s

```text
ModuloF3s ::= { Scarto } Binding { Scarto } PeriodoCatena4 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena4 ::= 'restituisce' Operando Op Operando Op Operando Op Operando4 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando4 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti:

1. Esattamente **un** `Binding`; il `Identificatore` in `Operando4`, se presente,
   coincide con quel nome (altrimenti SEMANTICA-002 / 1005).
2. Prefisso a tre operandi come F3k; poi OP e quarto operando come sopra;
   eventuale F3q/F3r (quinto/sesto) resta letterale.
3. Look-ahead F3p invariato; dopo OP del quarto, digit → letterale, lettera → nome.

### 5.4 Forma TALE-0 F3s

```text
Modulo
  binding1: BindingIntero
  corpo: RestituzioneCatena4
    d: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0032.

### 5.6 Programma canone F3s

[`docs/normativa/vettori/exit42-sia-catena-nome.tale.txt`](../vettori/exit42-sia-catena-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 39 più 1 più 1 più a.
```

Oracolo: `make verifica-f3s-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0034. SEMANTICA-002 se quarto nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3s in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3s-0 | Bozza + [#58](https://github.com/gpicchiarelli/TALE/issues/58) | **Fatto** |
| F3s-1 | Vettori + `verifica-f3s-tale` | **Fatto** |
| F3s-norma | Accettazione PNT-0035 | **Chiuso** — Accettata |
| F3s-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un solo binding; quarto operando nome|letterale.
2. Path canone: `exit42-sia-catena-nome.tale.txt`.
3. Due/tre binding e coda nome oltre il quarto: fuori F3s.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3k+F3p.
- F2…F3r restano ammessi.

### 6.2 Proprietà non garantite

- Quarto nome su N>1 binding; quinto/sesto nome; parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3s-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #58

Conformità: INDICE = Accettata; F3s-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Parametri env minimi (un binding) |
| — | Gate §5.8 soddisfatto |

## 9. Evoluzione e compatibilità

- F2…F3r restano ammessi; nessuna deprecazione; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3s. Non applicabile a Seed v1 / PNT-0011.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0032](PNT-0032-sottoinsieme-talec-f3p-catena4.md),
  [PNT-0027](PNT-0027-sottoinsieme-talec-f3k-catena.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/58
