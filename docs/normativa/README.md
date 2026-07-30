# Normativa TALE — Proposte Normative (PNT)

Questo albero ospita il processo formale di decisioni progettuali incrementali per TALE, linguaggio di programmazione nativo italiano.

## Nome dello strumento: PNT

**PNT** = **P**roposta **N**ormativa **T**ALE.

È stato preferito a «TEP» (*TALE Enhancement Proposal*) perché:

1. è acronimo italiano leggibile e normativo;
2. «proposta normativa» comunica autorità di processo, non solo «miglioramento»;
3. evita calchi dall’inglese (PEP/TEP) pur restando analogo nello spirito.

Numerazione a quattro cifre: `PNT-NNNN`. I file vivono in `proposte/` con nome:

```text
PNT-NNNN-titolo-breve-kebab-case.md
```

## Contenuto di questa cartella

| Percorso | Ruolo |
| --- | --- |
| [proposte/PNT-0000-processo.md](proposte/PNT-0000-processo.md) | Processo normativo (come scrivere, discutere, approvare, ritirare) |
| [proposte/PNT-0001-documento-fondativo.md](proposte/PNT-0001-documento-fondativo.md) | Documento fondativo / generale di progetto |
| [proposte/PNT-0002-talo-minimo.md](proposte/PNT-0002-talo-minimo.md) | Formato oggetto TALO minimo *(Accettata)* |
| [proposte/PNT-0003-aarch64-minimo.md](proposte/PNT-0003-aarch64-minimo.md) | Sottoinsieme AArch64 minimo *(Accettata)* |
| [proposte/PNT-0004-mach-o-minimo.md](proposte/PNT-0004-mach-o-minimo.md) | Mach-O minimo e punto d’ingresso *(Accettata)* |
| [proposte/PNT-0005-strumenti-in-tale.md](proposte/PNT-0005-strumenti-in-tale.md) | Strumenti della catena in TALE *(Accettata)* |
| [proposte/PNT-0006-tale-seed.md](proposte/PNT-0006-tale-seed.md) | TALE-Seed bootstrap *(Accettata)* |
| [proposte/PNT-0007-seed-vm.md](proposte/PNT-0007-seed-vm.md) | VM seedbc — bytecode Seed e interprete macchina *(Accettata)* |
| [proposte/PNT-0008-grammatica-ll1-seed.md](proposte/PNT-0008-grammatica-ll1-seed.md) | Grammatica LL(1) di TALE-Seed v1 *(Accettata)* |
| [proposte/PNT-0009-forma-moduli-seed.md](proposte/PNT-0009-forma-moduli-seed.md) | Forma dei moduli TALE-Seed v1 *(Accettata)* |
| [proposte/PNT-0010-onda-c-runtime-seed.md](proposte/PNT-0010-onda-c-runtime-seed.md) | Onda C — runtime Seed host *(Accettata)* |
| [proposte/PNT-0011-concorrenza-strutturata.md](proposte/PNT-0011-concorrenza-strutturata.md) | Concorrenza strutturata (§50.15) *(Bozza)* |
| [vettori/](vettori/LEGGIMI.md) | Vettori golden del traguardo 42 |
| [template.md](template.md) | Modello obbligatorio per nuove proposte |
| [INDICE.md](INDICE.md) | Elenco ufficiale delle proposte e relativi stati |

## Uso rapido

1. Copiare `template.md` in `proposte/PNT-NNNN-titolo.md` con il prossimo numero libero (vedi `INDICE.md`).
2. Compilare metadati e sezioni obbligatorie; stato iniziale: **Bozza**.
3. Aprire discussione secondo `PNT-0000`; aggiornare stato e indice.
4. Solo le proposte **Accettate** vincolano il progetto, nei limiti del loro ambito e dei profili dichiarati.

Le regole complete sono in **PNT-0000**. Il quadro fondativo è **PNT-0001**.
Il bootstrap binario minimo è coperto da **PNT-0002–0004** (Accettate).
La regola «strumenti ufficiali in TALE» è **PNT-0005** (Accettata).
TALE-Seed è **PNT-0006** (Accettata).
La VM seedbc (bytecode + interprete macchina) è **PNT-0007** (Accettata).
Grammatica e forma moduli Seed: **PNT-0008** e **PNT-0009** (Accettate).
Runtime Seed host (Onda C): **PNT-0010** (Accettata).
Concorrenza strutturata (§50.15): **PNT-0011** (Bozza — non canone).
