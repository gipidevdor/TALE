# Contribuire a TALE

TALE accoglie contributi che rendano il linguaggio, la catena degli strumenti
e le relative evidenze più corretti, comprensibili e riproducibili. Il deposito
è privato e l’accesso è riservato alle persone autorizzate; codice e
documentazione sono distribuiti secondo la licenza
[BSD 3-Clause](LICENSE), identificatore SPDX `BSD-3-Clause`.

Contribuire non significa soltanto aggiungere codice. Nel progetto una modifica
è completa quando è coerente con la norma vigente, è accompagnata da prove
proporzionate al rischio e lascia una spiegazione comprensibile anche senza la
conversazione che l’ha originata.

## Prima di iniziare

Per orientarsi senza leggere l’intero deposito:

1. consultare [`docs/progetto/STATO.md`](docs/progetto/STATO.md) per sapere che
   cosa esiste davvero;
2. consultare [`docs/progetto/ARCHITETTURA.md`](docs/progetto/ARCHITETTURA.md)
   per individuare il componente responsabile;
3. se cambia un comportamento osservabile, verificare lo stato delle PNT in
   [`docs/normativa/INDICE.md`](docs/normativa/INDICE.md);
4. leggere [`AGENTS.md`](AGENTS.md) quando il lavoro è svolto o assistito da un
   agente automatico;
