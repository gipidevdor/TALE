# Vettori di prova (golden)

Artefatti documentali e binari di riferimento per il traguardo «eseguibile 42»
(PNT-0001 §36, PNT-0002, PNT-0003 §5.5, PNT-0004).

| File | Contenuto |
| --- | --- |
| [exit42.a64.txt](exit42.a64.txt) | Sorgente assembly minimo (mnemonici PNT-0003) |
| [exit42.codice.hex](exit42.codice.hex) / [.bin](exit42.codice.bin) | Payload `CODICE` (12 byte LE) |
| [exit42.talo.hex](exit42.talo.hex) / [.bin](exit42.talo.bin) | Oggetto **TALO v1** con `_inizio` |
| [exit42.macho.pre.hex](exit42.macho.pre.hex) / [.bin](exit42.macho.pre.bin) | Mach-O **pre-firma** (`MH_EXECUTE`, oracolo `--no-sign`) |
| [catalogo-a64-minimo.yml](catalogo-a64-minimo.yml) | Catalogo dichiarativo AArch64 minimo |
| [exit42.macho.mappa.md](exit42.macho.mappa.md) | Layout Mach-O dell’oracolo |
| [roundtrip-a64.md](roundtrip-a64.md) | Prove documentali encode/decode A64 (Fase 1) |
| [seedbc-v1.md](seedbc-v1.md) | Formato bytecode Seed (seedbc v1: magia, LE, versionato) |
| [seedbc-opcode.yml](seedbc-opcode.yml) | Lessico opcode seedbc v1 (id → mnemonico) |
| [talo-negativi/](talo-negativi/) | Corpus negativo TALO v1 (PNT-0002 §7) |

SPEC bootstrap (algoritmi, non implementazione host):
[`../../../src/bootstrap/SPEC-assemblatore.md`](../../../src/bootstrap/SPEC-assemblatore.md),
[`../../../src/bootstrap/SPEC-collegatore.md`](../../../src/bootstrap/SPEC-collegatore.md),
[`../../../src/bootstrap/SPEC-seed-vm.md`](../../../src/bootstrap/SPEC-seed-vm.md).

Oracolo Mach-O (prova host, **non** `taleld`):
[`../../../strumenti/macho42-ref.py`](../../../strumenti/macho42-ref.py).
Vettore pre-firma riproducibile:

```bash
python3 strumenti/macho42-ref.py --no-sign \
  --out docs/normativa/vettori/exit42.macho.pre.bin
```

Verifica coerenza golden (TALO/A64 + magic/`__text`/`entryoff` sul pre-firma):
[`../../../strumenti/verifica-vettori.py`](../../../strumenti/verifica-vettori.py)
(`make verifica-vettori`).

## Prova taleas exit42 (oracolo Onda C)

Percorso documentato Binario E: sorgente A64 → `taleas.seed` via interprete
host → confronto bit-identico con `exit42.talo.bin`.

```bash
make prova-taleas-exit42
```

Dettaglio e SHA-256: [`../../../prove/taleas-exit42.md`](../../../prove/taleas-exit42.md).

**Classificazione:** oracolo Onda C (PNT-0010), **non** prodotto `taleas` in
TALE; **non** attiva `TOOLCHAIN_READY`. Per TALO+Mach-O insieme resta
`make verifica-onda-c`.

Verifica encode↔decode A64 (catalogo + exit42, PNT-0003 §7):
[`../../../strumenti/verifica-decode.py`](../../../strumenti/verifica-decode.py)
(`make verifica-decode`). Non è `taleas`.

Validatore TALO v1 (magia, layout, CRC, `_inizio`, rifiuto malformati):
[`../../../strumenti/verifica-talo.py`](../../../strumenti/verifica-talo.py)
(`make verifica-talo`) — oracolo host, **non** `taleas`/`taleld`.
