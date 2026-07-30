# Bootstrap — nucleo macchina (pre–TALE-Seed)

Questa cartella ospita il **nucleo esadecimale documentato** del percorso
di bootstrap (PNT-0001 §35, PNT-0005 Accettata, PNT-0006 Accettata).

```text
hex / codice macchina documentato
  → assemblatore minimo (futuro, in macchina poi in Seed)
  → TALE-Seed
  → taleas / taleld in TALE
  → Mach-O exit 42
```

**Non** è una toolchain C. **Non** sostituisce `taleas`/`taleld`.

## Contenuto

| File | Ruolo |
| --- | --- |
| [exit42.a64.txt](exit42.a64.txt) | Assembly minimo (mnemonici PNT-0003) |
| [exit42.codice.hex](exit42.codice.hex) | 12 byte CODICE AArch64 |
| [exit42.talo.hex](exit42.talo.hex) | Oggetto TALO v1 golden (copia di lavoro) |
| [SPEC-assemblatore.md](SPEC-assemblatore.md) | Specifica algoritmica testo → TALO v1 |
| [SPEC-collegatore.md](SPEC-collegatore.md) | Specifica algoritmica TALO → Mach-O |

**Canone autoritativo:** [`docs/normativa/vettori/`](../../docs/normativa/vettori/LEGGIMI.md).
In caso di divergenza, vincono i file sotto `vettori/`.

## Norme

- [PNT-0005](../../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) — strumenti in TALE
- [PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) — TALE-Seed (Accettata)
- PNT-0002 / 0003 / 0004 — TALO, AArch64, Mach-O

## Prossimo passo tecnico

1. Implementare l’assemblatore minimo (macchina o Seed) secondo
   [SPEC-assemblatore.md](SPEC-assemblatore.md): legge `exit42.a64.txt` e produce
   TALO byte-identico a `docs/normativa/vettori/exit42.talo.bin`.
2. Implementare il collegatore minimo secondo
   [SPEC-collegatore.md](SPEC-collegatore.md): emette Mach-O con stato di uscita 42.
3. Riscrivere entrambi in TALE-Seed, poi in TALE.
