---
name: primo-traguardo
description: >-
  Contesto Fase 0–4 e traguardo eseguibile Mach-O AArch64 che restituisce 42.
  Guida normativa e di roadmap; non genera codice compilatore fittizio. Usare
  quando si parla di bootstrap, taleas, taleld, TALO, o «eseguibile 42».
---

# Skill primo-traguardo — Fasi 0–4 (solo guida)

## Obiettivo

Primo traguardo tecnico (PNT-0001): eseguibile **Mach-O AArch64** che termina
restituendo **42**, prodotto dalla catena proprietaria (`taleas` + `taleld`),
senza compilatori/assemblatori/collegatori esterni obbligatori.

## Fasi (da PNT-0001)

| Fase | Nome | Esito atteso |
| --- | --- | --- |
| 0 | Specificazione fondamentale | Quadro normativo e decisioni aperte tracciate |
| 1 | Fondazione binaria | Basi ISA/oggetto allineate alle PNT |
| 2 | Assemblatore | `taleas` (quando implementato) |
| 3 | Collegatore | `taleld` (quando implementato) |
| 4 | Primo eseguibile | Binario che restituisce 42 |

Fasi successive (Seed, compilatore, autocompilazione, …) sono **fuori** da
questa skill.

## Cosa fare come agent

1. Leggere le sezioni roadmap / traguardo in PNT-0001 (non riassumerle inventando).
2. Consultare eventuali PNT bozza su TALO / AArch64 / Mach-O se presenti in indice.
3. Distinguere **approvato** vs **bozza** vs **aperto**.
4. Se serve una decisione nuova → skill `pnt`, non codice fittizio.

## Cosa non fare

- Non creare stub di compilatore in `src/` «per far passare la CI».
- **Non** implementare `taleas`/`taleld` ufficiali in C/Zig/Rust (PNT-0005):
  prodotto in TALE dopo Seed, oppure bootstrap macchina documentato.
- Oracoli di prova ammessi solo come script di supporto (es. `strumenti/macho42-ref.py`),
  mai presentati come strumenti ufficiali.
- Non aggiungere job CI che fingono build/test del compilatore.
- Non dichiarare il traguardo raggiunto senza binario ed evidenze riproducibili
  (`make exit42-ref` per l’oracolo; catena TALE quando esisterà).

## Riferimenti

- PNT-0001 (roadmap e §36 traguardo)
- PNT-0002 / 0003 / 0004 / 0005 / 0006 / 0007 / 0008 / 0009 / 0010 (Accettate —
  verifica `INDICE.md`)
- Seed v1 senza concorrenza (PNT-0006); §50.15: `docs/agentic/playbook-concorrenza.md`
- C3 Seed VM chiusa (#8); Onda D lower chiusa (#10): oracolo
  `make verifica-seed-lower`
- Onda E lower prodotto **aperta** (#21); **E4/E5 parziale**: abbassa su
  seed-vm (`make verifica-seed-lower-prodotto`); hex E2 deprecato —
  `src/bootstrap/onda-e/LEGGIMI.md`
- `docs/normativa/vettori/` · `strumenti/macho42-ref.py`
- `docs/agentic/playbook-investigazione.md` · `docs/agentic/mappa-ingresso.md`
- `docs/agentic/progetto-tale.md` · `AGENTS.md` (metodo)
- Freeze / E aperta: `docs/agentic/coordinamento-onde.md`
