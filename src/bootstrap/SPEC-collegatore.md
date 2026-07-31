# SPEC — Collegatore minimo (TALO → Mach-O)

Specifica **algoritmica** del collegatore minimo per il traguardo exit 42.
Questa specifica è documentazione di bootstrap (PNT-0005): **non** è
implementazione di `taleld`. Nessun codice strumento ospite appartiene a
questo file.

**Stato:** bozza operativa allineata a normativa Accettata.
**Versione specifica:** 1 (caso unico: un modulo TALO v1 → Mach-O pre-firma).

## 1. Riferimenti normativi

| Fonte | Ruolo |
| --- | --- |
| [PNT-0002](../../docs/normativa/proposte/PNT-0002-talo-minimo.md) | Validazione ingresso TALO v1 |
| [PNT-0003](../../docs/normativa/proposte/PNT-0003-aarch64-minimo.md) | Payload `CODICE` AArch64 |
| [PNT-0004](../../docs/normativa/proposte/PNT-0004-mach-o-minimo.md) | Doveri collegatore, layout, `LC_MAIN`, firma |
| [PNT-0005](../../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) | Strumenti in TALE; vietata reimplementazione ospite |
| [exit42.macho.mappa.md](../../docs/normativa/vettori/exit42.macho.mappa.md) | Mappa di riferimento Mach-O |
| [exit42.talo.hex](../../docs/normativa/vettori/exit42.talo.hex) | Golden TALO in ingresso |
| Oracolo `strumenti/macho42-ref.py` | Solo ispezione/confronto; **non** è `taleld` |

Canone binario: in caso di divergenza tra questa SPEC e i file sotto
`docs/normativa/vettori/`, vincono i vettori (e le PNT Accettate).

## 2. Obiettivo e prodotti

```text
TALO v1 valido (con _inizio)
  → Mach-O 64-bit MH_EXECUTE pre-firma (deterministico)
  → [stadio separato] firma ad hoc
  → esecuzione → stato di uscita 42
```

| Artefatto | Deterministico? | Normativa |
| --- | --- | --- |
| Mach-O **pre-firma** | Sì (byte-identico a parità di ingresso) | PNT-0004 §5.9 |
| Mach-O **post-firma** | Non richiesto come golden normativo | PNT-0004 §5.8, §11.3 |

Questa SPEC definisce i passi 1–N fino all’emissione pre-firma. La firma è
**stadio successivo**, non parte del collegamento.

## 3. Ambito e fuori ambito

**In ambito (v1 traguardo 42):**

- Un solo file TALO v1 in ingresso.
- Un solo simbolo di ingresso globale: `_inizio`.
- Nessuna rilocazione (sezione `RILOCAZIONI` assente o vuota ammessa).
- Layout Mach-O minimo documentato sotto (§6), allineato alla mappa.

**Fuori ambito:**

- Multi-modulo, archivi, dylib, fat/universal.
- `LC_UNIXTHREAD` (PNT-0004: percorso primario = `LC_MAIN`).
- Implementazione in C/Zig/Rust/Python di `taleld` (PNT-0005).
- Notarizzazione, hardened runtime, Gatekeeper di produzione.

## 4. Convenzioni

1. Multi-byte: **little-endian**.
2. Padding file: byte `0x00`.
3. Diagnosi: codici `TALE-E-MACHO-*` (PNT-0004 §5.11) e, in lettura TALO,
   `TALE-E-TALO-*` (PNT-0002 §5.10).
4. Terminologia ufficiale: **collegatore**, **oggetto TALO**, **eseguibile
   Mach-O**, simbolo **`_inizio`**. Non usare sinonimi non normati.

## 5. Algoritmo — passi numerati

### Passo 0 — Ingressi

| Parametro | Valore normativo iniziale |
| --- | --- |
| `ingresso_talo` | File TALO v1 (es. golden `exit42.talo.bin`) |
| `uscita_macho_prefirma` | Percorso file Mach-O da scrivere |
| Opzioni | Nessuna variante di layout in v1 |

Rifiutare più di un ingresso oggetto in questa versione.

---

### Passo 1 — Lettura e validazione TALO (PNT-0002)

