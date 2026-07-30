# Sorgenti TALE-Seed (`src/seed/`)

Sorgenti ufficiali **algoritmiche** degli strumenti della catena in
[TALE-Seed](../../docs/normativa/proposte/PNT-0006-tale-seed.md) (PNT-0006
Accettata). Estensione: **`.seed`**.

Lessico chiuso §5.2.1; unica struttura composta `Elenco[Byte]` (§5.2.2).
Non sono eseguibili finché non esiste interprete/compilatore Seed (Onda C).
Non sono implementazioni ospite (vietato C/Zig/Rust/Python — PNT-0005).

| File | Ruolo |
| --- | --- |
| [`taleas.seed`](taleas.seed) | Assemblatore minimo: testo A64 → TALO v1 (exit42) |
| [`taleld.seed`](taleld.seed) | Collegatore minimo: TALO → Mach-O pre-firma (exit42) |
| [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md) | Sezione satellite `taleld` (B2) |

Verifica lessicale (non esegue Seed): `make verifica-seed`.

## `taleas` — pipeline SPEC-assemblatore

Implementa
[`SPEC-assemblatore.md`](../bootstrap/SPEC-assemblatore.md) sul caso unico
exit42. Uscita logica byte-identica a
[`exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin).

| Passo SPEC | Routine Seed |
| --- | --- |
| 1 Lexer A64 minimo | `Passo1Lexer`, `TokenExit42`, `TestoCanoneA64` |
| 2 Analizzatore (AST lineare) | `Passo2Analizzatore` |
| 3 Encode catalogo v1 | `Passo3Encode`, `EncodeMovz64`, `EncodeSvc` |
| 4 Writer TALO v1 | `Passo4WriterTalo`, descrittori, `IntestazioneTalo` |
| Ingresso | `Taleas(ingresso)` · `TaleasExit42()` |

Ingresso atteso: UTF-8 di `docs/normativa/vettori/exit42.a64.txt` (171 byte),
incluso come `TestoCanoneA64`, oppure lo stesso buffer passato a `Taleas`.

Registri nel canone: forma `Xn` (PNT-0003); il lexer Seed del profilo exit42
accetta il testo canone così com’è.

### Convenzioni Seed (condivise con `taleld`)

- letterale `Elenco[Byte]`: `[…]` / `[]`;
- indice: `e[i]` → `Byte`;
- `più` tra due `Elenco[Byte]`: concatenazione (`Unisci`);
- interi LE: `Pack16` / `Pack32`;
- commenti documentali `# …` (tolti da `verifica-seed`, non sono parole Seed).

Impronta CRC-32 (SPEC §5.6): Seed v1 non ha operatori bit a bit; il writer
inserisce il valore normativo del golden (`0x891900BB`) e verifica
l’identità col canone TALO.

## Riferimenti

- SPEC: `src/bootstrap/SPEC-assemblatore.md`
- Canone: `docs/normativa/vettori/exit42.a64.txt`, `exit42.talo.bin`, `catalogo-a64-minimo.yml`
- PNT-0002, PNT-0003, PNT-0005, PNT-0006
