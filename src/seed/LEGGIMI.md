# `src/seed/` — sorgenti TALE-Seed

Sorgenti ufficiali **algoritmiche** degli strumenti della catena, in lessico
[PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) §5.2.1.
Estensione file: **`.seed`**.

Sono eseguibili via oracolo Onda C (`make verifica-onda-c`) e come prodotto
seedbc sulla Seed VM (`make seed-run-*`). Gli script Python di confronto sono
oracoli ospite; i file `.seed` sono le implementazioni ufficiali previste da
PNT-0005.

## Indice

| File | Ruolo |
| --- | --- |
| [`abbassa.seed`](abbassa.seed) | Lower Seed: profili taleas / taleld / **talec** (F2b-8) |
| [`abbassa.seedbc.*`](abbassa.seedbc.bin) | Seedbc VM `AbbassaFixture` → ≡ taleas.seedbc |
| [`abbassa-taleld.seedbc.*`](abbassa-taleld.seedbc.bin) | Seedbc VM `AbbassaFixtureTaleld` → ≡ taleld.seedbc |
| [`abbassa-talec.seedbc.*`](abbassa-talec.seedbc.bin) | Seedbc VM `AbbassaFixtureTalec` → ≡ talec.seedbc |
| [`abbassa-taleld-strutturato.seedbc.*`](abbassa-taleld-strutturato.seedbc.bin) | Seedbc VM fixture → ≡ taleld-strutturato (F2b-11) |
| [`taleas.seed`](taleas.seed) | Assemblatore Seed: profilo exit42 + encode catalogo (MOVK/RET/MOVZ-P3) |
| [`taleas.seedbc.bin`](taleas.seedbc.bin) / [`.hex`](taleas.seedbc.hex) | Abbassamento seedbc v1 di `TaleasExit42` (artefatto; non sostituisce `.seed`) |
| [`talec.seed`](talec.seed) | F2/F3a…F3km: parser LL(1) consolidato, diagnostiche, A64 e TALO |
| [`talec.seedbc.*`](talec.seedbc.bin) | Seedbc VM ingresso `TalecExit42` → A64 |
| [`talec-talo.seedbc.*`](talec-talo.seedbc.bin) | Seedbc VM ingresso `TalecTaloExit42` → TALO |
| [`talec-funzioni.seed`](talec-funzioni.seed) | PNT-0318 Bozza: backend AArch64 con `BL`/`RET`, TALO multi-simbolo e collegamento Mach-O |
| [`talec-funzioni-frontend.seed`](talec-funzioni-frontend.seed) | PNT-0318 Bozza: lessico, parser, TALE-0, nomi, tipi e diagnostica TFD1 |
| [`talec-funzioni-e2e.seedbc.*`](talec-funzioni-e2e.seedbc.bin) | VM: sorgente → TALE-0 → TALO → Mach-O pre-firma |
| [`talec-funzioni.seedbc.*`](talec-funzioni.seedbc.bin) | Seedbc VM → TALO funzioni da 274 byte |
| [`talec-funzioni-macho.seedbc.*`](talec-funzioni-macho.seedbc.bin) | Seedbc VM → Mach-O pre-firma da 20.480 byte |
| [`taleld.seed`](taleld.seed) | Collegatore Seed: CRC + CODICE N∈0…255; `TaleldExit42` (VM strutturato) |
| [`taleld.seedbc.*`](taleld.seedbc.bin) | Golden C2 flattened exit42 (regressione; invariato F2b-9) |
| [`taleld-strutturato.seedbc.*`](taleld-strutturato.seedbc.bin) | Seedbc VM `TaleldExit42` (algoritmo host; ≡ macho canone) |
| [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md) | Sezione satellite: dettaglio `taleld` |

Lessico machine-readable: [`lessico-seed-v1.yml`](../../docs/normativa/vettori/lessico-seed-v1.yml).
Verifica (non esegue Seed): `make verifica-seed`.

