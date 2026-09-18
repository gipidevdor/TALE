---
pnt: 0049
titolo: "Sottoinsieme TALE F3ag — ottavo operando nome su un binding"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/72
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
  - 0041
  - 0042
  - 0043
  - 0044
  - 0045
  - 0046
  - 0047
  - 0048
---

# PNT-0049 — Sottoinsieme TALE F3ag — ottavo operando nome su un binding

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0049 |
| Titolo | Sottoinsieme TALE F3ag — ottavo operando nome su un binding |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/72 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016…0048 |
| Grado | G3 (informativo; PNT-0015) |
| Stato attuativo | F3ag-codice: `talec.seed` ottavo nome; oracolo `verifica-f3ag-tale` |

## 2. Abstract

Questa proposta, **Accettata**, estende F3af ([PNT-0048](PNT-0048-sottoinsieme-talec-f3af-catena8.md))
sul path a **un** binding (F3ac): l’**ottavo** operando di una catena può
essere un `Identificatore` coincidente con il nome bound, oltre che un
`LetteraleIntero`. Nessun nono operando.

## 3. Motivazione

### 3.1 Problema

F3ac…F3ae ammettono il settimo nome; F3af ammette otto operandi ma solo
letterali in coda. Con un binding, l’ottavo nome è il passo minimo oltre il
settimo.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Stesso contratto di emissione verso `RestituzioneProcesso` (PNT-0016 §5.4).
Hook su `F3abChiudi` → `F3afDopoSettimoOp`.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Ottavo nome su due/tre binding | Scope; [PNT-0050](PNT-0050-sottoinsieme-talec-f3ah-due-sia-ottavo-nome.md) F3ah+ |
| Catena a nove | Separato |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3ag)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3ag (§5.2–§5.6);
2. `talec` → uscita = valore denotato (canone: **42**);
3. F2…F3af restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3ag

Come F3ac + F3af.

### 5.3 Grammatica LL(1) F3ag

```text
ModuloF3ag ::= { Scarto } Binding { Scarto } PeriodoCatena8 { Scarto }
Binding   ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoCatena8 ::= 'restituisce' Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando Op Operando8 '.'
Operando  ::= Identificatore | LetteraleIntero
Operando8 ::= Identificatore | LetteraleIntero
Op ::= 'più' | 'meno' | 'per'
```

Invarianti: esattamente **un** binding; `Operando8` nome = quel nome oppure
letterale; niente nono.

### 5.4 Forma TALE-0 F3ag

Come PNT-0045 / PNT-0048, con ottavo operando nome o letterale.

### 5.5 Semantica

Associatività a sinistra; overflow/underflow → SEMANTICA-001; nome unbound →
SEMANTICA-002.

### 5.6 Programma canone F3ag

[`docs/normativa/vettori/exit42-sia-catena8-nome.tale.txt`](../vettori/exit42-sia-catena8-nome.tale.txt)

```text
sia a: Intero = 1.
restituisce 35 più 1 più 1 più 1 più 1 più 1 più 1 più a.
```

Oracolo: `make verifica-f3ag-tale`. Attuazione: `AnalizzaTale` in `src/seed/talec.seed`.

### 5.7 Diagnostiche

Eredita PNT-0016…0048. SEMANTICA-002 se ottavo nome unbound.

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3ag in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

FILE_CAP: come PNT-0024 §5.8.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3ag-0 | Bozza + [#72](https://github.com/gpicchiarelli/TALE/issues/72) | **Fatto** |
| F3ag-1 | Vettori + `verifica-f3ag-tale` | **Fatto** |
| F3ag-norma | Accettazione PNT-0049 | **Chiuso** — Accettata |
| F3ag-codice | `talec` + prove | §5.1 |

### 5.10 Decisioni chiuse

1. Un solo binding; ottavo operando nome|letterale.
2. Path canone: `exit42-sia-catena8-nome.tale.txt`.
3. Due/tre binding e nove+: fuori F3ag.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima sul path F3ac+F3af.
- F2…F3af restano ammessi.

### 6.2 Proprietà non garantite

- Ottavo nome su N>1; parentesi; nove+; parità C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8; §5.10
- [x] Oracolo `verifica-f3ag-tale` + vettori
- [x] Nessuna duplicazione PNT-0001
- [x] Attuazione `talec.seed` + `prova-talec-exit42`
- [x] Consenso; chiusura #72

Conformità: INDICE = Accettata; F3ag-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Slot Seed / FILE_CAP | Env attraverso F3abChiudi; gate §5.8 soddisfatto |
| — | — |

## 9. Evoluzione e compatibilità

- F2…F3af restano ammessi; niente bump C2 obbligatorio.

## 10. Profili

Obbligatoria per `talec` F3ag. Non applicabile a Seed v1.

## 11. Domande aperte

Nessuna.

## 12. Riferimenti

- [PNT-0048](PNT-0048-sottoinsieme-talec-f3af-catena8.md),
  [PNT-0045](PNT-0045-sottoinsieme-talec-f3ac-settimo-nome.md).
- Issue: https://github.com/gpicchiarelli/TALE/issues/72
