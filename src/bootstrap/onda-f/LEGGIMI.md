<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Onda F — primo compilatore `talec`

Onda F porta la catena oltre TALE-Seed. Lo stato attuato è **F3km**:
`talec.seed` riconosce F2 e i 299 profili F3a…F3km definiti dalle
PNT-0016…0315 Accettate. Il limite normativo corrente è una catena di 74
operandi, con al massimo tre binding `sia`.

Un profilo successivo non è implicito: sintassi, semantica o limiti nuovi
richiedono una PNT secondo PNT-0000 e PNT-0015.

PNT-0318 è la **Bozza** qualitativa successiva: aggiunge procedure intere con
parametri, risultato e chiamate. Frontend, TALE-0, backend e collegamento
candidati sono attuati in Seed; la Bozza non estende il canone Accettato.

## Catena dimostrata

```text
.tale
  └─ talec.seed / seed-vm → A64
       └─ taleas.seed     → TALO
            └─ taleld.seed → Mach-O pre-firma
                 └─ firma ad hoc → processo con uscita 42
```

La firma ad hoc è una verifica locale della piattaforma, non parte
dell’artefatto deterministico pre-firma.

## Componenti

| Componente | Ruolo |
| --- | --- |
| [`talec.seed`](../../seed/talec.seed) | lexer, parser LL(1), diagnostica e generazione A64/TALO |
| [`talec.seedbc.bin`](../../seed/talec.seedbc.bin) | ingresso VM `TalecExit42` (8.123 byte) |
| [`talec-talo.seedbc.bin`](../../seed/talec-talo.seedbc.bin) | ingresso VM `TalecTaloExit42` (9.028 byte) |
| [`abbassa-talec.seedbc.bin`](../../seed/abbassa-talec.seedbc.bin) | fixture prodotto che emette `talec.seedbc` (32.538 byte) |
| [`verifica-profili-f3-tale.py`](../../../strumenti/verifica-profili-f3-tale.py) | oracolo host consolidato; non è `talec` |
| [`prova-talec-exit42.py`](../../../strumenti/prova-talec-exit42.py) | confronto host fra prodotto Seed, vettori e diagnostiche |
| [`talec-funzioni.seed`](../../seed/talec-funzioni.seed) | PNT-0318 Bozza: backend `BL`/`RET`, TALO multi-simbolo e linker Seed |
| [`talec-funzioni-frontend.seed`](../../seed/talec-funzioni-frontend.seed) | parser, TALE-0, nomi, tipi e diagnostiche prodotto |
| [`talec-funzioni-e2e.seedbc.bin`](../../seed/talec-funzioni-e2e.seedbc.bin) | catena VM unica da sorgente a Mach-O |
| [`prova-talec-funzioni-vm.py`](../../../strumenti/prova-talec-funzioni-vm.py) | TALO e Mach-O prodotti dalla VM, rifiuto ingressi TALO ostili, esecuzione 42 |

Tutti gli artefatti rientrano nel `FILE_CAP` seedbc di 65.536 byte. La prova
`verifica-seed-lower-talec` esegue quindi il lower in Seed VM e confronta
l’uscita byte per byte; non usa più il precedente percorso di salto per
dimensione eccessiva.

## Verifiche

```bash
# Portabile: norma, vettori, diagnostiche e prodotto tramite oracolo host
make verifica-onda-f-host

# Compatibilità con un singolo profilo
make verifica-f3a-tale
make verifica-f3km-tale

# macOS Apple Silicon: artefatti realmente eseguiti dalla Seed VM
make verifica-onda-f-vm

# Separata perché PNT-0318 è ancora Bozza
make verifica-funzioni-tale prova-talec-funzioni-vm
```

`make verifica-profili-f3-tale` controlla in un’unica esecuzione:

- 299 profili, da F3a a F3km;
- 299 vettori canonici con risultato 42;
- 841 vettori negativi e i rispettivi codici diagnostici.

I target storici `verifica-f3X-tale` sono conservati tramite una regola
parametrica del `Makefile`.

## Confini di autorità

- Le PNT Accettate e [`INDICE.md`](../../../docs/normativa/INDICE.md) sono il
  canone; codice e prove non creano norma.
- Gli script Python sotto `strumenti/` sono oracoli di sviluppo ammessi da
  PNT-0005/PNT-0010; non sostituiscono gli strumenti ufficiali Seed.
- `.github/TOOLCHAIN_READY` attesta gli smoke del prodotto VM, non un
  compilatore TALE completo né la chiusura delle questioni del §50 fondativo.
- I golden `.seedbc.bin` e i body `.seed` sono path caldi: per rigenerarli si
  segue [`coordinamento-onde.md`](../../../docs/agentic/coordinamento-onde.md).

## Rigenerazione deterministica

Dopo una modifica autorizzata a `talec.seed`:

```bash
python3 strumenti/seed-emit-strutturato.py --talec --write
python3 strumenti/seed-emit-strutturato.py --talec-talo --write
python3 strumenti/genera-abbassa-fixture-embed.py --talec
python3 strumenti/seed-emit-strutturato.py --abbassa-talec --write
make verifica-talec-seedbc verifica-seed-lower-talec
```

Il controllo finale resta l’aggregato host più quello VM, quando la
piattaforma è disponibile.