## `abbassa` (`abbassa.seed`)

Lower **algoritmico** in Seed (Onda E3–E5): Passo 1–3 SPEC + emit flattened
taleas ≡ `taleas.seedbc.bin`.

- **Prodotto VM:** `abbassa.seedbc.*` / `abbassa-taleld.seedbc.*` strutturati
  (PNT-0012 Accettata); `make verifica-seed-lower-prodotto` (fixture taleas+taleld).
- **Host:** `make verifica-abbassa-host` (`Abbassa(taleas)` e `Abbassa(taleld)` ≡ golden).
- **Bootstrap:** `python3 strumenti/seed-emit-strutturato.py --write`.
- Gli emettitori Python sono oracoli di bootstrap; il lower prodotto è
  `abbassa.seedbc` eseguito dalla Seed VM.

### Procedure principali

| Procedura | Ruolo |
| --- | --- |
| `Abbassa(ingresso, n)` | Pipeline completa: UTF-8 + lunghezza → seedbc flattened o `[]` |
| `Passo1Lexer` / `Passo2Parser` / `Passo3ControlloModulo` | Passi SPEC 1–3 |
| `EmettiSeedbcTaleasCanone` | Solo emit flattened dal TALO canone (177 byte) |
| `AbbassaFixture` / `ProvaPassiFixture` | Smoke host senza passare i byte di `taleas.seed` |
| `AbbassaFixtureTalec` / `EmettiSeedbcTalecCanone` | Fixture VM → ≡ `talec.seedbc` (F2b-7/8) |
| `AbbassaFixtureTaleldStrutturato` / `EmettiSeedbcTaleldStrutturatoCanone` | Fixture VM → ≡ `taleld-strutturato` (F2b-11) |

Seed v1 non espone un operatore lunghezza: il chiamante passa `n` = numero di
byte UTF-8 di `ingresso`.

### Ponte host (traccia C)

Hook di regressione:
[`strumenti/verifica-abbassa-host.py`](../../strumenti/verifica-abbassa-host.py)
— **host di sviluppo**, analogia PNT-0010 / `seed-lower.py`. **Non** è
`taleas`/`taleld`/`abbassa` prodotto né path seed-vm (slice 2). Complemento host del path VM. Emissione strutturata: PNT-0012 Accettata + `abbassa.seedbc.*`.

```text
load abbassa.seed
ingresso ← byte di src/seed/taleas.seed
uscita  ← Abbassa(ingresso, len(ingresso))
cmp uscita ≡ src/seed/taleas.seedbc.bin
```

```bash
make verifica-abbassa-host
python3 strumenti/seed-interprete.py --seed src/seed/abbassa.seed --call AbbassaFixture
python3 strumenti/seed-interprete.py --seed src/seed/abbassa.seed --call EmettiSeedbcTaleasCanone
```

### Mappa sui passi SPEC

| Passo SPEC | Procedura Seed |
| --- | --- |
| 1 Lexer | `Passo1Lexer` (rifiuta `routine` / `->`; tabella nomi `procedura`) |
| 2 Parser | `Passo2Parser` (valida tabella) |
| 3 Controllo modulo | `Passo3ControlloModulo` (univocità + `TaleasExit42`) |
| 4 Emissione flattened taleas | `EmettiSeedbcFlattenedTaleas` / `EmettiSeedbcTaleasCanone` |

## `talec` (`talec.seed`)

Il compilatore Seed attua il sottoinsieme F2 e i profili F3a…F3km accettati
(PNT-0016…0315). Un solo analizzatore gestisce da zero a tre binding e da uno
a 74 operandi, con valutazione sinistra-associativa di `più`, `meno` e `per`.
Conserva i codici diagnostici normativi per lessico, sintassi, tipo e
semantica.

