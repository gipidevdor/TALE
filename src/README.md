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
| Runtime Onda C (doc) | [`bootstrap/onda-c/`](bootstrap/onda-c/) — oracolo interprete Seed (PNT-0010) |
| Sorgenti Seed | [`seed/`](seed/LEGGIMI.md) — `taleas.seed` / `taleld.seed` (lessico PNT-0006) |
| Golden canone | [`docs/normativa/vettori/`](../docs/normativa/vettori/LEGGIMI.md) |
| TALE-Seed (norma) | [PNT-0006](../docs/normativa/proposte/PNT-0006-tale-seed.md) Accettata |
| Strumenti in TALE | [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) Accettata |

**Onda B:** prodotto algoritmico in Seed + nuclei writer macchina.
**Onda C (PNT-0010):** `make verifica-onda-c` esegue i `.seed` tramite oracolo
host (`strumenti/seed-interprete.py`); non attivare `.github/TOOLCHAIN_READY`
finché il prodotto ufficiale non è la catena TALE (l’oracolo non basta).
