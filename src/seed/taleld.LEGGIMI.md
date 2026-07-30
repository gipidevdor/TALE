# `taleld` in TALE-Seed (exit42)

Sezione satellite del collegatore Seed. Il LEGGIMI base di `src/seed/`
appartiene a B1 (`taleas`); questo file documenta solo `taleld.seed`.

## Ruolo

Sorgente ufficiale **algoritmica** di `taleld` per il caso unico exit42,
in lessico [PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md)
§5.2.1. Implementa i passi 0–7 di
[`SPEC-collegatore.md`](../bootstrap/SPEC-collegatore.md) fino al Mach-O
**pre-firma** byte-identico a
[`exit42.macho.pre.bin`](../../docs/normativa/vettori/exit42.macho.pre.bin).

Eseguibile in Onda C via `make verifica-onda-c` (interprete host; PNT-0010).
Non è un collegatore ospite (PNT-0005): l’oracolo non è `taleld`.

## Ingresso e uscita

| Routine | Ruolo |
| --- | --- |
| `Taleld(ingresso: Elenco[Byte]) restituisce Elenco[Byte]` | Punto d’ingresso: TALO v1 → Mach-O pre-firma, oppure `[]` se rifiuto |

Ingresso atteso (traguardo 42): buffer byte-identico a
`docs/normativa/vettori/exit42.talo.bin` (177 byte).

Uscita conforme: 20480 byte = pagina `__TEXT` (16384) + `__LINKEDIT` (4096).

## Mappa sui passi SPEC

| Passo SPEC | Routine Seed |
| --- | --- |
| 1 Validazione TALO | `ValidaTalo`, `TaloCanone`, `UgualeIntervallo`, `Leggi16`/`32`/`64` |
| 2 Payload `CODICE` | controlli byte a offset 128–139; `PayloadCodice` in emissione |
| 3 Simbolo `_inizio` | `indice_nome`/`sezione`/`valore`/`legame`/`tipo_simbolo` + stringa |
| 4–6 Layout Mach-O | `IntestazioneMachO`, `ComandiCaricamento`, `EmettiMachOPrefirma` |
| 7 Verifica pre-firma | `VerificaPrefirma` (magia, `MH_EXECUTE`, `ncmds`, `__text`, `LC_MAIN`) |
| 8 Firma | **fuori ambito** (stadio separato) |

## Convenzioni Seed usate qui

Lessico chiuso PNT-0006 §5.2.1; unica struttura composta `Elenco[Byte]`.

Letture operative necessarie all’adeguatezza §5.1 (non nuove parole di lessico):

- letterale `Elenco[Byte]`: `[…]` / `[]`;
- indice: `e[i]` → `Byte`;
- `più` tra due `Elenco[Byte]`: concatenazione (`Unisci`);
- interi little-endian: `Pack32` / `Pack64` / `Leggi*`.

Impronta CRC-32 (Passo 1.4): Seed v1 non ha operatori bit a bit; la conformità
golden verifica il campo `impronta` atteso e l’identità col canone TALO
(che implica CRC corretta). Un CRC bit-a-bit completo richiederà estensione
normativa oltre il lessico congelato.

## Riferimenti

- SPEC: `src/bootstrap/SPEC-collegatore.md`
- Mappa: `docs/normativa/vettori/exit42.macho.mappa.md`
- Canone: `docs/normativa/vettori/exit42.macho.pre.bin`, `exit42.talo.bin`
- PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0006
