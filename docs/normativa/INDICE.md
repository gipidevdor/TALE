# Indice delle Proposte Normative TALE (PNT)

Ultimo aggiornamento: 2026-07-30.

| Numero | Titolo | Stato | File |
| ---: | --- | --- | --- |
| 0000 | Processo delle Proposte Normative TALE | Accettata | [PNT-0000-processo.md](proposte/PNT-0000-processo.md) |
| 0001 | Documento generale di progetto (fondativo) | Accettata / Fondativa | [PNT-0001-documento-fondativo.md](proposte/PNT-0001-documento-fondativo.md) |
| 0002 | Formato oggetto TALO minimo | Accettata | [PNT-0002-talo-minimo.md](proposte/PNT-0002-talo-minimo.md) |
| 0003 | Sottoinsieme AArch64 minimo | Accettata | [PNT-0003-aarch64-minimo.md](proposte/PNT-0003-aarch64-minimo.md) |
| 0004 | Generazione Mach-O minima e punto d’ingresso | Accettata | [PNT-0004-mach-o-minimo.md](proposte/PNT-0004-mach-o-minimo.md) |
| 0005 | Strumenti della catena scritti in TALE | Accettata | [PNT-0005-strumenti-in-tale.md](proposte/PNT-0005-strumenti-in-tale.md) |
| 0006 | TALE-Seed — nucleo minimo per bootstrap | Accettata | [PNT-0006-tale-seed.md](proposte/PNT-0006-tale-seed.md) |
| 0007 | VM seedbc — bytecode Seed e interprete macchina | Accettata | [PNT-0007-seed-vm.md](proposte/PNT-0007-seed-vm.md) |
| 0008 | Grammatica LL(1) di TALE-Seed v1 | Accettata | [PNT-0008-grammatica-ll1-seed.md](proposte/PNT-0008-grammatica-ll1-seed.md) |
| 0009 | Forma dei moduli TALE-Seed v1 | Accettata | [PNT-0009-forma-moduli-seed.md](proposte/PNT-0009-forma-moduli-seed.md) |
| 0010 | Onda C — runtime Seed (interprete host verificabile) | Accettata | [PNT-0010-onda-c-runtime-seed.md](proposte/PNT-0010-onda-c-runtime-seed.md) |
| 0011 | Concorrenza strutturata di compiti con determinismo osservabile | Bozza | [PNT-0011-concorrenza-strutturata.md](proposte/PNT-0011-concorrenza-strutturata.md) |
| 0012 | Emissione seedbc strutturata per strumenti Seed | Bozza | [PNT-0012-seedbc-strutturato.md](proposte/PNT-0012-seedbc-strutturato.md) |
| 0013 | Primo compilatore TALE (talec) — perimetro Fase 6 | Bozza | [PNT-0013-talec-fase6.md](proposte/PNT-0013-talec-fase6.md) |

## Stati ammessi

Bozza · In discussione · Accettata · Respinta · Sostituita · Ritirata

Vedi [PNT-0000](proposte/PNT-0000-processo.md) per le transizioni.

## Nota terminologica

Dal 2026-07-30 il lessico ufficiale usa **piattaforma** (non «bersaglio») per architettura e formato eseguibile.
In PNT-0002, i campi di rilocazione usano **destinazione** (`indice_sezione_destinazione`).

## Vettori di prova

Golden documentali: [`vettori/`](vettori/LEGGIMI.md).  
Oracolo host Mach-O 42 (script di supporto, non `taleld`):
[`../../strumenti/macho42-ref.py`](../../strumenti/macho42-ref.py).  
Interprete Seed exit42 (oracolo Onda C / PNT-0010, non `taleas`/`taleld`):
[`../../strumenti/seed-interprete.py`](../../strumenti/seed-interprete.py) —
`make verifica-onda-c`.
