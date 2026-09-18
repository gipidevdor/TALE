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
| Sorgenti Seed | [`seed/`](seed/LEGGIMI.md) — `abbassa`, `talec`, `taleas`, `taleld` (lessico PNT-0006) |
| Golden canone | [`docs/normativa/vettori/`](../docs/normativa/vettori/LEGGIMI.md) |
| TALE-Seed (norma) | [PNT-0006](../docs/normativa/proposte/PNT-0006-tale-seed.md) Accettata |
| Strumenti in TALE | [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) Accettata |

**Onda B:** prodotto algoritmico in Seed + nuclei writer macchina.
**Onda C (PNT-0010):** `make verifica-onda-c` esegue i `.seed` tramite oracolo
host (`strumenti/seed-interprete.py`). **Onda E:** lower prodotto su Seed VM.
**Onda F:** `talec.seed` attua F2/F3a…F3km e la catena VM arriva a Mach-O/exit
42. Il marker `.github/TOOLCHAIN_READY` è giustificato dagli smoke VM; non
significa che il linguaggio TALE o le questioni del §50 siano completi.