1. Leggere l’intero file in un buffer `B` di lunghezza `N`.
2. Se `N < 32`: errore `TALE-E-TALO-0003` / `TALE-E-MACHO-0001`.
3. Verificare intestazione (32 byte):

   | Campo | Atteso |
   | --- | --- |
   | `magia` | `54 41 4C 4F` (`TALO`) |
   | `versione_formato` | `1` |
   | `architettura` | `1` (AArch64) |
   | `ordine_byte` | `1` (little-endian) |
   | `conteggio_sezioni` | ≥ 1 |
   | `riservato` (offset 12) | `0` |
   | `dimensione_file` | uguale a `N` |

4. Verificare `impronta` (CRC-32/ISO-HDLC come PNT-0002 §5.3.1).
5. Leggere `conteggio_sezioni` descrittori da 32 byte; validare offset,
   dimensioni, non-sovrapposizione, allineamenti, `riservato = 0`, ordine
   per `tipo` crescente (PNT-0002 §5.3.2).
6. Esigere **esattamente una** sezione `CODICE` (tipo 1) con flag
   `ESEGUIBILE` impostato; dimensione multipla di 4; allineamento ≥ 4.
7. Sezioni ammesse oltre `CODICE`: `SIMBOLI` (2), `STRINGHE` (4);
   al più una per tipo. `RILOCAZIONI` (3): assente oppure dimensione 0
   (nessuna rilocazione da applicare nel traguardo 42).
8. Qualsiasi violazione → rifiuto con `TALE-E-MACHO-0001` (e codice TALO
   più specifico se disponibile). Non procedere.

**Criterio golden:** il buffer validato deve essere byte-identico a
`docs/normativa/vettori/exit42.talo.bin` quando l’ingresso è il vettore
di riferimento.

---

### Passo 2 — Coerenza payload `CODICE` (PNT-0003)

1. Estrarre il payload della sezione `CODICE` → `P`.
2. Se `len(P) % 4 ≠ 0`: `TALE-E-MACHO-0001`.
3. Per il traguardo 42, `P` deve essere **esattamente** i 12 byte:

   ```text
   40 05 80 D2   movz X0, #42
   30 00 80 D2   movz X16, #1
   01 10 00 D4   svc #0x80
   ```

   (identici a `exit42.codice.bin` e alla mappa Mach-O).
4. **Profilo F2 host** (`taleld.seed`, Onda F2b-5): oltre al canone sopra,
   è ammesso lo stesso schema con `movz X0, #N` per **N∈0…255** (PNT-0016),
   purché l’impronta TALO CRC-32 sia valida. Il **criterio golden** del
   traguardo 42 resta byte-identico a `exit42.talo.bin` /
   `exit42.macho.pre.bin`. Il golden `taleld.seedbc` C2 resta profilo exit42.
5. Decodifica istruzione-per-istruzione: opzionale in v1; se eseguita,
   deve confermare le tre forme del catalogo minimo.

---

### Passo 3 — Risoluzione simbolo `_inizio` (PNT-0004 §5.7)

1. Se manca `SIMBOLI` o `STRINGHE`: `TALE-E-MACHO-0002`.
2. Percorrere la tabella simboli (record 24 byte, PNT-0002 §5.6).
3. Per ogni simbolo, risolvere il nome via `indice_nome` in `STRINGHE`
   (UTF-8 terminato da `0x00`).
4. Cercare **esattamente un** simbolo tale che:

   | Campo | Valore |
   | --- | --- |
   | Nome | `_inizio` |
   | `legame` | `2` (globale) |
   | `tipo_simbolo` | `1` (funzione/codice) |
   | `sezione` | indice della sezione `CODICE` |
   | `valore` | `0` (inizio del payload) per il golden |

5. Zero occorrenze, più di una, o legame/tipo/sezione incoerenti →
   `TALE-E-MACHO-0002`.
6. Simboli esterni non definiti (`legame = 3`): non ammessi nel traguardo 42.
7. Rilocazioni: se presenti e `dimensione > 0` → `TALE-E-MACHO-0003`
   (tipi non applicati in v1 oltre l’assenza).

**Nota:** in Mach-O minimo non si esporta tabella simboli dinamica
(preferenza PNT-0004 §5.7); `_inizio` serve solo a selezionare l’entrypoint
logico (= inizio di `P`).

---

### Passo 4 — Costanti di layout (allineate alla mappa)

