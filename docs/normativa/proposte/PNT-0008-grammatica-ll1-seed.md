---
pnt: 0008
titolo: "Grammatica LL(1) di TALE-Seed v1"
stato: Bozza
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Progetto TALE
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0006
---

# PNT-0008 — Grammatica LL(1) di TALE-Seed v1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0008 |
| Titolo | Grammatica LL(1) di TALE-Seed v1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0006 |

## 2. Abstract

Questa proposta fissa la **grammatica formale LL(1)** di TALE-Seed v1
(analizzatore a discesa ricorsiva predittiva; espressioni Pratt), chiudendo in
bozza le questioni aperte di PNT-0001 §50.1 (grammatica minima, per il
sottoinsieme Seed), §50.4 (forma delle dichiarazioni), §50.5 (forma delle
funzioni/routine) e §50.6 (forma dell’iterazione) **limitate a Seed v1**.
Allinea le forme minime di PNT-0006 §5.2, il lessico machine-readable
`docs/normativa/vettori/lessico-seed-v1.yml` e le convenzioni osservate nelle
SPEC bootstrap (`src/bootstrap/SPEC-*.md`). Non riscrive PNT-0001 né modifica
il lessico congelato di PNT-0006. Stato **Bozza**: non è ancora canone.

> **Nota di allineamento lessicale (Gate 0):** il lessico Seed v1 ufficiale
> (PNT-0006 Accettata) usa `procedura` / `restituisce`, non `routine` / `->`.
> Questa bozza andrà allineata a quel lessico prima dell’Accettata, senza
> riaprire il canone di PNT-0006 né il body di PNT-0007.

## 3. Motivazione

### 3.1 Problema

PNT-0006 Accettata fissa lessico chiuso, tipi e forme minime illustrative, ma
non una grammatica con token, FIRST/FOLLOW e regole di ambiguità sufficienti a
giudicare conformità di un analizzatore Seed o a rifiutare programmi
malformati in modo deterministico. PNT-0001 §14.3 e §49 richiedono grammatica
prevalentemente LL(1) e Pratt per le espressioni; §50.1/4/5/6 restano aperte
per il TALE completo e non sono state chiuse per Seed.

Senza questa PNT, implementazioni parallele (Onda C, verificatori, futuri
parser) rischiano dialetti incompatibili sulle stesse forme «minime».

### 3.2 Perché nel linguaggio o nella catena degli strumenti

La grammatica Seed appartiene al **linguaggio del prodotto** nella catena di
bootstrap (PNT-0005, PNT-0006), non a una convenzione di un singolo file
`*.seed`. Condiziona lexer, analizzatore e diagnostiche; non è materia di
applicazione utente.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Non fare nulla | Lascia §50.1/4/5/6 aperte anche per Seed; dialetti divergenti. |
| Grammatica LALR/GLR o ritorno indietro illimitato | Viola PNT-0001 §14.3. |
| Solo esempi PNT-0006 senza produzioni | Insufficiente a verifica di conformità. |
| Chiudere l’intera grammatica TALE utente in questa PNT | Fuori ambito Seed; ritarda il bootstrap. |
| Aggiungere parole al lessico per «sintassi più comoda» | Vietato: lessico congelato (PNT-0006 §5.2.1). |

## 5. Specifica / soluzione

### 5.1 Ambito e stato

1. Ambito: **TALE-Seed v1** soltanto (estensione file `.seed`).
2. Stato: **Bozza**. Non eleva a canone finché non Accettata.
3. Non modifica PNT-0006 §5.2.1 (lessico) né `lessico-seed-v1.yml` salvo
   allineamento descrittivo già presente.
4. Non chiude le voci §50 per il **TALE completo**; chiude in bozza solo il
   sottoinsieme Seed indicato in §2.
5. Forma dei moduli Seed: [PNT-0009](PNT-0009-forma-moduli-seed.md).
6. Runtime / Onda C: fuori ambito.

### 5.2 Pipeline di analisi