| Procedura | Ruolo |
| --- | --- |
| `AnalizzaTale` | ingresso pubblico del parser consolidato |
| `Talec` / `TalecCodice` | sorgente TALE → A64 testuale / 12 byte di codice |
| `TalecTalo` | sorgente TALE → oggetto TALO v1 |
| `DiagnosticaTale` | codice diagnostico stabile oppure elenco vuoto |
| `TalecExit42` / `TalecTaloExit42` | ingressi deterministici degli artefatti VM |

Gli artefatti strutturati misurano 8.123 byte (`talec.seedbc`) e 9.028 byte
(`talec-talo.seedbc`); la fixture `abbassa-talec.seedbc` misura 32.538 byte.
Sono quindi tutti sotto il limite seedbc di 65.536 byte e vengono verificati
dalla VM senza salti condizionali.

```bash
make verifica-profili-f3-tale   # 299 canoni + 841 negativi, oracolo
make verifica-talec-seedbc      # riproducibilità degli artefatti
make verifica-seed-lower-talec  # abbassa-talec sulla Seed VM
```

### Catena funzioni candidata

PNT-0318 resta una Bozza e non modifica il canone F3. Il sorgente separato
`talec-funzioni-frontend.seed` produce la TALE-0 binaria `T0F1`, risolve nomi,
controlla tipi/arità, valuta staticamente il risultato principale e produce
diagnostiche TFD1 con posizione. `talec-funzioni.seed` consuma quella forma,
emette pila temporanea, argomenti `X0`/`X1`, `BL`/`RET`, simboli TALO dinamici e
collega il Mach-O. I valori 20 e 22 appartengono soltanto al sorgente canone.

```bash
make verifica-funzioni-tale
make prova-talec-funzioni-vm
```

Il primo comando confronta 7 TALE-0 prodotto con l'oracolo, verifica 16
diagnostiche e genera/esegue 7 Mach-O. Il secondo esegue sulla macchina Seed
il seedbc verticale unico. PNT-0318 resta comunque Bozza.

## `taleas` (questo file / `taleas.seed`)

Sorgente ufficiale di `taleas`: profilo **exit42** (TALO 177 byte) più encode
del catalogo A64 **oltre** exit42 (Slice 3). Pipeline SPEC:

```text
testo UTF-8 → Lexer → Analizzatore → Encode catalogo → Writer TALO v1
```

Uscita profilo 42 byte-identica a
[`exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin) (177 byte,
CRC-32 `0x891900BB`). **Nessun bump** dei golden C2 flattened: `TaleasExit42`
resta invariato.

### Oltre exit42 (Slice 3)

Formule `EncodeMovk64` / `EncodeRet` + verifiche catalogo
(`MOVZ-P3`, `MOVK-P1`/`P2`, `RET-P1`). Prove host:

```bash
make prova-taleas-catalogo
```

Non è ancora un assemblatore generico (lexer ancora ancorato al canone 42);
è il primo passo oltre il solo encode `movz`/`svc` del profilo exit42.

### Procedure principali

| Procedura | Ruolo |
| --- | --- |
| `Taleas(ingresso: Elenco[Byte]) -> Elenco[Byte]` | Punto d’ingresso: A64 testo → TALO, oppure `[]` se rifiuto |
| `TaleasExit42() -> Elenco[Byte]` | Convenienza: assembla il canone `exit42.a64.txt` incorporato |
| `Passo1Lexer` … `Passo4WriterTalo` | Passi SPEC 1–4 (profilo 42) |
| `EncodeMovk64` / `EncodeRet` | Encode catalogo oltre exit42 |
| `VerificaEncodeCatalogoOltreExit42` | Aggregato prove catalogo (host) |
| `TestoCanoneA64` | Byte UTF-8 del canone vettori (171 byte) |

Ingresso atteso (traguardo 42): buffer byte-identico a
`docs/normativa/vettori/exit42.a64.txt`.

### Mappa sui passi SPEC

| Passo SPEC | Procedura Seed |
| --- | --- |
| 1 Lexer A64 minimo | `Passo1Lexer`, `TokenExit42`, `TestoCanoneA64` |
| 2 Analizzatore LL(1) | `Passo2Analizzatore` |
| 3 Encode catalogo v1 | `EncodeMovz64`, `EncodeSvc`, `EncodeMovk64`, `EncodeRet`, `Passo3Encode` |
| 4 Writer TALO v1 | `Passo4WriterTalo`, descrittori, `VerificaTaloExit42` |

Profilo congelato exit42: tre istruzioni (`movz X0, #42`; `movz X16, #1`;
`svc #0x80`); simbolo `_inizio` iniettato dal writer (non letto dal testo).