Valori **normativi iniziali** (PNT-0004 §11.4 + mappa):

| Costante | Valore | Note |
| --- | --- | --- |
| `MH_MAGIC_64` | `0xFEEDFACF` | |
| `CPU_TYPE_ARM64` | `0x0100000C` | |
| `CPU_SUBTYPE_ARM64_ALL` | `0` | |
| `MH_EXECUTE` | `0x2` | |
| `PAGE_SIZE` | `0x4000` | 16 KiB |
| `PAGEZERO_VMSIZE` | `0x100000000` | 4 GiB virtuali |
| `TEXT_VMADDR` | `0x100000000` | subito dopo PAGEZERO |
| `TEXT_FILEOFF` | `0x1000` | offset fisso `__text` (margine codesign) |
| `LINKEDIT_MIN` | `0x1000` | area riservata post-`__TEXT` |
| Flags header | `MH_NOUNDEFS \| MH_DYLDLINK \| MH_TWOLEVEL \| MH_PIE` | insieme minimo verificato sull’oracolo |

Padding tra fine load command e `TEXT_FILEOFF`: `0x00`.
`header (32) + sizeofcmds` deve essere **strettamente minore** di
`TEXT_FILEOFF`, altrimenti `TALE-E-MACHO-0004`.

---

### Passo 5 — Costruzione load command (ordine fisso)

Ordine **deterministico** dei comandi (ncmds = 11), coerente con
l’oracolo di riferimento e sufficiente al caricatore macOS Apple Silicon
di sviluppo:

1. `LC_SEGMENT_64` `__PAGEZERO` — `vmaddr=0`, `vmsize=PAGEZERO_VMSIZE`,
   `fileoff=0`, `filesize=0`, prot 0, `nsects=0`.
2. `LC_SEGMENT_64` `__TEXT` — `vmaddr=TEXT_VMADDR`, `vmsize=PAGE_SIZE`,
   `fileoff=0`, `filesize=PAGE_SIZE`, prot `r-x` (5), una sezione
   `__text`:
   - `addr = TEXT_VMADDR + TEXT_FILEOFF`
   - `size = len(P)` (12)
   - `offset = TEXT_FILEOFF` (`0x1000`)
   - `align = 2` (2² = 4)
   - flag sezione: `S_ATTR_PURE_INSTRUCTIONS | S_ATTR_SOME_INSTRUCTIONS`
3. `LC_SEGMENT_64` `__LINKEDIT` — subito dopo `__TEXT` in VA e in file
   (`fileoff = PAGE_SIZE`), `filesize ≥ LINKEDIT_MIN`, prot `r--`,
   contenuto iniziale: string table minima (`\0` + padding a 8) azzerata
   al resto della dimensione.
4. `LC_DYLD_INFO_ONLY` — tutti gli offset/size a 0.
5. `LC_SYMTAB` — `nsyms=0`; `symoff`/`stroff` puntano nella zona
   `__LINKEDIT` (string table vuota allineata).
6. `LC_DYSYMTAB` — campi a 0.
7. `LC_LOAD_DYLINKER` — percorso `/usr/lib/dyld` (NUL-terminato,
   `cmdsize` allineato a 8).
8. `LC_UUID` — UUID fisso deterministico
   `54 41 4C 45 00 00 00 00 00 00 00 00 00 00 00 42` («TALE»…`42`).
9. `LC_BUILD_VERSION` — piattaforma macOS; minos/sdk come nell’oracolo
   di riferimento (13.0 / 14.0 in codifica Apple), `ntools=0`.
10. `LC_SOURCE_VERSION` — `0`.
11. `LC_MAIN` — `entryoff = TEXT_FILEOFF`, `stacksize = 0`.

**Non** pre-inserire `LC_CODE_SIGNATURE` nel binario pre-firma: lo stadio
firma (Passo 8) lo aggiunge; il margine a `0x1000` evita la sovrascrittura
del payload (vedi mappa).

Calcolare `sizeofcmds =` somma delle dimensioni dei 11 comandi.
Scrivere `mach_header_64` con `ncmds`, `sizeofcmds`, flags di Passo 4,
`reserved = 0`.

---

### Passo 6 — Assemblaggio pagina `__TEXT` e file

