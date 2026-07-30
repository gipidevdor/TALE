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
| [firma-e-run-exit42.md](firma-e-run-exit42.md) | Stadio firma ad hoc + run exit 42 (Binario G; non `taleld`) |
| [roundtrip-a64.md](roundtrip-a64.md) | Prove documentali encode/decode A64 (Fase 1) |

SPEC bootstrap (algoritmi, non implementazione host):
[`../../../src/bootstrap/SPEC-assemblatore.md`](../../../src/bootstrap/SPEC-assemblatore.md),
[`../../../src/bootstrap/SPEC-collegatore.md`](../../../src/bootstrap/SPEC-collegatore.md).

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

Firma ad hoc + esecuzione del pre-firma (stadio separato, **non** `taleld`):
[`firma-e-run-exit42.md`](firma-e-run-exit42.md) · `make prova-exit42-run`
(solo Darwin arm64; su Linux lo script SKIP / CI con
`if: runner.os == 'macOS' && runner.arch == 'ARM64'`).
