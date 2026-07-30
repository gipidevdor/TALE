# `src/` — prodotto ufficiale TALE

Qui vivono solo:

1. **`bootstrap/`** — nucleo esadecimale / macchina documentato (pre-Seed e nuclei Onda B);
2. **`seed/`** — sorgenti **TALE-Seed** degli strumenti ufficiali (`.seed`);
3. sorgenti **TALE** degli strumenti ufficiali, quando esisteranno oltre il Seed.

**Vietato:** C, Zig, Rust, C++ come implementazione degli strumenti (PNT-0005 Accettata).

| Elemento | Dove |
| --- | --- |
| Bootstrap hex / SPEC | [`bootstrap/`](bootstrap/LEGGIMI.md) |
| Nuclei macchina (Onda B) | [`bootstrap/nucleo/`](bootstrap/nucleo/) — writer TALO/Mach-O, encode exit42 |
| Sorgenti Seed | [`seed/`](seed/LEGGIMI.md) — `taleas.seed` / `taleld.seed` (lessico PNT-0006) |
| Golden canone | [`docs/normativa/vettori/`](../docs/normativa/vettori/LEGGIMI.md) |
| TALE-Seed (norma) | [PNT-0006](../docs/normativa/proposte/PNT-0006-tale-seed.md) Accettata |
| Strumenti in TALE | [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) Accettata |

**Onda B:** prodotto algoritmico in Seed + nuclei writer macchina; non attivare `.github/TOOLCHAIN_READY` finché Seed non gira e i writer non sono `taleas`/`taleld`.