```text
byte UTF-8 del file .seed
  → Lexer (token)
  → Analizzatore LL(1) (unità / proposizioni)
  → Espressioni: Pratt (precedenza/associatività §5.6)
```

Determinismo: a parità di byte in ingresso, l’albero sintattico astratto (AST)
è unico. Vietati ritorno indietro illimitato, interpretazioni multiple e
risoluzione semantica tardiva di ambiguità grammaticali evitabili
(PNT-0001 §14.3).

### 5.3 Lexer

#### 5.3.1 Alfabeto e commenti

- Sorgente: UTF-8. Byte ≥ `0x80` fuori da letterali numerici/stringhe non
  ammessi in Seed v1 → errore lessicale.
- Fine riga: `U+000A`. `U+000D` immediatamente prima di `\n` è ignorato.
- Commento di linea: da `#` fino a fine riga (escluso `\n`); non produce token.
  Il carattere `#` non compare nel lessico strutturale PNT-0006; è ammesso solo
  come introduzione di commento.
- Spazi e tabulazioni (`U+0020`, `U+0009`) separano token; non sono significativi
  oltre la separazione. L’indentazione non è semantica (PNT-0001 §49).

#### 5.3.2 Classi di token

| Classe | Forma | Note |
| --- | --- | --- |
| `PAROLA_STRUTTURALE` | una delle parole strutturali di `lessico-seed-v1.yml` | case-sensitive |
| `TIPO` | `Naturale8` \| `Naturale16` \| `Naturale32` \| `Naturale64` \| `Byte` \| `Elenco` | come YAML |
| `OPERATORE_TESTUALE` | `uguale` \| `diverso` \| `minore` \| `maggiore` \| `più` \| `meno` \| `per` \| `diviso` | |
| `IDENTIFICATORE` | `[A-Za-z_][A-Za-z0-9_]*` non coincidente con parola del lessico né con sinonimo vietato | nomi di routine, parametri, variabili |
| `NUMERO` | `[0-9]+` (decimale senza segno) | valore in `Naturale64` a livello semantico |
| `PUNTEGGIATURA` | `.` `;` `,` `:` `(` `)` `[` `]` | tabella PNT-0006 |
| `FRECCIA` | `->` | segno di forma (`segni_forma`) |
| `UGUALE` | `=` | segno di forma (`segni_forma`) |

Ogni altra sequenza è errore lessicale. Sinonimi vietati
(`lessico-seed-v1.yml` / PNT-0006) usati come parola riservata → errore.

### 5.4 Grammatica LL(1) — unità e proposizioni

Notazione: `|` alternativa; `[ X ]` opzionale; `{ X }` zero o più; terminali tra
backtick o in MAIUSCOLO come classi §5.3.2.

```text
UnitàSeed        ::= { DichiarazioneRoutine }

DichiarazioneRoutine ::=
  `routine` IDENTIFICATORE `(` [ ListaParametri ] `)` `->` Tipo `.`
  CorpoRoutine

ListaParametri   ::= Parametro { `,` Parametro }
Parametro        ::= IDENTIFICATORE `:` Tipo

Tipo             ::= TipoScalare | TipoElenco
TipoScalare      ::= `Naturale8` | `Naturale16` | `Naturale32` | `Naturale64` | `Byte`
TipoElenco       ::= `Elenco` `[` `Byte` `]`

CorpoRoutine     ::= { Proposizione }          (* fino alla prossima `routine` o EOF *)

Proposizione     ::=
    DichiarazioneSia
  | AlternativaSe
  | CicloMentre
  | Restituzione
  | `.`                       (* periodo vuoto / chiusura esplicita di blocco interno *)

DichiarazioneSia ::= `sia` IDENTIFICATORE `:` Tipo `=` Espressione `.`

AlternativaSe    ::=
  `se` Espressione `;` `allora` SequenzaProposizione
  [ `altrimenti` SequenzaProposizione ]
  `.`

CicloMentre      ::=
  `mentre` Espressione `;` `ripeti` SequenzaProposizione
  `.`

Restituzione     ::= `restituisce` Espressione `.`

SequenzaProposizione ::= { Proposizione }
```