### Convenzioni Seed

Lessico chiuso PNT-0006 §5.2.1; unica struttura composta `Elenco[Byte]`.

- letterale `Elenco[Byte]`: `[…]` / `[]`;
- indice: `e[i]` → `Byte`;
- `più` tra due `Elenco[Byte]`: concatenazione (`Unisci`);
- interi little-endian: `Pack16` / `Pack32`.

Impronta CRC-32 (SPEC §5.6): Seed v1 non ha operatori bit a bit; si usa il
valore normativo del golden (`0x891900BB`). Un CRC bit-a-bit completo richiederà
estensione normativa oltre il lessico congelato.

### Nota seedbc — `TaleasExit42` → 177 byte

Artefatto di abbassamento documentato (Onda C2a / PNT-0007), non prodotto
`taleas` ospite (PNT-0005). I `.seed` restano sorgente ufficiale.

| Artefatto | Ruolo |
| --- | --- |
| [`taleas.seedbc.bin`](taleas.seedbc.bin) | seedbc v1 (magia `SBCv`), little-endian |
| [`taleas.seedbc.hex`](taleas.seedbc.hex) | Stesso contenuto in hex tipografico |

**Mappa mentale (profilo exit42):** punto d’ingresso = `TaleasExit42` (come in
`taleas.seed`). Il body abbassato costruisce un `Elenco[Byte]` byte-identico a
[`exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin) (**177** byte)
tramite `elenco_vuoto` + (`push_u8` · `da_byte` · `concat`)×177, poi `halt`
(buffer di uscita = quel `Elenco`). Opcode: `seedbc-opcode.yml`; semantica:
`SPEC-seed-vm.md`; contenitore: `seedbc-v1.md`.

### Oracolo lower (Onda D) — non è prodotto

La riproducibilità `.seed` → seedbc è verificata da
[`strumenti/seed-lower.py`](../../strumenti/seed-lower.py) /
`make verifica-seed-lower` secondo
[`SPEC-seed-lower.md`](../bootstrap/SPEC-seed-lower.md).

- **Oracolo ≠ prodotto:** lo script host **non** è `taleas`/`taleld`
  (PNT-0005) e non abilita da solo `TOOLCHAIN_READY`. Onda E è chiusa: il
  lower prodotto è `abbassa` eseguito dalla Seed VM.
- Criterio: uscita **byte-identica** a `taleas.seedbc.bin` /
  `taleld.seedbc.bin` (layout flattened C2).
- Catena e2e: `.seed --(verifica-seed-lower)--> ≡ .seedbc.bin
  --(seed-run-*)--> golden / exit 42`.
- Documentazione onda: [`src/bootstrap/onda-d/LEGGIMI.md`](../bootstrap/onda-d/LEGGIMI.md).

### Riferimenti

- SPEC: `src/bootstrap/SPEC-assemblatore.md`
- Canone: `docs/normativa/vettori/exit42.a64.txt`, `exit42.talo.bin`
- Catalogo: `docs/normativa/vettori/catalogo-a64-minimo.yml`
- Collegatore Seed: [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md)
- PNT-0002, PNT-0003, PNT-0005, PNT-0006, PNT-0007
