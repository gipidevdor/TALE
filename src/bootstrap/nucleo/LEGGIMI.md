# Nucleo macchina pre-Seed

Superficie ristretta di [PNT-0006](../../../docs/normativa/proposte/PNT-0006-tale-seed.md)
§5.3: **encode** (sottoinsieme exit42), **writer TALO**, **writer Mach-O**.

**Non** sono `taleas` / `taleld`. Layout Mach-O dei writer allineato a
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