**Vincolo LL(1):** dopo `se` / `mentre` il token successivo appartiene a
FIRST(Espressione); dopo `;` si prevede `allora` oppure `ripeti` secondo la
forma aperta. Nessuna forma `se` senza `allora`. Il ramo `altrimenti` è
opzionale ed è deciso dal lookahead `altrimenti`.

**Punto `.`:** chiude il periodo della forma aperta (`sia`, `se`…, `mentre`…,
`restituisce`, intestazione `routine`). Un `.` isolato come proposizione è
ammesso solo come chiusura esplicita di sequenza interna già aperta dalle
forme sopra (allineato agli esempi Seed esistenti).

### 5.5 Dichiarazioni e routine (chiusura §50.4 / §50.5 per Seed)

1. L’unica dichiarazione di sottoprogramma in Seed v1 è `routine` (§5.4).
2. Parametri e risultato: tipi espliciti; niente inferenza di tipo.
3. `sia` introduce un legame locale immutabile nel corpo: riesecuzione dello
   stesso nome nello stesso ambito (come negli esempi Seed) **ridefinisce** il
   legame per le proposizioni successive nello stesso corpo (semantica di
   riassegnazione lessicale a scopo bootstrap); non introduce mutabilità di
   cella condivisa.
4. Vietate in Seed v1: record nominati, generici oltre `Elenco[Byte]`,
   dichiarazioni di tipo utente, overloading.

### 5.6 Espressioni (Pratt)

#### 5.6.1 Atomi

```text
EspressionePrimaria ::=
    NUMERO
  | IDENTIFICATORE
  | Chiamata
  | LetteraleElenco
  | `(` Espressione `)`
  | AccessoIndice

Chiamata         ::= IDENTIFICATORE `(` [ ListaArgomenti ] `)`
ListaArgomenti   ::= Espressione { `,` Espressione }

LetteraleElenco  ::= `[` [ Espressione { `,` Espressione } ] `]`

AccessoIndice    ::= EspressionePrimaria `[` Espressione `]`
```

`AccessoIndice` si applica solo a valori di tipo `Elenco[Byte]` in semantica;
la grammatica ammette la forma `primaria[indice]` con associatività a sinistra
(suffisso Pratt).

#### 5.6.2 Operatori testuali (infissi)

Tutti gli operatori testuali del lessico sono **infissi**, associatività a
**sinistra**, precedenze (dal più stretto al più largo):

| Livello | Operatori | Ruolo |
| ---: | --- | --- |
| 40 | `per`, `diviso` | moltiplicativi |
| 30 | `più`, `meno` | additivi / concatenazione `Elenco[Byte]` per `più` |
| 20 | `uguale`, `diverso`, `minore`, `maggiore` | confronti |

Niente operatori prefissi/suffissi oltre l’indicizzazione. Niente operatori
bit a bit in Seed v1 (PNT-0006 / LEGGIMI Seed).

### 5.7 Tipi e letterali (richiamo normativo)

- Unica struttura composta: `Elenco[Byte]` (PNT-0006 §5.2.2).
- Letterale `[]` e `[e1, e2, …]` con elementi riducibili a `Byte` o a
  espressioni di valore byte.
- Indice `e[i]` → `Byte`.
- `più` tra due `Elenco[Byte]`: concatenazione.

### 5.8 Relazione con le SPEC bootstrap

Le SPEC in `src/bootstrap/SPEC-assemblatore.md` e `SPEC-collegatore.md`
definiscono algoritmi **degli strumenti** (lexer A64, writer TALO, …), non la
grammatica del linguaggio Seed. Questa PNT governa la sintassi dei file
`*.seed` che implementano quegli algoritmi. In caso di conflitto tra un
commento in sorgente Seed e questa PNT (una volta Accettata), vince la PNT.

