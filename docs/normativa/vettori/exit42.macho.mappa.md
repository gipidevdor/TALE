# Mappa Mach-O di riferimento — exit 42

Oracolo: [`../../../strumenti/macho42-ref.py`](../../../strumenti/macho42-ref.py)
(non è `taleld`; PNT-0004 / PNT-0005).

## Payload `__TEXT,__text`

12 byte = PNT-0003 §5.5 = `exit42.codice.bin`:

```text
40 05 80 D2   movz X0, #42
30 00 80 D2   movz X16, #1
01 10 00 D4   svc #0x80
```

## Layout file (pre-firma, deterministico)

| Elemento | Valore di riferimento |
| --- | --- |
| `magic` | `MH_MAGIC_64` (`0xFEEDFACF`) |
| `cputype` | `CPU_TYPE_ARM64` |
| `filetype` | `MH_EXECUTE` |
| `__PAGEZERO` vmsize | `0x100000000` |
| Page size | `0x4000` (16 KiB) |
| `__text` fileoff | `0x1000` (fisso: evita overwrite da `codesign`) |
| Entry | `LC_MAIN.entryoff` → `__text` |
| Firma | ad hoc (`codesign -s -`), stadio separato |

## Verifica

```bash
make exit42-ref            # exit status 42 (oracolo macho42-ref)
make verifica-vettori      # coerenza golden TALO / A64 / payload
make prova-taleld-exit42   # Taleld Seed su TALO golden ≡ pre.bin (Binario F)
```

SHA-256 canone `exit42.macho.pre.bin` (20480 byte):

```text
46c8ec584e935aa0ffdf97e32061591bd7cab22285339e24552dbb858aaa4679
make exit42-ref          # genera+firma+run (oracolo macho42-ref)
make prova-exit42-run    # firma+run sul golden pre (Binario G; Darwin arm64)
make verifica-vettori    # coerenza golden TALO / A64 / payload
```

Procedura firma/run: [`firma-e-run-exit42.md`](firma-e-run-exit42.md).