5. consultare la
   [`strategia di autocompilazione`](docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
   e il [`piano delle capacità`](docs/progetto/PIANO-DELLE-CAPACITA.md) per un
   incremento del linguaggio o della catena;
6. consultare il
   [`repertorio terminologico`](docs/terminologia/REPERTORIO.md) prima di
   introdurre una nuova denominazione.

La regola decisiva è semplice: **codice, documentazione e prove non creano da
soli una norma**. Sintassi, semantica, tipi, formati, contratti della catena e
processo normativo cambiano attraverso una PNT secondo
[PNT-0000](docs/normativa/proposte/PNT-0000-processo.md).

## Principi del contributo

1. **Correttezza prima dell’ampiezza.** È preferibile un incremento piccolo ma
   completamente verificato a una trasformazione vasta e opaca.
2. **Normativa prima del comportamento nuovo.** Una Bozza può guidare una
   sperimentazione dichiarata, ma non va presentata come canone.
3. **Italiano tecnico naturale.** I testi rivolti alle persone devono essere in
   italiano corrente, preciso e leggibile. I termini stranieri si mantengono
   soltanto quando sono identificatori tecnici, nomi propri o convenzioni della
   piattaforma; alla prima occorrenza vanno spiegati se possono risultare
   ambigui.
4. **Una responsabilità per ogni luogo.** Le guide spiegano, le PNT normano, i
   sorgenti attuano e le prove producono evidenze. Evitare copie quasi uguali
   della medesima informazione.
5. **Nessun segreto.** Non inserire credenziali, chiavi, file `.env` o dati
   sensibili in sorgenti, registri, artefatti, documentazione o commit.
6. **Prove oneste.** Un oracolo ospite può confrontare il prodotto, ma non deve
   essere presentato come sostituto di uno strumento ufficiale scritto in TALE
   o TALE-Seed.
7. **Avanzamento qualitativo.** Una nuova capacità deve servire un programma
   dimostrativo o rimuovere un impedimento architetturale verso
   l'autocompilazione. Un aumento numerico isolato non è una misura primaria.

## Dove intervenire

| Tipo di contributo | Percorso principale | Criterio |
| --- | --- | --- |
| Visione, architettura, stato | `docs/progetto/` | Descrivere lo stato effettivo senza creare norma |
| Guida al linguaggio attuato | `docs/linguaggio/` | Restare allineati alle PNT Accettate e ai sorgenti verificati |
| Proposta normativa | `docs/normativa/proposte/` | Usare il modello e aggiornare l’indice ufficiale |
| Vettori e casi negativi normativi | `docs/normativa/vettori/` | Conservare determinismo e tracciabilità alla PNT |
| Compilatore e strumenti ufficiali | `src/` | Rispettare PNT-0005 e la catena di avvio |
| Oracoli e controlli di sviluppo | `strumenti/` | Non introdurre una catena prodotto parallela |
| Politica e materiali di prova | `prove/` | Documentare che cosa dimostra ogni verifica |
| Automazione del deposito | `.github/` | Mantenere i controlli riproducibili e non cosmetici |
| Cronologia | `CHANGELOG.md` | Registrare le modifiche rilevanti per chi legge, senza duplicare `STATO.md` |

I percorsi `documentazione/` e `chatgpt/` sono mantenuti per compatibilità e
materiali storici. I nuovi testi di riferimento appartengono alla struttura
principale sotto `docs/`.

## Proposte normative

Per una nuova PNT:

1. copiare [`docs/normativa/template.md`](docs/normativa/template.md);
2. scegliere il primo identificatore libero verificando sia i file sia
   l’indice;
3. compilare i metadati iniziali e tutte le sezioni obbligatorie;
4. indicare soltanto dipendenze normative dirette e necessarie;
5. aggiornare [`docs/normativa/INDICE.md`](docs/normativa/INDICE.md) nello stesso
   cambiamento;
6. eseguire `make docs-check`.

Una PNT dovrebbe rappresentare una decisione autonoma o un contratto
riconoscibile, non un singolo caso di prova di una regola già parametrica. La
[PNT-0316](docs/normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)
propone di rendere esplicito questo criterio, ma resta una **Bozza** finché il
processo non ne determina l’accettazione.

Una PNT Accettata non si riscrive per cambiarne il contenuto normativo. Si
prepara una nuova proposta che dichiari con precisione quali testi sostituisce,
quali contratti conserva e quali migrazioni richiede.

## Flusso di lavoro

1. Partire da `main` aggiornato e lavorare su un ramo dedicato.
2. Limitare le modifiche alla responsabilità dell’incarico e preservare il
   lavoro locale già presente.
3. Aggiungere o aggiornare le prove insieme al comportamento.
4. Eseguire almeno i controlli pertinenti indicati sotto.
5. Riesaminare l’intera differenza prima di proporre l’integrazione.
6. Aprire una richiesta di integrazione compilando il
   [modello](.github/PULL_REQUEST_TEMPLATE.md): collegare le PNT e le
   questioni interessate e riportare le evidenze ottenute. Su `main` si
   preferisce condensare il lavoro in un unico commit coerente al momento
   dell’integrazione.

I nomi dei rami possono seguire le famiglie `feat/`, `fix/`, `docs/` e `pnt/`.
I commit devono essere piccoli, coerenti e descrittivi. Sono adatti, per esempio:

```text
docs: chiarisce il confine fra norma e guida
fix(seed): valida la lunghezza prima della lettura
feat(pnt): propone il profilo aritmetico consolidato
```

## Verifiche

Per modifiche documentali o normative:

```bash
make docs-check
make agent-check
make verifica-terminologia
```

Per interventi sull’Onda F e su `talec`:

```bash
make verifica-onda-f-host
make verifica-onda-f-vm
```

La seconda verifica richiede macOS su Apple Silicon perché esegue gli artefatti
Mach-O del prodotto. Se l’ambiente non consente una prova necessaria, il limite
va dichiarato esplicitamente: non si presenta come eseguito ciò che è stato
soltanto dedotto.

## Sicurezza e segnalazioni

Le vulnerabilità sfruttabili non vanno descritte in questioni o richieste di
integrazione pubblicamente visibili. Seguire [`SECURITY.md`](SECURITY.md) e
usare i canali privati indicati dal progetto. Per assistenza non relativa alla
sicurezza, consultare [`.github/SUPPORT.md`](.github/SUPPORT.md).

Ogni contributo è inoltre soggetto al
[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
