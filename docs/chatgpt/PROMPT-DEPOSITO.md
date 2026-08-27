# Prompt — Orientamento del deposito TALE

Prompt per continuare il lavoro sul **repository esistente** (bootstrap, Seed, traguardo 42). Non fondare un nuovo progetto da zero.

Contesto prodotto: [`progetto-tale.md`](../agentic/progetto-tale.md).  
Metodo agente: [`AGENTS.md`](../../AGENTS.md).  
Freeze / onde: [`coordinamento-onde.md`](../agentic/coordinamento-onde.md).

---

## Obiettivo

Portare avanti la catena proprietaria fino al traguardo dimostrabile: eseguibile **Mach-O AArch64** che restituisce **42**, prodotto da strumenti ufficiali scritti in TALE (dopo Seed), senza astrazioni premature e senza toolchain C/LLVM obbligatoria (PNT-0005 Accettata).

Non dichiarare il traguardo raggiunto senza evidenza riproducibile ([`policy-evidenze.md`](../agentic/policy-evidenze.md)).

---

## Mappa concettuale → path reali

| Concetto | Percorso |
| --- | --- |
| Normativa PNT | `docs/normativa/` (`proposte/`, `INDICE.md`, `template.md`, `vettori/`) |
| Bootstrap hex / SPEC / nuclei macchina | `src/bootstrap/` |
| Sorgenti TALE-Seed (`.seed`) | `src/seed/` |
| Oracoli e script di verifica | `strumenti/` |
| Policy prove | `prove/` |
| Playbook e policy agent | `docs/agentic/` |
| Istruzioni ChatGPT / Codex | `docs/chatgpt/` |
| CI / marker toolchain | `.github/` |

Ingresso agentic: [`mappa-ingresso.md`](../agentic/mappa-ingresso.md) · skill `orizzonte`.

---

## Separazione delle responsabilità

Mantenere distinti i livelli (citazioni, non riesposizione del fondativo):

| Livello | Norma / nota |
| --- | --- |
| Linguaggio TALE / TALE-0 / RI | PNT-0001 (catena e §49; §50 aperto) |
| Formato oggetto TALO | PNT-0002 Accettata |
| Sottoinsieme AArch64 | PNT-0003 Accettata |
| Mach-O minimo / ingresso | PNT-0004 Accettata |
| Strumenti in TALE (no C/Zig/Rust prodotto) | PNT-0005 Accettata |
| TALE-Seed | PNT-0006 Accettata |
| seedbc / VM macchina | PNT-0007 Accettata |
| Grammatica / moduli Seed | PNT-0008, PNT-0009 Accettate |
| Runtime Seed ospite (oracolo) | PNT-0010 Accettata — **non** prodotto |
| macOS / firma / run | Ambiente di prova; non confondere oracolo e `taleld`/`taleas` |

Terminologia: **piattaforma** (non «bersaglio»).

---

## Stato attuativo (sintesi)

Fonte di verità (non copiare stati obsoleti da prompt esterni):
[`progetto-tale.md`](../agentic/progetto-tale.md) (mappa onde),
[`STATO.md`](../progetto/STATO.md),
[`coordinamento-onde.md`](../agentic/coordinamento-onde.md).

| Onda | Stato | Nota |
| --- | --- | --- |
| C | Chiusa | Runtime prodotto + oracolo; marker toolchain da smoke VM; oracolo host ≠ prodotto |
| D | **Chiusa** (#10) | Norma 0008/0009 Accettate; oracolo lower; gate D5 |
| E | **Chiusa** (#21) | Lower prodotto (`abbassa` su seed-vm per taleas/taleld); PNT-0012 Accettata; hex E2 deprecato |
| F | **In corso** (F3km attuato) | PNT-0013 e PNT-0016…0315 Accettate; `talec` sul profilo aritmetico fino a 74 operandi; estensioni oltre F3km → nuova PNT; candidati successivi restano Bozza |

Freeze attivo = path caldi **post-E**. Guida F: [`onda-f/LEGGIMI.md`](../../src/bootstrap/onda-f/LEGGIMI.md).

---

## Criterio traguardo 42 e verifiche

Criterio: binario Mach-O AArch64 eseguito su Apple Silicon con `echo $?` → **42**, prodotto dalla catena ufficiale (non solo oracolo).

Comandi di verifica già documentati (esempi; eseguire quelli pertinenti all’incarico):

- `make exit42-ref`, `make verifica-vettori`, `make verifica-decode`, `make verifica-talo`, `make verifica-negativi`
- `make verifica-onda-c`, `make verifica-seed-lower`, `make verifica-seedbc`
- `make seed-run-taleas` / `make seed-run-taleld` (VM macchina)
- `make prova-taleas-exit42`, `make prova-taleld-exit42`, `make prova-exit42-run` (firma+run pre-firma dove previsto)
- Onda F (quando pertinente): `make verifica-profili-f3-tale`, `make verifica-onda-f-vm`

Oracoli ospite (`strumenti/*.py`) restano **diagnostica**, non sostituto di `taleas`/`taleld` in TALE (PNT-0005).

Dopo modifiche a docs/meta: `make docs-check`; se infrastruttura agentic: `make agent-check`.

---

## Relazione finale richiesta

Allineata ad [`AGENTS.md`](../../AGENTS.md) §17 (e sezioni di autorità/resoconto esteso ivi presenti). Indicare almeno:

- modifiche effettuate (file / componenti);
- PNT o requisiti applicati (stato da INDICE);
- decisioni tecniche rilevanti;
- prove e controlli eseguiti (comandi e esito);
- evidenze o limiti reali;
- rischi residui e prossimo incremento utile.

Non presentare come verificato ciò che non è stato eseguito. Non chiudere §50 senza PNT.
