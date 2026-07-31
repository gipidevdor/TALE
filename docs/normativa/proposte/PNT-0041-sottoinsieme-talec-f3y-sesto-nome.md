---
pnt: 0041
titolo: "Sottoinsieme TALE F3y — sesto operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/64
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
---

# PNT-0041 — Sottoinsieme TALE F3y — sesto operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0041 |
| Titolo | Sottoinsieme TALE F3y — sesto operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/64 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0040 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3y-codice: `talec.seed` sesto nome; oracolo `verifica-f3y-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3r ([PNT-0034](PNT-0034-sottoinsieme-talec-f3r-catena6.md))
sul path a **un** binding (F3v): il **sesto** operando di una catena può
essere un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun settimo operando.

## 3. Motivazione

### 3.1 Problema

F3v…F3x ammettono il quinto nome; F3r ammette sei operandi ma solo letterali
in coda. Con un binding, il sesto nome è il passo minimo oltre il quinto.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3qChiudi` → `F3rDopoQuintoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Sesto nome su N>1 | Scope; [PNT-0042](PNT-0042-sottoinsieme-talec-f3z-due-sia-sesto-nome.md) F3z+ |
| Catena a sette | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3y)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3y (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3x restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3y

Come F3k + F3r / F3v.

### 5.3 Grammatica LL(1) F3y

```text
ModuloF3y ::= { Scarto } Binding { Scarto } PeriodoCatena6 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena6 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando6 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando6 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando6` nome = quel nome oppure
letterale; niente settimo.

### 5.4 Forma TALE-0 F3y

```text
Modulo
  binding1: BindingIntero
  corpo: RestituzioneCatena6
    f: Identificatore | Letterale
```

### 5.5 Tipi e letterali

Come PNT-0017 §5.5 / PNT-0034.

### 5.6 Programma canone F3y

[`docs/normativa/vettori/exit42-sia-catena6-nome.tale.txt`](../vettori/exit42-sia-catena6-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 37 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3y-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0040. SEMANTICA-002 se sesto nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3y in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3y-0 | Bozza + [#64](https://github.com/gpicchiarelli/TALE/issues/64) | **Fatto** |
| F3y-1 | Vettori + `verifica-f3y-tale` | **Fatto** |
| F3y-norma | Accettazione PNT-0041 | **Chiuso** — Accettata |
| F3y-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un solo binding; sesto operando nome|letterale.
2. Path canone: `exit42-sia-catena6-nome.tale.txt`.
3. Due/tre binding e sette+: fuori F3y.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3v+F3r.
- F2…F3x restano ammessi.

### 6.2 Proprietà non garantite

- Sesto nome su N>1; parentesi; sette+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3y-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #64

Conformità: INDICE = Accettata; F3y-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env attraverso F3qChiudi→F3r; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3x restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3y. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0034](PNT-0034-sottoinsieme-talec-f3r-catena6.md),
  [PNT-0038](PNT-0038-sottoinsieme-talec-f3v-quinto-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/64
