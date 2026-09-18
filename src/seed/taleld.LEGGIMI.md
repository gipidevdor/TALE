# `taleld` in TALE-Seed (exit42 + F2b-5)

Sezione satellite del collegatore Seed. Il LEGGIMI base di `src/seed/`
appartiene a B1 (`taleas`); questo file documenta solo `taleld.seed`.

## Ruolo

Sorgente ufficiale **algoritmica** di `taleld` per il profilo uscita
`restituisce N.` (N∈0…255) allineato a PNT-0016 / F2b, in lessico
[PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) §5.2.1.
Implementa i passi 0–7 di
[`SPEC-collegatore.md`](../bootstrap/SPEC-collegatore.md) fino al Mach-O
**pre-firma**. Per N=42 l’uscita resta byte-identica a
[`exit42.macho.pre.bin`](../../docs/normativa/vettori/exit42.macho.pre.bin).

Eseguibile in Onda C via `make verifica-onda-c` (interprete host; PNT-0010).
Non è un collegatore ospite (PNT-0005): l’oracolo non è `taleld`.
Il golden `taleld.seedbc.*` C2 resta il fixture exit42 (nessun bump F2b-5).
F2b-9: affiancamento `taleld-strutturato.seedbc` (`TaleldExit42`) — stesso
Mach-O canone con algoritmo CRC del `.seed`; `make seed-run-taleld-strutturato`.

## Ingresso e uscita

| Routine | Ruolo |
| --- | --- |
| `Taleld(ingresso: Elenco[Byte]) restituisce Elenco[Byte]` | Punto d’ingresso: TALO v1 → Mach-O pre-firma, oppure `[]` se rifiuto |

Ingresso: TALO v1 177 byte con impronta CRC-32 valida e CODICE
`MOVZ X0,#N; MOVZ X16,#1; SVC #0x80` (N∈0…255). Il canone
`exit42.talo.bin` è il caso N=42.

Uscita conforme: 20480 byte = pagina `__TEXT` (16384) + `__LINKEDIT` (4096);
il payload a offset 4096 è il CODICE estratto dal TALO.

## Mappa sui passi SPEC

| Passo SPEC | Routine Seed |
| --- | --- |
| 1 Validazione TALO | `ValidaTalo`, `Crc32Iso`, `ConImprontaZero`, `Leggi16`/`32`/`64` |
| 2 Payload `CODICE` | `ValidaCodiceUscita`, `EstraiCodice` |
| 3 Simbolo `_inizio` | `indice_nome`/`sezione`/`valore`/`legame`/`tipo_simbolo` + stringa |
| 4–6 Layout Mach-O | `IntestazioneMachO`, `ComandiCaricamento`, `EmettiMachOPrefirma(codice)` |
| 7 Verifica pre-firma | `VerificaPrefirma(m, codice)` |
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
