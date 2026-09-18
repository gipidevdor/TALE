# Specifica algoritmica — macchina virtuale Seed (seedbc)

**Ambito:** nucleo macchina / esecuzione del bytecode Seed (profilo exit42).  
**Prodotto logico:** interpretazione deterministica di un programma **seedbc** che
abbassa procedure Seed (`taleas.seed` / `taleld.seed`) fino al buffer di uscita.  
**Non è** un’implementazione di `taleas`/`taleld` in linguaggio ospite
(PNT-0005 Accettata): questa specifica è solo Markdown italiano.

**Versione specifica:** 1 (profilo minimo Onda C / exit42).

**Norme di riferimento:** [PNT-0005](../../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md),
[PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) (Seed v1; unica composta
`Elenco[Byte]`), [PNT-0007](../../docs/normativa/proposte/PNT-0007-seed-vm.md)
(VM seedbc — Accettata). PNT-0007 prevale su questa SPEC in caso di conflitto sul
contratto normativo. Encoding e id numerici:
[`docs/normativa/vettori/seedbc-v1.md`](../../docs/normativa/vettori/seedbc-v1.md),
[`docs/normativa/vettori/seedbc-opcode.yml`](../../docs/normativa/vettori/seedbc-opcode.yml)
— questa SPEC fissa la **semantica**.

---

## 0. Criterio di accettazione (semantico)

Sia `V` l’interprete definito sotto. Dato un programma seedbc valido che
abbassa `TaleasExit42` (risp. il punto d’ingresso `Taleld` sul canone TALO):

1. `V` termina con **halt** di successo;
2. il **buffer di uscita** in memoria è byte-identico a
   `docs/normativa/vettori/exit42.talo.bin` (177 byte) per taleas, oppure a
   `docs/normativa/vettori/exit42.macho.pre.bin` (20480 byte) per taleld;
3. a parità di seedbc e di stato iniziale, l’esecuzione è unica (nessuna
   euristica, nessun timestamp, nessun path incorporato nel risultato salvo
   I/O file **opzionale** esplicitamente invocato).

Questa SPEC **non** definisce encoding del file seedbc, smoke e2e, né vettori
binari. Non richiede I/O file per il profilo exit42 puro (canoni già in
costanti del programma).

---

## 1. Modello della macchina

### 1.1 Componenti

| Componente | Ruolo |
| --- | --- |
| `codice` | Sequenza di istruzioni seedbc (IP = indice byte o di istruzione, little-endian come da formato) |
| `pool` | Area costante di byte (letterali `Elenco[Byte]` / immediates lunghi) |
| `heap` | Magazzino degli `Elenco[Byte]` mutabili per identità di handle |
| `stack` | Pila operandi (valori) |
| `frames` | Pila di frame di chiamata (procedura) |
| `uscita` | Buffer di halt (vedi §5); inizialmente assente |

Determinismo: ogni operazione ha effetto unico sugli stati sopra.

### 1.2 Valori

Un **valore** è esattamente una delle due forme:

| Tag | Contenuto | Corrispondenza Seed |
| --- | --- | --- |
| `NAT` | intero senza segno 64 bit (`Naturale64`; `Byte`/`Naturale8`… come `NAT` 0…255 o sottoinsieme) | scalari Seed |
| `ELENCO` | handle verso un oggetto heap `Elenco[Byte]` | `Elenco[Byte]` |

Vietati altri tag in v1. Confronti e aritmetica agiscono solo su `NAT`.
Operazioni di lista agiscono solo su `ELENCO` (salvo dove indicato).

### 1.3 Oggetto `Elenco[Byte]` (heap)

Ogni handle punta a una sequenza di byte di lunghezza `n ≥ 0`.

- Lettura per indice: `e[i]` con `0 ≤ i < n` → `NAT` (0…255); fuori intervallo →
  trappola `TALE-E-SEEDVM-0010`.
- Concatenazione e packing **allocano** un nuovo oggetto (semantica da valore /
  immutabilità osservabile: i handle precedenti restano invariati).
