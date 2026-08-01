# Normativa TALE

La normativa è il luogo in cui TALE separa una decisione di progetto da una
semplice intenzione, da un esperimento o dallo stato contingente del codice.
Questa separazione consente di far evolvere linguaggio e catena degli strumenti
senza trasformare ogni implementazione provvisoria in una regola implicita.

Le decisioni formali sono espresse tramite **PNT**, Proposte Normative TALE.
Il loro ciclo di vita è definito dalla
[`PNT-0000`](docs/normativa/proposte/PNT-0000-processo.md); i principi fondativi
sono nella
[`PNT-0001`](docs/normativa/proposte/PNT-0001-documento-fondativo.md).

## Ordine di lettura

1. La [`panoramica normativa`](docs/normativa/PANORAMICA.md) raggruppa le
   decisioni per argomento e spiega quali documenti servono davvero.
2. L’[`INDICE`](docs/normativa/INDICE.md) è la fonte ufficiale per numero,
   titolo, stato e percorso di ogni PNT.
3. La [`PNT-0000`](docs/normativa/proposte/PNT-0000-processo.md) governa stati,
   transizioni e forma delle proposte.
4. La [`PNT-0001`](docs/normativa/proposte/PNT-0001-documento-fondativo.md) è il
   documento fondativo e prevale nel proprio ambito.

Solo le PNT **Accettate** sono vincolanti. Le PNT in stato **Bozza** o **In
discussione** possono orientare il lavoro, ma non costituiscono canone e non
autorizzano da sole modifiche al comportamento osservabile.

## Norma, attuazione ed evidenza

Questi tre piani non sono intercambiabili:

- la **norma** stabilisce il contratto;
- l’**attuazione** è il codice che prova a rispettarlo;
- l’**evidenza** è una verifica riproducibile che mostra il comportamento
  ottenuto.

Il codice non corregge automaticamente una PNT e una prova verde non approva
una proposta. Se norma e attuazione divergono, occorre correggere il codice o
aprire una nuova PNT secondo il processo.

Per creare una proposta si usa il
[`modello obbligatorio`](docs/normativa/template.md) e si aggiorna l’indice
nella stessa modifica. Il controllo locale è:

```bash
make docs-check
```
