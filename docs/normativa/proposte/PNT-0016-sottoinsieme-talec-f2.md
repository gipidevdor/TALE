---
pnt: 0016
titolo: "Sottoinsieme TALE minimo per talec F2 (exit42)"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Giacomo Picchiarelli
discussione: https://github.com/gpicchiarelli/TALE/issues/38
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0003
  - 0004
  - 0005
  - 0013
---

# PNT-0016 — Sottoinsieme TALE minimo per talec F2 (exit42)

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0016 |
| Titolo | Sottoinsieme TALE minimo per talec F2 (exit42) |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/38 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0013 |
| Stato attuativo | F2b+13: diagnostiche §5.7 in Seed; e2e seed-vm; C2 flattened affiancato |

## 2. Abstract

Questa proposta, **Accettata**, specializza il sottoinsieme di TALE necessario
al traguardo F2 di [PNT-0013](PNT-0013-talec-fase6.md) (**Accettata**): un
modulo sorgente minimo il cui abbassamento via `talec` → `taleas` → `taleld`
produce Mach-O con uscita 42. Fissa lessico, grammatica LL(1), TALE-0, tipi e
programma canone (§5). **Non** chiude il §50 di PNT-0001 oltre questo
sottoinsieme. Gate codice (PNT-0013 §5.6.3): soddisfatto per F2b.

## 3. Motivazione

### 3.1 Problema

PNT-0013 vincola perimetro e criterio F2, ma rimanda lessico/grammatica/TALE-0
a PNT dedicate. Senza questa specializzazione, l’attuazione inventerebbe
canone o resterebbe bloccata.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Il sottoinsieme è norma di linguaggio (PNT-0001 §5, §49) e contratto di
ingresso di `talec` (PNT-0005), non convenzione di un singolo file di prova.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Riutilizzare integralmente la grammatica Seed (0008/0009) come TALE | Seed ≠ TALE; confusione di canone |
| Aspettare chiusura §50 completa | Ritarda F2 oltre ogni ragione |
| Programma solo in A64/TALO senza sorgente `.tale` | Non dimostra Fase 6 (`talec`) |
| Introdurre RI in questo sottoinsieme | Contrasta PNT-0013 §5.6.2 |
| Sinonimi di `restituisce` (`ritorna`, …) | Vietati da PNT-0001 §5 |
| Dichiarazioni / `sia` / tipi espliciti già in F2 | Oltre il minimo sufficiente a exit42; rinviate |

## 5. Specifica / soluzione

### 5.1 Obiettivo osservabile (ereditato)

Soddisfare PNT-0013 §5.5 su Apple Silicon / macOS: sorgente del sottoinsieme →
`talec` → `taleas` → `taleld` → Mach-O con **uscita 42**; regressioni Seed
verdi; nessun bump silenzioso C2.

### 5.2 Lessico minimo

UTF-8. Spazi e fine riga separano i token (PNT-0001 §6) e sono scarto
lessicale tra token. Commenti di riga: `;` fino a fine riga — **ammessi nel
profilo Accettato** (allineati ai vettori A64; non semantici).

| Classe | Forma | Note |
| --- | --- | --- |
| Verbo operativo | `restituisce` | Unico verbo del sottoinsieme; PNT-0001 §5 |
| Letterale intero | cifre decimali ASCII `0`–`9`, senza segno, senza `_` | Valore canone: `42` |
| Terminatore di periodo | `.` | PNT-0001 §7 / §49 |
| Commento | `;` … fine riga | Ignorato; parte del profilo |

Niente altri token ammessi nel sottoinsieme F2 (né identificatori, né `sia`,
né parole Seed `procedura`).

### 5.3 Grammatica LL(1)

Notazione EBNF; un lookahead di un token basta.

```text
Modulo      ::= { Commento | NL | Spazio } Periodo { Commento | NL | Spazio }
Periodo     ::= 'restituisce' LetteraleIntero '.'
LetteraleIntero ::= Cifra { Cifra }
Cifra       ::= '0' | … | '9'
```

Un **Modulo** F2 contiene **esattamente un** `Periodo` (dopo scarto
commenti/spazi/righe vuote). Ogni altro prefisso → rifiuto sintattico.

### 5.4 Forma TALE-0 minima

Albero normativo (unica forma per il periodo ammesso):

```text
RestituzioneProcesso
  valore: Naturale64   # interpretazione del letterale; canone = 42
```

Invarianti:

1. Una sola radice `RestituzioneProcesso` per modulo F2.
2. `valore` è l’intero non negativo denotato dal letterale (base 10).
3. Nessun figlio ulteriore; nessuna RI.

Semantica di piattaforma (legame a PNT-0004): `RestituzioneProcesso(valore)`
al punto d’ingresso del modulo si abbassa alla terminazione processo con
codice di uscita `valore` via SYS_exit (stesso meccanismo del vettore
`exit42.a64.txt` quando `valore = 42`).

### 5.5 Tipi minimi

| Costrutto | Tipo | Regola |
| --- | --- | --- |
| Letterale decimale nel sottoinsieme | `Intero` | Citato da PNT-0001 |
| Operando di `restituisce` | deve essere `Intero` | Altrimenti `TALE-E-TALEC-TIPO-001` |
| Valore dopo denotazione | in **0…255** | Altrimenti `TALE-E-TALEC-SEMANTICA-001` |