- Lunghezza massima normativa del profilo exit42: sufficiente ai golden
  (almeno 20480 byte); superarla → `TALE-E-SEEDVM-0011`.

### 1.4 Pila operandi

- Cresce per **push**, decresce per **pop**.
- Underflow → `TALE-E-SEEDVM-0002`.
- Overflow oltre il limite di implementazione documentato dalla VM macchina →
  `TALE-E-SEEDVM-0003` (il limite deve essere ≥ al fabbisogno exit42).

Convenzione di notazione sotto: cima = destra. Esempio: `(…, a, b)` con `b` in cima.

---

## 2. Layout del frame

Ogni attivazione di procedura ha un **frame** con layout logico fisso:

```text
Frame {
  ip_ritorno : NAT      // indirizzo di ripresa nel chiamante (dopo CALL)
  fp_chiamante : indice // frame precedente; assente nel frame radice
  slot[0 .. N) : Valore // parametri + locali della procedura
}
```

### 2.1 Slot

- `N = n_parametri + n_locali` è fissato dal descrittore della procedura nel
  seedbc (formato: vettore `seedbc-v1`, fuori ownership di questa SPEC).
- `slot[0 .. n_parametri)` = argomenti nell’ordine dichiarativo Seed
  (sinistra → destra = indici crescenti).
- `slot[n_parametri .. N)` = locali; all’ingresso sono **indefinitivi** finché
  non scritti (`SET_LOCAL`); lettura di slot non inizializzato →
  `TALE-E-SEEDVM-0012`.
- `GET_LOCAL k` / `SET_LOCAL k` con `k ≥ N` → `TALE-E-SEEDVM-0004`.

### 2.2 Chiamata e ritorno (ABI)

**CALL** (vedi §4.4), con `R` = procedura destinazione a `arity` parametri:

1. Sulla pila operandi devono esserci esattamente `arity` valori in cima
   (argomento 0 più in basso, argomento `arity-1` in cima), oltre al resto
   della pila del chiamante.
2. Si crea un nuovo frame: `ip_ritorno` = IP successivo alla CALL;
   `fp_chiamante` = frame corrente; si popolano `slot[0..arity)` dagli
   argomenti **poppati** (cima → `slot[arity-1]`, …); i locali restano
   non inizializzati.
3. Si imposta IP all’entry di `R`. La pila operandi del chiamante resta sotto
   (senza gli argomenti consumati); la procedura calda usa la **stessa** pila
   operandi per i propri temporanei.

**RET**:

1. In cima alla pila deve esserci **un** valore risultato (anche un `ELENCO`
   vuoto). Procedure Seed senza uso del risultato restano comunque a un valore
   (contratto seedbc: ogni `restituisce` abbassa a un RET con un valore).
2. Si distrugge il frame corrente; IP ← `ip_ritorno`; il risultato resta in
   cima alla pila del chiamante.
3. RET sul frame radice **senza** halt precedente → `TALE-E-SEEDVM-0005`
   (il programma deve terminare con HALT).

### 2.3 Frame radice

All’avvio:

- un frame radice con `N` e entry definiti dal punto d’ingresso del seedbc
  (es. `TaleasExit42` / `TaleldExit42`);
- pila operandi vuota;
- `uscita` assente;
- IP = entry.

---

## 3. Opcode minimi — inventario

Gli **id numerici** e l’encoding degli operandi immediates appartengono a
`docs/normativa/vettori/seedbc-opcode.yml` e al formato `seedbc-v1`. Qui si
elencano i **mnemonici** obbligatori del profilo minimo C1, sufficienti ad
abbassare le operazioni usate da `taleas.seed` / `taleld.seed` (push
imm, pack/concat/`Elenco`, call/ret, confronta/salto, halt).

