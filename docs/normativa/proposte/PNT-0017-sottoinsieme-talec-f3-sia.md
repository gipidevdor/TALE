---
pnt: 0017
titolo: "Sottoinsieme TALE F3 — binding sia e restituisce su nome"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/40
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0013
  - 0016
---

# PNT-0017 — Sottoinsieme TALE F3 — binding `sia` e `restituisce` su nome

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0017 |
| Titolo | Sottoinsieme TALE F3 — binding `sia` e `restituisce` su nome |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/40 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0016 |
| Stato attuativo | F3a-codice: `talec.seed` analizza F3a; oracolo `verifica-f3a-tale` |

## 2. Abstract

Questa proposta, **Accettata**, definisce la **prima estensione F3** del
sottoinsieme TALE per `talec` dopo F2 ([PNT-0016](PNT-0016-sottoinsieme-talec-f2.md)
Accettata): un binding immutabile `sia` di un `Intero` letterale e
`restituisce` su quel nome. Estende lessico/grammatica/TALE-0 oltre il solo
periodo `restituisce Letterale.`, senza chiudere il §50 di PNT-0001 né
introdurre RI.

## 3. Motivazione

### 3.1 Problema

PNT-0016 §4 ha rinviato dichiarazioni / `sia` / tipi espliciti perché oltre il
minimo exit42. F2b è chiuso (PNT-0013 §5.5). Serve questa PNT dedicata
(PNT-0016 §5.9 F3) prima di estendere `talec`, altrimenti si inventa canone in
codice.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Il binding nominato è norma di linguaggio (PNT-0001 §5, §49) e contratto di
ingresso di `talec` (PNT-0005), non convenzione di una sola prova.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / differimento |
| --- | --- |
| Estendere F2 in PNT-0016 senza nuova PNT | Violerebbe il metodo «PNT dedicate» (0016 §5.9) |
| Variabili mutabili / `mentre` / procedure | Scope creep; Fase 6+ oltre F3 minimo |
| Solo diagnostiche senza grammatica | Già coperte da PNT-0016 §5.7 (attuabili in F2) |
| Sinonimi di `sia` / `restituisce` | Vietati da PNT-0001 §5 |
| Tipi oltre `Intero` | Prematuro rispetto al primo binding |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (F3a)

Su Apple Silicon / macOS:

1. esiste un programma nel sottoinsieme F3a (§5.2–§5.6);
2. `talec` → `taleas`/`taleld` → Mach-O con uscita uguale al valore bound
   (canone di regressione: ancora **42**);
3. i programmi F2 restano ammessi e verdi;
4. nessun bump silenzioso dei golden C2 flattened.

### 5.2 Lessico F3a (estende PNT-0016 §5.2)

Oltre a F2:

| Classe | Forma | Note |
| --- | --- | --- |
| Verbo di binding | `sia` | Unico verbo di dichiarazione in F3a |
| Separatore di tipo | `:` | Tra nome e tipo |
| Assegnazione | `=` | Tra tipo e letterale |
| Identificatore | una o più lettere ASCII `A`–`Z` / `a`–`z` | Nessuna cifra, nessuno `_` in F3a |
| Nome di tipo | `Intero` | Unico tipo ammesso in F3a |

Restano: `restituisce`, letterale decimale, `.`, commenti `;`, scarto spazi/NL.

### 5.3 Grammatica LL(1) F3a

```text
ModuloF3a   ::= { Scarto } Binding { Scarto } PeriodoNome { Scarto }
Binding     ::= 'sia' Identificatore ':' 'Intero' '=' LetteraleIntero '.'
PeriodoNome ::= 'restituisce' Identificatore '.'
Identificatore ::= Lettera { Lettera }
```

`Scarto` = commento / spazio / NL come in PNT-0016 §5.2–§5.3.

Invarianti:

1. Esattamente **un** `Binding` e **un** `PeriodoNome` per modulo F3a.
2. L’identificatore in `PeriodoNome` deve essere **lo stesso** del `Binding`
   (confronto letterale UTF-8/ASCII).
3. I moduli F2 (`restituisce Letterale.`) restano ammessi (profilo F2 ⊆ F3
   per accettazione ingressi; emissione invariata).

### 5.4 Forma TALE-0 F3a

```text
Modulo
  binding: BindingIntero
    nome: Identificatore
    valore: Naturale64
  corpo: RestituzioneNome
    nome: Identificatore   # deve coincidere col binding
```

