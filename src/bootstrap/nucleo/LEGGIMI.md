# Nucleo macchina pre-Seed

Superficie ristretta di [PNT-0006](../../../docs/normativa/proposte/PNT-0006-tale-seed.md)
§5.3: **encode** (sottoinsieme exit42), **writer TALO**, **writer Mach-O**,
**seed-vm** (Onda C / PNT-0007 — Mach-O che carica seedbc), più **seed-lower-***
(Onda E2 — emissione flattened seedbc, SPEC-seed-lower §5).

**Non** sono `taleas` / `taleld` in TALE. Layout Mach-O allineato a
[`exit42.macho.mappa.md`](../../../docs/normativa/vettori/exit42.macho.mappa.md)
(oracolo solo come riferimento di layout).

## Contenuto

| File | Ruolo |
| --- | --- |
| [encode-exit42.md](encode-exit42.md) / [encode-exit42.words.hex](encode-exit42.words.hex) | Encode documentale delle 3 word exit42 |
| [writer-talo.a64.txt](writer-talo.a64.txt) | Sorgente A64 del writer TALO |
| [writer-talo.words.hex](writer-talo.words.hex) | 17 word codice (LE) |
| [writer-talo.macho.pre.bin](writer-talo.macho.pre.bin) / [.hex](writer-talo.macho.pre.hex) | Mach-O arm64 pre-firma del writer |
| [writer-macho.a64.txt](writer-macho.a64.txt) | Sorgente A64 del writer Mach-O pre |
| [writer-macho.words.hex](writer-macho.words.hex) | Word codice writer Mach-O |
| [writer-macho.macho.pre.bin](writer-macho.macho.pre.bin) / [.hex](writer-macho.macho.pre.hex) | Mach-O arm64 pre-firma del writer Mach-O |
| [seed-vm.macho.pre.bin](seed-vm.macho.pre.bin) / [.hex](seed-vm.macho.pre.hex) | Mach-O arm64 pre-firma VM seedbc (C3b) |
| [seed-lower-taleas.*](seed-lower-taleas.a64.txt) | Lower hex E2 taleas (intermedio / deprecato path primario) |
| [seed-lower-taleld.*](seed-lower-taleld.a64.txt) | Lower hex E2 taleld (intermedio; resta finché abbassa non emette taleld) |

## Writer TALO — prova locale (Apple Silicon)

Payload incorporato = canone
[`exit42.talo.bin`](../../../docs/normativa/vettori/exit42.talo.bin) (177 byte).
Path di output fisso: `/tmp/tale-writer-talo.out`.

```bash
cp src/bootstrap/nucleo/writer-talo.macho.pre.bin /tmp/writer-talo-run
chmod +x /tmp/writer-talo-run
codesign -s - --force /tmp/writer-talo-run
rm -f /tmp/tale-writer-talo.out
/tmp/writer-talo-run          # exit 0
cmp /tmp/tale-writer-talo.out docs/normativa/vettori/exit42.talo.bin
```

Il `.macho.pre.bin` in tree resta **pre-firma**; la firma ad hoc è stadio
separato (come PNT-0004 / mappa exit42).

## Writer Mach-O — prova locale (Apple Silicon)

Payload incorporato = canone
[`exit42.macho.pre.bin`](../../../docs/normativa/vettori/exit42.macho.pre.bin)
(20480 byte). Path di output fisso: `/tmp/tale-b5-exit42.macho.pre.bin`.

```bash
cp src/bootstrap/nucleo/writer-macho.macho.pre.bin /tmp/writer-macho-run
chmod +x /tmp/writer-macho-run
codesign -s - --force /tmp/writer-macho-run
rm -f /tmp/tale-b5-exit42.macho.pre.bin
/tmp/writer-macho-run          # exit 0
cmp /tmp/tale-b5-exit42.macho.pre.bin docs/normativa/vettori/exit42.macho.pre.bin
# Opzionale: firmare ed eseguire il file *scritto* (exit42), non il writer:
cp /tmp/tale-b5-exit42.macho.pre.bin /tmp/exit42-from-writer
codesign -s - --force /tmp/exit42-from-writer
/tmp/exit42-from-writer; echo "stato=$?"   # atteso 42
```

## Seed-VM — Mach-O pre-firma (Onda C3b)

Scelta di caricamento seedbc: **path fisso** (non incorporato).

| Path | Ruolo |
| --- | --- |
| `/tmp/tale-seed-vm.seedbc` | Ingresso: file seedbc-v1 da eseguire |
| `/tmp/tale-seed-vm.out` | Uscita: buffer di `HALT` (dopo interprete) |

Layout: stesso scheletro di `exit42.macho.pre.bin` / writer-talo (20480 byte,
`__text` a `fileoff=0x1000`, `LC_MAIN.entryoff=0x1000`, UUID `TALESVM…01`).
**Non** è `taleas`/`taleld` (PNT-0005): nucleo macchina hex.

### Interprete (C3a + contenitore)

Il `__text` esegue gli opcode seedbc v1 (PNT-0007 / SPEC-seed-vm). Ingresso
`/tmp/tale-seed-vm.seedbc` → buffer HALT in `/tmp/tale-seed-vm.out` (exit 0).
Word documentate in `seed-vm.words.hex`; sorgente in `seed-vm.a64.txt`.

```bash
cp src/bootstrap/nucleo/seed-vm.macho.pre.bin /tmp/seed-vm-run
chmod +x /tmp/seed-vm-run
codesign -s - --force /tmp/seed-vm-run
cp src/seed/taleas.seedbc.bin /tmp/tale-seed-vm.seedbc
rm -f /tmp/tale-seed-vm.out
/tmp/seed-vm-run
cmp /tmp/tale-seed-vm.out docs/normativa/vettori/exit42.talo.bin
```

## Seed-lower prodotto — Mach-O pre-firma (Onda E2)

Emissione flattened SPEC-seed-lower §5 con canone incorporato
(`exit42.talo.bin` / `exit42.macho.pre.bin`). **Non** è l’oracolo
`strumenti/seed-lower.py` (resta `make verifica-seed-lower`).

| Path | Ruolo |
| --- | --- |
| `/tmp/tale-seed-lower.seedbc` | Uscita taleas ≡ `src/seed/taleas.seedbc.bin` |
| `/tmp/tale-seed-lower-taleld.seedbc` | Uscita taleld ≡ `src/seed/taleld.seedbc.bin` |

```bash
make verifica-seed-lower-prodotto   # macOS Darwin arm64
```

Guida onda: [`../onda-e/LEGGIMI.md`](../onda-e/LEGGIMI.md).