| Gruppo | Mnemonici |
| --- | --- |
| Immediates / stack | `PUSH_U64`, `DROP`, `DUP` |
| Aritmetica `NAT` | `ADD`, `SUB`, `MUL`, `DIV` |
| Confronto | `CMP_EQ`, `CMP_NE`, `CMP_LT`, `CMP_GT` |
| Salto | `JMP`, `JMP_SE_0`, `JMP_SE_NON_0` |
| Locali | `GET_LOCAL`, `SET_LOCAL` |
| Routine | `CALL`, `RET` |
| `Elenco[Byte]` | `ELENCO_VUOTO`, `ELENCO_DA_POOL`, `CONCAT`, `LUNGH`, `INDICE`, `PACK16`, `PACK32`, `PACK64` |
| Halt | `HALT` |
| I/O file (opzionale) | `LEGGI_FILE`, `SCRIVI_FILE` |

Estensioni oltre questa tabella richiedono aggiornamento normativo (PNT) e
nuova versione di profilo.

---

## 4. Semantica per opcode

Salvo diversa indicazione: ogni opcode avanza IP oltre sé e i suoi immediates
dopo l’effetto; i salti impostano IP in modo assoluto o relativo come da
formato (offset in unità definite da `seedbc-v1`).

### 4.1 Immediates e stack

#### `PUSH_U64 imm`

- Effetto: push `NAT(imm)` con `imm` intero 64 bit senza segno.
- Uso Seed: letterali numerici, costanti di encode, indici.

#### `DROP`

- Pre: `(…, x)` → Post: `(…)`.

#### `DUP`

- Pre: `(…, x)` → Post: `(…, x, x)`.

### 4.2 Aritmetica

Operandi: due `NAT` in cima `(…, a, b)` con `b` in cima. Risultato `NAT`.

| Opcode | Risultato | Note |
| --- | --- | --- |
| `ADD` | `(a + b) mod 2^64` | wrap senza segno |
| `SUB` | `(a - b) mod 2^64` | wrap; corrisponde a `meno` su dominio chiuso |
| `MUL` | `(a * b) mod 2^64` | |
| `DIV` | `⌊a / b⌋` | se `b = 0` → `TALE-E-SEEDVM-0006` |

Tag non `NAT` → `TALE-E-SEEDVM-0007`.

Allineamento Seed: `più`/`meno`/`per`/`diviso` su `Naturale64` nel profilo
exit42 restano nel sottoinsieme dove wrap e aritmetica matematica coincidono
con i valori usati (es. `Resto256`, encode MOVZ/SVC).

### 4.3 Confronto e salto

#### Confronti

Pre: `(…, a, b)` entrambi `NAT`. Post: `(…, r)` con `r ∈ {0, 1}`.

| Opcode | `r = 1` sse |
| --- | --- |
| `CMP_EQ` | `a = b` (`uguale`) |
| `CMP_NE` | `a ≠ b` (`diverso`) |
| `CMP_LT` | `a < b` (`minore`) |
| `CMP_GT` | `a > b` (`maggiore`) |

#### Salti

| Opcode | Effetto |
| --- | --- |
| `JMP dest` | IP ← `dest` |
| `JMP_SE_0 dest` | pop un `NAT`; se `= 0` allora IP ← `dest`, altrimenti IP successivo |
| `JMP_SE_NON_0 dest` | pop un `NAT`; se `≠ 0` allora IP ← `dest`, altrimenti IP successivo |

Abbassamento tipico:

- `se cond; allora A; altrimenti B` → valuta `cond` a 0/1, `JMP_SE_0` / catena;
- `mentre cond; ripeti corpo` → test in testa o coda con `JMP` all’indietro.

`dest` fuori dal segmento codice → `TALE-E-SEEDVM-0008`.

### 4.4 Procedura

#### `CALL id_procedura`

Vedi ABI §2.2. `id_procedura` sconosciuto → `TALE-E-SEEDVM-0009`.
Arità incongruente (meno di `arity` valori in pila) → underflow §1.4.

#### `RET`

Vedi §2.2.

### 4.5 Operazioni su `Elenco[Byte]`

#### `ELENCO_VUOTO`

- Push handle a nuovo `Elenco` di lunghezza 0 (`[]`).

#### `ELENCO_DA_POOL off len`

