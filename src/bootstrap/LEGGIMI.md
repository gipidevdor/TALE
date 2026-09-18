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

## Onde bootstrap

| Onda | Guida | Stato |
| --- | --- | --- |
| D (oracolo lower) | [onda-d/LEGGIMI.md](onda-d/LEGGIMI.md) | Chiusa (#10) |
| E (lower prodotto) | [onda-e/LEGGIMI.md](onda-e/LEGGIMI.md) | Chiusa (#21) |
| F (talec / Fase 6) | [onda-f/LEGGIMI.md](onda-f/LEGGIMI.md) | Aperta — F0 norma (#33) |

## Prossimo passo tecnico

1. Lower prodotto: **chiuso** (Onda E); regressione
   `make verifica-seed-lower-prodotto` / oracolo D.
2. Mantenere assemblatore e collegatore allineati a
   [SPEC-assemblatore.md](SPEC-assemblatore.md) e
   [SPEC-collegatore.md](SPEC-collegatore.md) (TALO / Mach-O byte-identici ai
   golden in `docs/normativa/vettori/`).
3. Onda F: F2b `talec` exit42 dimostrato ([onda-f/LEGGIMI.md](onda-f/LEGGIMI.md), #39).