## 6. Proprietà

### 6.1 Proprietà garantite

- Grammatica Seed v1 prevalentemente LL(1) con espressioni Pratt, allineata a
  PNT-0001 §14.3 e al lessico PNT-0006.
- Forme `routine` / `sia` / `se`…`allora`…`altrimenti` / `mentre`…`ripeti` /
  `restituisce` verificabili contro produzioni esplicite.
- Chiusura in bozza di §50.1, §50.4, §50.5, §50.6 **per Seed v1**.

### 6.2 Proprietà non garantite

- Grammatica del TALE utente completo.
- Semantica dinamica completa, tipizzazione avanzata, effetti, errori tipizzati.
- Eseguibilità (Onda C) o criterio di conformità runtime.
- Operatori bit a bit, stringhe tipizzate, moduli multi-file con import
  (vedi PNT-0009).

## 7. Verifica

1. Ogni programma sotto `src/seed/*.seed` (profilo exit42) deve essere
   accettato dalla grammatica di questa PNT, salvo scostamenti documentati in
   discussione prima dell’accettazione.
2. `make verifica-seed` resta verde sul lessico; non sostituisce un parser, ma
   non deve contraddire questa grammatica.
3. Casi d’angolo obbligatori (checklist di revisione):
   - parola fuori lessico → rifiuto;
   - `Elenco[Naturale8]` → rifiuto;
   - `se` senza `allora` → rifiuto;
   - mancanza di `.` di chiusura periodo → rifiuto;
   - espressione `a più b per c` → `(a più (b per c))` per precedenza.
4. Prima dell’accettazione: almeno un corpus positivo (file Seed ufficiali) e
   un corpus negativo minimo in `docs/normativa/vettori/` o `prove/` secondo
   policy.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Divergenza dagli esempi Seed già scritti | Verifica §7.1; eventuale aggiustamento Bozza prima di Accettata |
| Ambito `sia` ridefinito vs immutabilità TALE completo | Limitato a Seed v1; TALE completo resta §50 aperto |
| Interazione PNT-0009 (moduli) | Unità sintattica = contenuto di un modulo file |
| Interazione PNT-0007 (concorrenza) | Seed senza concorrenza (PNT-0006); nessuna produzione concorrente |
| Pressione ad ampliare il lessico | Rifiutata; serve nuova PNT su PNT-0006 |

## 9. Evoluzione e compatibilità

- Estensioni grammaticali Seed richiedono nuova PNT o revisione di questa.
- Quando il TALE completo assorbirà Seed, questa PNT resta contratto storico di
  bootstrap (come PNT-0006).
- Compatibilità: sorgenti `.seed` del profilo exit42 devono restare validi
  senza modifica lessicale.

## 10. Profili

| Profilo | Applicabilità |
| --- | --- |
| Bootstrap / toolchain Seed v1 | Obbligatoria (una volta Accettata) |
| TALE utente completo | Non applicabile; grammatica distinta da PNT future |
| Concorrenza (§50.15 / PNT-0007) | Non applicabile a Seed v1 |

## 11. Domande aperte

1. Confermare la semantica di **ridefinizione** di `sia` nello stesso corpo
   versus introduzione di assegnazione esplicita in PNT successiva.
2. Se ammettere commenti solo con `#` o anche una forma aggiuntiva senza
   toccare il lessico strutturale.
3. Precisione del corpus negativo minimo obbligatorio prima di Accettata.

## 12. Riferimenti

- PNT-0001 §14.3, §49, §50.1, §50.4, §50.5, §50.6, §51
- PNT-0006 §5.1–§5.2 (Accettata)
- `docs/normativa/vettori/lessico-seed-v1.yml`
- `src/bootstrap/SPEC-assemblatore.md`, `SPEC-collegatore.md` (algoritmi strumenti)
- `src/seed/LEGGIMI.md` (convenzioni; non canone)
- PNT-0009 — forma moduli Seed