- Copia `len` byte dal `pool` a partire da `off` in un nuovo `Elenco`; push handle.
- Intervallo fuori pool → `TALE-E-SEEDVM-0013`.
- Uso: letterali lunghi (`TestoCanoneA64`, `TaloCanone`, …).

#### `CONCAT`

- Pre: `(…, a, b)` entrambi `ELENCO`.
- Post: `(…, c)` con `c` = concatenazione `a` poi `b` (`a più b` / `Unisci`).
- Non modifica `a` né `b`.

#### `LUNGH`

- Pre: `(…, e)` `ELENCO` → Post: `(…, NAT(n))` con `n =` lunghezza.

#### `INDICE`

- Pre: `(…, e, i)` con `e` `ELENCO`, `i` `NAT` → Post: `(…, NAT(e[i]))`.
- Fuori intervallo → `TALE-E-SEEDVM-0010`.
- Uso: `e[i]`, confronti a byte, `Leggi16`/`Leggi32` abbassati in sequenza.

#### `PACK16`

- Pre: `(…, n)` `NAT`.
- Post: `(…, e)` `ELENCO` di 2 byte little-endian: `n mod 256`, `⌊n/256⌋ mod 256`.
- Equivalente Seed: `Pack16`.

#### `PACK32`

- Pre: `(…, n)` `NAT`.
- Post: 4 byte LE (`Pack32` / `ByteDi` iterato).

#### `PACK64`

- Pre: `(…, n)` `NAT`.
- Post: 8 byte LE (`Pack64` in `taleld.seed`).

**Nota:** un letterale corto `[b0, b1, …]` si abbassa come `ELENCO_VUOTO` seguito
da una sequenza di `PUSH_U64 bi`, costruzione mono-byte (`PACK` non necessario:
`ELENCO_VUOTO` + `CONCAT` con elenchi da un byte ottenuti da pool di lunghezza 1,
oppure da `PUSH_U64` + primitiva equivalente documentata nel lower). Il lower
ufficiale (Onda C2) fissa una sola forma; la VM accetta entrambe se presenti
nel codice valido.

**Confronto di intervalli** (`UgualeIntervallo`): non è un opcode dedicato in
v1; si abbassa a ciclo `mentre` + `INDICE` + `CMP_*` + salti (come nel sorgente
Seed).

### 4.6 Halt — `HALT`

Vedi §5.

### 4.7 I/O file opzionale

Vedi §6. Se la VM è costruita **senza** I/O, incontrare `LEGGI_FILE` /
`SCRIVI_FILE` → `TALE-E-SEEDVM-0020`.

---

## 5. Halt e buffer di uscita

### 5.1 Istruzione `HALT`

Precondizione: in cima alla pila un valore `ELENCO` (il **buffer di uscita**).

Effetti atomici:

1. Si poppa l’`ELENCO` e lo si memorizza in `uscita` (copia byte-identica della
   sequenza heap).
2. Si svuota il significato operativo della macchina: nessun opcode ulteriore.
3. Codice di terminazione processo host della VM: **0** (successo semantico).

Pila con tag non `ELENCO` → `TALE-E-SEEDVM-0014`.  
`HALT` con pila vuota → underflow.

### 5.2 Contratto col profilo exit42

| Programma abbassato | Contenuto atteso di `uscita` |
| --- | --- |
| `TaleasExit42` | 177 byte = `exit42.talo.bin` |
| punto d’ingresso taleld su canone | 20480 byte = `exit42.macho.pre.bin` |

Il confronto byte-identico è dovere degli smoke (Onda C3), non di questa SPEC.

### 5.3 Assenza di halt

Esecuzione che esaurisce il codice senza `HALT`, o loop senza uscita: la VM
macchina deve imporre un limite di passi o rivelare non-terminazione in sede
di prova; semanticamente il programma seedbc del profilo exit42 **deve**
raggiungere `HALT`.

---

## 6. I/O file opzionale