1. Allocare `text_page` di `PAGE_SIZE` byte, tutti `0x00`.
2. Copiare all’inizio: `mach_header_64 || load_commands`.
3. Copiare `P` a offset `TEXT_FILEOFF`.
4. Se `TEXT_FILEOFF + len(P) > PAGE_SIZE`: `TALE-E-MACHO-0004`.
5. Concatenare il contenuto `__LINKEDIT` (Passo 5.3) → binario completo
   `M`.
6. Impostare bit di esecuzione sul file di uscita (permessi host).

**Criterio di conformità layout (mappa):**

| Elemento | Valore |
| --- | --- |
| `magic` | `MH_MAGIC_64` |
| `cputype` | `CPU_TYPE_ARM64` |
| `filetype` | `MH_EXECUTE` |
| `__PAGEZERO` vmsize | `0x100000000` |
| Page size | `0x4000` |
| `__text` fileoff | `0x1000` |
| `LC_MAIN.entryoff` | punta al primo byte di `__text` (= `0x1000`) |
| Payload `__text` | 12 byte PNT-0003 §5.5 |

---

### Passo 7 — Verifica post-emissione (pre-firma)

Senza eseguire il binario:

1. Rileggere `M`; confermare magia, `filetype`, architettura.
2. Trovare `LC_MAIN` e verificare `entryoff == TEXT_FILEOFF`.
3. Verificare che i 12 byte a `TEXT_FILEOFF` siano identici a `P`.
4. Verificare presenza e dimensioni di `__PAGEZERO` / `__TEXT`.
5. Fallimento → `TALE-E-MACHO-0005`; non pubblicare l’artefatto.

**Determinismo:** due esecuzioni dello stesso collegatore sulla stessa
versione di SPEC e sullo stesso TALO → `M` byte-identico.

Confronto consentito con l’uscita di
`strumenti/macho42-ref.py --no-sign` (oracolo, non prodotto).

---

### Passo 8 — Firma ad hoc (stadio **separato**)

Norma PNT-0004 §5.8 e §11.3:

1. Il collegamento termina al Passo 7. L’artefatto normativo
   deterministico è il Mach-O **pre-firma**.
2. Su Apple Silicon, l’esecuzione tipicamente richiede firma. Lo stadio
   di sviluppo ammesso:

   ```text
   codesign -s - --force <eseguibile>
   ```

   (o equivalente futuro interno alla catena TALE — PNT firmatario).
3. Vietato usare `codesign` / `as` / `ld` / `clang` per assemblare o
   collegare. Solo firma.
4. Fallimento firma quando richiesta dall’host → `TALE-E-MACHO-0006`.
5. Il file post-firma **non** è il golden di determinismo; evidenza di
   build distinta dalla mappa pre-firma.

## 6. Diagramma di flusso

```text
[TALO] → valida intestazione/sezioni/impronta
       → verifica CODICE (12 byte exit42)
       → risolvi _inizio (unico, globale, funzione)
       → emetti header + LC (PAGEZERO, TEXT, LINKEDIT, …, LC_MAIN)
       → scrivi __text @ 0x1000
       → verifica post-emissione
       → [FINE collegamento = pre-firma]
              ↓ stadio separato
         codesign ad hoc → esecuzione → exit 42
```

## 7. Criteri di accettazione (senza test e2e in questa slice)

Una implementazione futura (macchina → Seed → TALE) è conforme a questa
SPEC v1 se:

1. Rifiuta TALO malformati con diagnosi strutturali.
2. Accetta il golden `exit42.talo.bin` e produce Mach-O pre-firma il cui
   `__text` e `LC_MAIN.entryoff` rispettano la mappa.
3. Non invoca assemblatori/collegatori esterni.
4. Tratta la firma come stadio separato.
5. A parità di ingresso, output pre-firma riproducibile.

Verifiche host già disponibili (oracolo, non questa SPEC):

```bash
make exit42-ref          # oracolo + firma + exit 42
make verifica-vettori    # coerenza golden TALO / A64 / payload
```

## 8. Evoluzione

- Multi-modulo, rilocazioni, `LC_SYMTAB` ricco → PNT successive.
- Firmatario interno TALE → PNT dedicata; aggiornare Passo 8.
- Qualsiasi cambio ai valori di Passo 4/5 che rompa l’oracolo richiede
  aggiornamento congiunto di mappa, vettori pre-firma e questa SPEC.