Niente variabili, niente conversioni, niente inferenza oltre il tipo del
letterale.

### 5.6 Programma canone F2

File normativo:
[`docs/normativa/vettori/exit42.tale.txt`](../vettori/exit42.tale.txt)

Contenuto utile (senza commenti):

```text
restituisce 42.
```

Abbassamento obbligatorio (F2, `valore = 42`):

1. TALE-0 = `RestituzioneProcesso(42)`.
2. Emissioni verso `taleas` equivalenti funzionalmente a
   [`exit42.a64.txt`](../vettori/exit42.a64.txt) (MOVZ X0,#42; MOVZ X16,#1;
   SVC #0x80) e/o TALO con simbolo `_inizio` come in
   [`exit42.talo.bin`](../vettori/exit42.talo.bin).
3. `taleld` → Mach-O; esecuzione → uscita processo **42**.

Non è richiesta identità byte col golden C2 Seed.

### 5.7 Diagnostiche minime

Prefisso `TALE-E-TALEC-*` (PNT-0013 §5.6.5). Set minimo F2:

| Codice | Quando |
| --- | --- |
| `TALE-E-TALEC-LESSICO-001` | Carattere o token fuori §5.2 |
| `TALE-E-TALEC-SINTASSI-001` | Violazione §5.3 (periodo assente/multiplo/malformato) |
| `TALE-E-TALEC-TIPO-001` | Operando di `restituisce` non `Intero` |
| `TALE-E-TALEC-SEMANTICA-001` | Letterale denotato fuori **0…255** |

### 5.8 Vincoli ereditati (non ridiscussi)

- Catena `taleas`/`taleld` (PNT-0013 §5.6.1).
- Nessuna RI obbligatoria in F2 (§5.6.2).
- Nessuna chiusura §50 / PNT-0011 oltre questo sottoinsieme (§5.6.4).
- Implementazione `talec` in Seed/TALE, non C (§5.6.6).

### 5.9 Metodo Onda F (slice)

| Slice | Contenuto | Gate |
| --- | --- | --- |
| F2a | Norma PNT-0016 | **Chiuso** — Accettata |
| F2b | Codice `talec` verso §5.1 | [#39](https://github.com/gpicchiarelli/TALE/issues/39) |
| F3 | Estensione sottoinsieme | [PNT-0017](PNT-0017-sottoinsieme-talec-f3-sia.md)…[PNT-0315](PNT-0315-sottoinsieme-talec-f3km-tre-sia-settantaquattresimo-nome.md) **Accettate** · prossimo F3kn (catena a settantacinque letterali) |

### 5.10 Decisioni chiuse (ex questioni)

1. Intervallo codice di uscita: **0…255** (§5.5 / §5.7).
2. Commenti `;` … fine riga: **nel profilo Accettato**.
3. Spazi e NL: scarto lessicale ammesso (§5.3).

## 6. Proprietà

### 6.1 Proprietà garantite

- Sottoinsieme sufficiente e non ambiguo per PNT-0013 §5.5.
- Lessico chiuso su `restituisce` + letterale + `.` (+ commenti `;`).
- LL(1) sul sottoinsieme (§5.3).
- Una sola forma TALE-0 per il periodo canone (§5.4).

### 6.2 Proprietà non garantite

- Completezza lessicale/grammaticale oltre F2.
- Prestazioni, RI, concorrenza, Fase 7.
- Parità byte con golden Seed C2.
- Completamento di `talec` prodotto (F2b).

## 7. Verifica

Checklist Accettazione (soddisfatta):

- [x] §5.2–§5.7 compiuti
- [x] Programma canone e vettori A64/TALO
- [x] Nessuna duplicazione di PNT-0001
- [x] Nessuna chiusura §50 non dichiarata
- [x] Consenso §5.10 / chiusura #38
- [x] Oracolo host: `make verifica-exit42-tale` (≠ prodotto `talec`)

Conformità post-Accettazione: INDICE = Accettata; F2b = #39.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Inventare lessico non ufficiale | Solo `restituisce` (PNT-0001 §5) |
| Far passare Seed come TALE | §4; niente `procedura` |
| Scope creep | Solo quanto serve a exit42 |
| Confondere `restituisce` valore vs exit processo | §5.4 |
| Oracolo host scambiato per `talec` | §7; PNT-0005; header script |

## 9. Piano di migrazione / adozione

1. **Fatto:** Accettazione; #38 chiusa.
2. F2b: attuazione `talec` in Seed/TALE — [#39](https://github.com/gpicchiarelli/TALE/issues/39).
3. Aggiornare `onda-f/LEGGIMI` e `progetto-tale.md` a ogni slice.

## 10. Riferimenti

- PNT-0001 §5, §6, §7, §36, §48 Fase 6, §49, §50
- PNT-0002, PNT-0003, PNT-0004, PNT-0005
- PNT-0013 (Accettata) §5.3–§5.6
- Vettori: `exit42.tale.txt`, `exit42.a64.txt`, `exit42.talo.bin`
- `src/bootstrap/onda-f/LEGGIMI.md`
- Issue norma: https://github.com/gpicchiarelli/TALE/issues/38
- Issue F2b: https://github.com/gpicchiarelli/TALE/issues/39

## 11. Questioni aperte

Nessuna. Le ex questioni sono chiuse in §5.10.