Il profilo exit42 **può** essere eseguito senza opcode di I/O: ingresso e
canoni sono nel `pool` / costanti; l’uscita è solo il buffer di `HALT`.
L’host (smoke) può scrivere `uscita` su filesystem **dopo** halt senza opcode.

Per programmi Seed che leggono/scrivono file come `Elenco[Byte]` (PNT-0006 §5.1),
la VM **può** esporre due opcode. Non sono obbligatori nel binario minimo della
slice exit42.

### 6.1 `LEGGI_FILE`

- Pre: `(…, percorso)` con `percorso` `ELENCO` = sequenza UTF-8 del path.
- Effetto: legge l’intero file in un nuovo `ELENCO`; push handle.
- File assente o non leggibile → `TALE-E-SEEDVM-0021`.
- Il path non entra nel buffer di `HALT` salvo esplicita concatenazione nel
  programma.

### 6.2 `SCRIVI_FILE`

- Pre: `(…, percorso, dati)` entrambi `ELENCO` (`dati` in cima).
- Effetto: scrive i byte di `dati` sul path (crea/sovrascrive); non lascia
  valori in pila.
- Errore di scrittura → `TALE-E-SEEDVM-0022`.

### 6.3 Policy

- Vietato usare I/O per introdurre non-determinismo nei golden (contenuti
  diversi a parità di seedbc).
- Gli smoke C3 preferiscono: seedbc senza I/O + host che persiste `uscita`.

---

## 7. Trappole (codici)

| Codice | Condizione |
| --- | --- |
| `TALE-E-SEEDVM-0002` | Underflow pila |
| `TALE-E-SEEDVM-0003` | Overflow pila |
| `TALE-E-SEEDVM-0004` | Indice locale fuori frame |
| `TALE-E-SEEDVM-0005` | `RET` sul frame radice |
| `TALE-E-SEEDVM-0006` | Divisione per zero |
| `TALE-E-SEEDVM-0007` | Tag valore incongruente |
| `TALE-E-SEEDVM-0008` | Destinazione salto illegale |
| `TALE-E-SEEDVM-0009` | `CALL` a procedura assente |
| `TALE-E-SEEDVM-0010` | Indice `Elenco` fuori intervallo |
| `TALE-E-SEEDVM-0011` | Lunghezza `Elenco` oltre limite |
| `TALE-E-SEEDVM-0012` | Lettura locale non inizializzato |
| `TALE-E-SEEDVM-0013` | Intervallo `pool` illegale |
| `TALE-E-SEEDVM-0014` | `HALT` senza `ELENCO` |
| `TALE-E-SEEDVM-0020` | Opcode I/O non supportato |
| `TALE-E-SEEDVM-0021` | `LEGGI_FILE` fallita |
| `TALE-E-SEEDVM-0022` | `SCRIVI_FILE` fallita |

In trappola: nessun `uscita` di successo; terminazione host ≠ 0 (valore
concreto scelto dall’implementazione macchina, documentato in sede C3).

---

## 8. Fuori ambito (questa SPEC)

- Encoding file seedbc, magia, versioning → vettore formato (C1c).
- Tabella id→mnemonic numerica → `seedbc-opcode.yml` (C1d).
- Testo PNT e stati normativi → proposta PNT-0007 VM (C1a).
- Abbassamento concreto `.seed` → `.seedbc` → Onda C2.
- Interprete AArch64 / Mach-O e smoke → Onda C3.
- Parser del testo `.seed` (Onda D).

---

## 9. Riferimenti di lavoro

- [`taleas.seed`](../seed/taleas.seed) — operazioni da coprire (arith, `Unisci`,
  pack, indici, `se`/`mentre`, procedura, uscita TALO).
- [`taleld.seed`](../seed/taleld.seed) — come sopra + `Pack64` / letture multi-byte.
- [`SPEC-assemblatore.md`](SPEC-assemblatore.md), [`SPEC-collegatore.md`](SPEC-collegatore.md) —
  semantica algoritmica degli strumenti (non della VM).
- PNT-0006 §5.1–§5.2 — capacità Seed e `Elenco[Byte]`.