Semantica: equivalente a `RestituzioneProcesso(valore)` di PNT-0016 §5.4 con
`valore` preso dal binding. Nessuna RI.

### 5.5 Tipi

| Costrutto | Regola |
| --- | --- |
| `Intero` nel binding | Unico tipo ammesso |
| Letterale | Come PNT-0016 §5.5 (denotato in **0…255**) |
| `restituisce` su nome non bound / mismatch | `TALE-E-TALEC-SEMANTICA-002` |
| Tipo diverso da `Intero` | `TALE-E-TALEC-TIPO-001` |

### 5.6 Programma canone F3a

File normativo:

[`docs/normativa/vettori/exit42-sia.tale.txt`](../vettori/exit42-sia.tale.txt)

```text
sia uscita: Intero = 42.
restituisce uscita.
```

Abbassamento obbligatorio: funzionale a exit42 (stessi vettori A64/TALO/Mach-O
del canone F2 quando il valore è 42).

Oracolo host (≠ solo prodotto VM): `make verifica-f3a-tale`.
Attuazione Seed: `AnalizzaTale` / `Talec` su ingresso F3a.

### 5.7 Diagnostiche

Eredita PNT-0016 §5.7. Aggiunge:

| Codice | Quando |
| --- | --- |
| `TALE-E-TALEC-SEMANTICA-002` | Nome in `restituisce` assente o diverso dal binding |
| `TALE-E-TALEC-SINTASSI-002` | Binding/periodo F3a malformati (oltre F2) |

### 5.8 Gate codice

Soddisfatto dall’Accettazione: attuazione F3a in `src/seed/talec.seed` ammessa.
Nessun bump C2 silenzioso.

### 5.9 Metodo

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F3-0 | Bozza + [#40](https://github.com/gpicchiarelli/TALE/issues/40) | **Fatto** |
| F3-1 | Vettori + `verifica-f3a-tale` | **Fatto** |
| F3a-norma | Accettazione PNT-0017 | **Chiuso** — Accettata |
| F3a-codice | `talec` + prove canone F3a | §5.1 |

### 5.10 Decisioni chiuse (ex proposte)

1. Identificatori F3a: **solo lettere ASCII** `A`–`Z` / `a`–`z` (niente cifre).
2. Un solo binding per modulo F3a; più binding → PNT successive.
3. Path canone: `docs/normativa/vettori/exit42-sia.tale.txt`.

## 6. Proprietà

### 6.1 Proprietà garantite

- Estensione minima, LL(1), lessico chiuso.
- F2 resta sottoinsieme ammesso in ingresso.
- Nessuna chiusura §50 non dichiarata.

### 6.2 Proprietà non garantite

- Mutabilità, più binding, procedure, tipi non-`Intero`, RI, Fase 7.
- Parità byte con golden C2.

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.8 compiuti
- [x] Consenso §5.5–§5.7 / §5.10 (Accettazione maintainer; chiusura #40)
- [x] Nessuna duplicazione di PNT-0001
- [x] Oracolo `verifica-f3a-tale` + vettori
- [x] Attuazione `talec.seed` F3a + `prova-talec-exit42`

Conformità: INDICE = Accettata; F3a-codice verde.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere `sia` Seed con `sia` TALE | Lessico TALE chiuso qui; Seed resta 0008/0009 |
| Scope creep verso §50 | Solo binding+restituisce nome |
| Rompere F2 | F2 ⊆ ingressi ammessi (§5.3) |

## 9. Evoluzione e compatibilità

- F2 (PNT-0016) resta ammesso; F3a è estensione.
- Nessuna deprecazione di F2.
- Accettazione non richiede bump C2.

## 10. Profili

Obbligatoria per il profilo `talec` F3a. Non applicabile a Seed v1
(PNT-0008/0009) né a concorrenza (PNT-0011 Bozza).

## 11. Piano di migrazione / adozione

1. **Fatto:** Accettazione; #40 chiusa.
2. **Fatto:** Attuazione `talec` F3a + prove.
3. Nessun bump C2 silenzioso.

## 12. Domande aperte

Nessuna. Le decisioni sono in §5.10.

## 13. Riferimenti

- PNT-0001 §5, §49, §50
- PNT-0013 §5.4 F3, §5.6.3–§5.6.4
- PNT-0016 (Accettata) §4, §5.9
- `src/bootstrap/onda-f/LEGGIMI.md`
- Issue: https://github.com/gpicchiarelli/TALE/issues/40
