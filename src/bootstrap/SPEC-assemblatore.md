# Specifica algoritmica — assemblatore minimo (testo → TALO v1)

**Ambito:** nucleo macchina / TALE-Seed futuro.  
**Prodotto:** oggetto **TALO v1** byte-identico al canone  
[`docs/normativa/vettori/exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin).  
**Non è** un’implementazione di `taleas` (PNT-0005 Accettata): questa specifica è
solo Markdown italiano, senza codice ospite.

**Norme di riferimento (Accettate):** PNT-0002 (TALO), PNT-0003 (AArch64 minimo),
PNT-0004 (simbolo `_inizio`).  
**Catalogo dichiarativo:**  
[`docs/normativa/vettori/catalogo-a64-minimo.yml`](../../docs/normativa/vettori/catalogo-a64-minimo.yml).  
**Ingresso di prova:** [`exit42.a64.txt`](exit42.a64.txt) (copia di lavoro;
canone = `docs/normativa/vettori/exit42.a64.txt`).

---

## 0. Criterio di accettazione

Sia `A` l’algoritmo definito sotto. Su UTF-8 del file `exit42.a64.txt` (canone
vettori), `A` deve produrre una sequenza di byte `B` tale che:

1. `B` = contenuto di `docs/normativa/vettori/exit42.talo.bin` (confronto
   **byte-identico**, lunghezza 177);
2. equivalente testuale: `B` coincide con la decodifica esadecimale di
   `docs/normativa/vettori/exit42.talo.hex` (righe non commento);
3. l’impronta CRC-32/ISO-HDLC (PNT-0002 §5.3.1) di `B` vale `0x891900BB`.

Nessun altro criterio (Mach-O, firma, esecuzione) appartiene a questa specifica.
Il collegatore è definito in [`SPEC-collegatore.md`](SPEC-collegatore.md).

---

## 1. Pipeline (ordine fisso)

```text
testo UTF-8
  → [Passo 1] Lexer A64 minimo
  → [Passo 2] Analizzatore di istruzioni (AST lineare)
  → [Passo 3] Encode da catalogo → Elenco[Word32]
  → [Passo 4] Writer TALO v1 → Elenco[Byte]
```

Determinismo: a parità di testo in ingresso (byte UTF-8 identici) e di catalogo
versione 1, l’uscita è unica. Vietate euristiche, ordinamenti non normati,
timestamp, path nel file oggetto.

---

## 2. Passo 1 — Lexer A64 minimo

### 2.1 Alfabeto e convenzioni

- Sorgente: UTF-8; solo caratteri ASCII del sottoinsieme sotto (byte ≥ 0x80 =
  errore `TALE-E-ASM-0001`).
- Fine riga: `U+000A` (`\n`). `U+000D` opzionale prima di `\n` (ignorato).
- Commento: da `;` fino a fine riga (escluso il `\n`); il commento non produce
  token.
- Spazi e tabulazioni (`U+0020`, `U+0009`) separano token; non sono significativi
  oltre la separazione.
- Maiuscole/minuscole: i mnemonici e i registri del profilo minimo sono
  **minuscoli** come nel canone (`movz`, `svc`, `x0`, `x16`). Forma diversa =
  errore `TALE-E-ASM-0002` (nessuna normalizzazione case-fold).

### 2.2 Token

| Classe | Forma | Esempi ammessi nel profilo exit42 |
| --- | --- | --- |
| `MNEMONICO` | `[a-z]+` | `movz`, `svc` (anche `movk`, `ret` se presenti nel testo) |
| `REGISTRO` | `x` seguito da cifre decimali (`x0`…`x30`; niente zeri iniziali tipo `x07`) | `x0`, `x16`, `x30` |
| `IMMEDIATO` | `#` + intero | `#42`, `#1`, `#0x80` |
| `VIRGOLA` | `,` | |
| `LSL` | letterale `lsl` | solo dopo immediato in forme `movz`/`movk` estese |
| `HASH_SHIFT` | `#` + intero in `{0,16,32,48}` | dopo `lsl` |

Interi in `IMMEDIATO` / `HASH_SHIFT`:

- decimale: `[0-9]+`;
- esadecimale: `0x` / `0X` + `[0-9a-fA-F]+` (prefisso ammessi entrambi; cifre hex
  case-insensitive **solo** dopo `0x`).

Valore numerico: intero senza segno in `0 … 65535` per campi `imm16`; fuori
intervallo → `TALE-E-A64-0003` al passo 3 (il lexer può accettare il lessema e
lasciare il vincolo all’encode).

### 2.3 Algoritmo di scansione (per file)

1. `i ← 0`; lista token vuota; `riga ← 1`; `colonna ← 1`.
2. Finché `i < lunghezza`:
   - se byte = `\n`: avanza; `riga++`; `colonna ← 1`; continua;
   - se byte = `\r`: salta; continua;
   - se spazio/tab: salta; continua;
   - se `;`: salta fino a `\n` o EOF; continua;
   - se `,`: emetti `VIRGOLA`; avanza;
   - se `#`: leggi intero (dec/hex); emetti `IMMEDIATO` o, se il contesto del
     passo 2 richiederà shift, il lessema resta `IMMEDIATO` (il parser
     distingue);
   - se lettera `a`–`z`: leggi `[a-z0-9]*`; se combacia con `x`+cifre →
     `REGISTRO`; se è `lsl` → `LSL`; altrimenti `MNEMONICO`;
   - altrimenti: `TALE-E-ASM-0001` (carattere illegale) con `(riga, colonna)`.
3. EOF → fine lista token (nessun token speciale EOF obbligatorio).

Il lexer **non** interpreta etichette, direttive (`.section`, `.global`, …) né
alias `mov`. Nel profilo minimo exit42 tali forme sono errore
`TALE-E-ASM-0003`.

---

## 3. Passo 2 — Analizzatore (istruzioni lineari)

### 3.1 Grammatica ammessa (LL(1) sul flusso token)

Forme del profilo assemblatore minimo allineate a PNT-0003 §5.6, ristrette al
catalogo v1:

```text
istruzione ::=
    movz REGISTRO VIRGOLA IMMEDIATO
  | movz REGISTRO VIRGOLA IMMEDIATO VIRGOLA LSL IMMEDIATO
  | movk REGISTRO VIRGOLA IMMEDIATO
  | movk REGISTRO VIRGOLA IMMEDIATO VIRGOLA LSL IMMEDIATO
  | svc IMMEDIATO
  | ret
  | ret REGISTRO
```

Dopo ogni istruzione: fine riga logica = nessun token residuo sulla stessa
«riga sorgente» obbligatorio; il parser consuma istruzioni in sequenza finché
i token non sono esauriti. Token residui non abbassabili → `TALE-E-ASM-0004`.

### 3.2 Semantica del profilo exit42 (congelata)

Per soddisfare il golden `exit42.talo.bin`, il testo normativo produce **esattamente**
tre istruzioni, in quest’ordine:

| # | Forma canonica | Campi |
| ---: | --- | --- |
| 0 | `movz x0, #42` | `Rd=0`, `imm16=42`, `hw=0` |
| 1 | `movz x16, #1` | `Rd=16`, `imm16=1`, `hw=0` |
| 2 | `svc #0x80` | `imm16=0x80` |

Regole aggiuntive del profilo minimo bootstrap (finché Seed non amplia):

1. Nessuna etichetta: il simbolo `_inizio` è **iniettato dal writer** (passo 4),
   non letto dal testo.
2. Vietato `mov` come alias (PNT-0003 §11.3).
3. `lsl #k` assente ⇒ `hw = 0`; se presente, `k ∈ {0,16,32,48}` mappa a
   `hw = k/16`.
4. Registro: solo forma `Xn` (`n` intero 0..30); `xzr`/`sp`/`w*` non ammessi in
   questo profilo → `TALE-E-A64-0002`.
5. Lista istruzioni vuota → `TALE-E-ASM-0005`.

Uscita del passo 2: elenco ordinato di record  
`{ id_forma, campi: mappa nome → intero }` con `id_forma` ∈ catalogo
(`MOVZ_64`, `MOVK_64`, `SVC`, `RET_Xn`).

Per `ret` senza operando: `id_forma = RET_Xn`, `Xn = 30`.

---

## 4. Passo 3 — Encode da catalogo

### 4.1 Fonte

Per ogni record, carica la forma con `id` corrispondente da
`catalogo-a64-minimo.yml` (`versione_catalogo: 1`).

Campi catalogo usati: `mask`, `value`, elenco `campi` (`nome`, `lsb`,
`larghezza`, eventuali `valori`).

### 4.2 Algoritmo `encode(forma, campi) → Word32`

1. `w ← value` (32 bit).
2. Per ogni descrittore di campo `c` in ordine di dichiarazione nel catalogo:
   - sia `v = campi[c.nome]`;
   - se `v` assente → `TALE-E-A64-0002`;
   - se `c.valori` è definito e `v ∉ c.valori` → `TALE-E-A64-0002`;
   - se `v < 0` oppure `v ≥ 2^c.larghezza` → `TALE-E-A64-0003`;
   - `w ← w | ((v & ((1 << c.larghezza) - 1)) << c.lsb)`.
3. Verifica difensiva: `(w & mask) == (value & mask)`; altrimenti
   `TALE-E-A64-0004`.
4. Restituisci `w` come intero senza segno 32 bit.

Forma chiusa equivalente (documentale) per le tre istruzioni exit42:

| id | Formula |
| --- | --- |
| `MOVZ_64` | `0xD2800000 \| (hw << 21) \| (imm16 << 5) \| Rd` |
| `SVC` | `0xD4000001 \| (imm16 << 5)` |

### 4.3 Serializzazione del payload `CODICE`

1. Sia `W = [w0, w1, …, wₙ₋₁]` l’elenco di word nell’ordine del passo 2.
2. Payload = concatenazione, per ciascuna `wi`, dei **4 byte little-endian**
   (byte meno significativo primo).
3. Vincolo: `4 × n` multiplo di 4 (sempre); per exit42: `n = 3`, payload =
   `40 05 80 D2 30 00 80 D2 01 10 00 D4` (12 byte), identico a
   `exit42.codice.bin`.

Round-trip obbligatorio sul sottoinsieme (PNT-0003 §6.1): per ogni word emessa,
`encode(decode(w)) = w` secondo le maschere del catalogo. Questa specifica non
implementa il decode; lo richiede come proprietà dell’implementazione futura.

---

## 5. Passo 4 — Writer TALO v1

Layout secondo PNT-0002 §5.3–§5.8. Parametri **congelati** per il golden exit42
(nessuna rilocazione; tre sezioni).

### 5.1 Contenuto logico

| Sezione | `tipo` | `flag` | `allineamento` | Payload |
| --- | ---: | ---: | ---: | --- |
| `CODICE` | 1 | `3` (`ESEGUIBILE\|SOLETTURA`) | 4 | 12 byte del passo 3 |
| `SIMBOLI` | 2 | `2` (`SOLETTURA`) | 8 | 1 record (24 byte) |
| `STRINGHE` | 4 | `2` (`SOLETTURA`) | 1 | 9 byte (vedi sotto) |

Ordine descrittori: per `tipo` crescente → `CODICE`, `SIMBOLI`, `STRINGHE`
(`conteggio_sezioni = 3`). Sezione `RILOCAZIONI` assente.

### 5.2 Tabella stringhe (deterministica)

1. Byte `0x00` (stringa vuota all’offset 0).
2. Nome `_inizio` in UTF-8 (`5F 69 6E 69 7A 69 6F`) seguito da `0x00`.
3. Payload complessivo: `00 5F 69 6E 69 7A 69 6F 00` (dimensione 9).
4. `indice_nome` di `_inizio` = **1**.

(Ordine lessicografico PNT-0002 §5.8: vuota, poi `_inizio` — unico nome.)

### 5.3 Record simbolo `_inizio`

Un solo record, campi little-endian:

| Campo | Valore |
| --- | ---: |
| `indice_nome` | 1 |
| `sezione` | 0 (indice 0-based di `CODICE` in TabellaSezioni) |
| `valore` | 0 (offset nel payload `CODICE`) |
| `legame` | 2 (globale) |
| `tipo_simbolo` | 1 (funzione/codice) |

### 5.4 Calcolo offset payload

1. `base ← 32 + 32 × conteggio_sezioni` (= 128 per tre sezioni).
2. Per ciascuna sezione nell’ordine dei descrittori, in sequenza:
   - vincolo offset (PNT-0002 §5.3.2): `offset` multiplo di
     `max(8, allineamento)` rispetto all’inizio file; il campo
     `allineamento` nel descrittore resta quello della tabella §5.1;
   - `offset ←` minimo intero `≥ cursore` che soddisfa il vincolo;
   - padding tra fine payload precedente e `offset`: byte `0x00`;
   - scrivi payload; `cursore ← offset + dimensione`.
3. Valori risultanti per exit42 (vincolanti):

| Sezione | `offset` | `dimensione` | Padding prima |
| --- | ---: | ---: | --- |
| `CODICE` | `0x80` (128) | 12 | 0 (base già allineata) |
| `SIMBOLI` | `0x90` (144) | 24 | 4 byte `00` dopo i 12 di codice |
| `STRINGHE` | `0xA8` (168) | 9 | 0 |

`dimensione_file` = 168 + 9 = **177** (`0xB1`).

### 5.5 IntestazioneTALO (32 byte)

| Campo | Valore |
| --- | --- |
| `magia` | `54 41 4C 4F` |
| `versione_formato` | 1 |
| `architettura` | 1 (AArch64) |
| `ordine_byte` | 1 (little-endian) |
| `conteggio_sezioni` | 3 |
| `riservato` | 0 |
| `dimensione_file` | 177 |
| `impronta` | calcolata sotto |

### 5.6 Impronta CRC-32

1. Serializza l’intero file con i 8 byte `impronta` (offset 24..31) azzerati.
2. `crc ← CRC-32/ISO-HDLC` su tutti i `dimensione_file` byte (polinomio
   `0xEDB88320`, valore iniziale `0xFFFFFFFF`, xor finale `0xFFFFFFFF` —
   equivalente a `zlib.crc32` su quella immagine).
3. Scrivi `crc` come intero a 32 bit little-endian negli offset 24..27; byte
   28..31 = `0` (zero-estensione a 64 bit).
4. Per exit42: `impronta = 0x00000000891900BB`.

### 5.7 Ordine di scrittura (algoritmo)

1. Alloca buffer di `dimensione_file` byte a `0x00`.
2. Scrivi i tre descrittori a offset 32, 64, 96 con i campi §5.1 e offset/dimensioni §5.4.
3. Scrivi payload `CODICE`, `SIMBOLI`, `STRINGHE` agli offset calcolati.
4. Scrivi intestazione (impronta ancora zero).
5. Calcola e patcha `impronta`.
6. Restituisci il buffer: deve coincidere con `exit42.talo.bin`.

---

## 6. Diagnosi (elenco minimo)

| Codice | Condizione |
| --- | --- |
| `TALE-E-ASM-0001` | carattere / lessema illegale |
| `TALE-E-ASM-0002` | maiuscole o sinonimo non canonico |
| `TALE-E-ASM-0003` | direttiva, etichetta o costrutto fuori profilo |
| `TALE-E-ASM-0004` | sintassi istruzione non LL(1) |
| `TALE-E-ASM-0005` | nessuna istruzione |
| `TALE-E-A64-0001` | forma assente dal catalogo |
| `TALE-E-A64-0002` | campo/registro fuori vincoli |
| `TALE-E-A64-0003` | immediato non rappresentabile |
| `TALE-E-A64-0004` | fallimento verifica mask/value o round-trip |
| `TALE-E-TALO-0003` | overflow offset/dimensioni in scrittura |
| `TALE-E-TALO-0004` | (lettori) impronta non corrispondente — usato in verifica |

In caso di errore: nessun file parziale «quasi valido»; uscita fallita senza
artefatto di default.

---

## 7. Fuori ambito

- Collegamento Mach-O / firma (SPEC-collegatore, PNT-0004).
- Implementazione in C/Zig/Rust/Python di `taleas` (vietata da PNT-0005).
- Estensione del catalogo oltre `versione_catalogo: 1`.
- Multi-simbolo, rilocazioni, più sezioni `CODICE`.

---

## 8. Tracciabilità golden

| Artefatto | Ruolo |
| --- | --- |
| `docs/normativa/vettori/exit42.a64.txt` | ingresso testuale |
| `docs/normativa/vettori/exit42.codice.bin` | solo payload `CODICE` (12 B) |
| `docs/normativa/vettori/exit42.talo.bin` | **oracolo byte-identico** di questa SPEC |
| `docs/normativa/vettori/catalogo-a64-minimo.yml` | encode |

Oltre il profilo exit42 (Slice 3): in `src/seed/taleas.seed` sono presenti
`EncodeMovk64` / `EncodeRet` e prove host `make prova-taleas-catalogo` sui
vettori catalogo `MOVZ-P3`, `MOVK-P1`/`P2`, `RET-P1`. Non estendono ancora il
writer TALO oltre i 177 byte del canone 42.

Copia di lavoro sotto `src/bootstrap/*.hex` / `exit42.a64.txt`: allineata al
canone; in divergenza vincono i file in `docs/normativa/vettori/`.
