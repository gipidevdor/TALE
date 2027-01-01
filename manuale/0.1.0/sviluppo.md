<!-- SPDX-License-Identifier: Apache-2.0 -->

# Sviluppare TALE in piccoli passi

Parti da una domanda precisa. Supponi di aver modificato la
[funzione a gradini](../../esempi/gradino.tale). Perché ora restituisce 7
all’indice 5 se il primo salto è previsto all’indice 6?
Confronta il vincolo sul risultato con la condizione che sceglie il ramo.
Se la risposta dipende dal processore, esamina le istruzioni che decidono
il salto. Fermati al primo livello che spiega lo scarto.

## Ambiente di lavoro

Dalla radice del progetto su macOS con Apple Silicon, controlla il profilo
prima di misurare o attribuire un errore al compilatore.

```sh
uname -m
sw_vers -productVersion
python3 --version
z3 --version
./talec --aiuto
```

Per ripetere la verifica logica servono Python 3.9 o successivo e Z3.
Su macOS arm64, con `--compila` o `-o`, il comando firma ed esegue anche il
[nucleo di avvio](autocompilazione.md) per leggere le cifre e codificare
una scelta fra registri.
Su un Mac che usa Homebrew si possono installare con `brew install python z3`.
La firma locale usa `/usr/bin/codesign`. Le prove native richiedono un
processo arm64. Una sessione tradotta può vedere un’altra architettura.
Le librerie Python utilizzate appartengono alla distribuzione ordinaria.

## In tre minuti, cambia una promessa

La funzione [gradino](../../esempi/gradino.tale) accetta indici interi da 0 a 120.
Il contratto impone il valore 0 per gli indici da 0 a 5 e un valore positivo
al massimo pari a 12 per tutti gli altri. Supponi di voler garantire anche
che la funzione valga 12 da 18 in poi.

Per distinguere le due specifiche, sostituisci 12 con 11 nell’ultimo ramo.
Il comando seguente prova la variante in una cartella temporanea, aggiunge
la nuova garanzia e infine ripristina il valore 12.

```sh
python3 -B - <<'PY'
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

originale = Path("esempi/gradino.tale").read_text(encoding="utf-8")
variante = originale.replace("altrimenti { 12 }", "altrimenti { 11 }")
vincolo = "    garantisce { indice < 18 o risultato == 12 }"
preciso = variante.replace("\n{\n", "\n" + vincolo + "\n{\n", 1)
corretto = preciso.replace("altrimenti { 11 }", "altrimenti { 12 }")
assert len({originale, variante, preciso, corretto}) == 4
with TemporaryDirectory() as cartella:
    fonte = Path(cartella) / "ingresso.tale"
    for testo, previsto in [(variante, 0), (preciso, 1), (corretto, 0)]:
        fonte.write_text(testo, encoding="utf-8")
        esito = run(["./talec", fonte, "--verifica"], capture_output=True, text=True)
        print((esito.stderr or esito.stdout).strip())
        assert esito.returncode == previsto
        if previsto:
            assert "Controesempio" in esito.stderr
PY
```

TALE accetta la prima variante perché 11 è positivo e rientra nel limite
di 12. Con la nuova garanzia trova un controesempio fra 18 e 120. Dopo
la correzione verifica anche la garanzia aggiunta. Conserva il caso che
distingue le due specifiche se questa regola entra nel linguaggio o nella
libreria.

## Confrontare il calcolo singolo e il lotto

Il comando con il solo sorgente interpreta un lotto dall’ingresso ordinario.
Usa `--compila` per ottenere il binario con il nome del sorgente senza suffisso
oppure `-o` per scegliere la destinazione.

In [sequenza](../../esempi/sequenza.tale) il legame `sia livello` abbrevia
`2 * segnale - fondo + 3`. Verifica il contratto della funzione elementare.
Controlla poi un valore positivo, un ramo che restituisce
zero e il limite superiore.

```sh
./talec esempi/sequenza.tale --verifica
printf '12 7\n-2 0\n500 -500\n' | ./talec esempi/sequenza.tale
```

L’uscita ordinaria contiene 20, 0 e 1503 su righe distinte. Per ottenere le
[misure locali](prestazioni.md) su macOS arm64, ripeti il comando con
`--compila --lotto -`. Prova anche una prima riga ammessa e una seconda fuori dominio.

```sh
printf '12 7\n501 0\n' | ./talec esempi/sequenza.tale
```

Il comando restituisce 1 e lascia vuota l’uscita ordinaria. Il contratto
del programma è ancora valido. È il lotto fornito a violare il requisito.
Per isolare un errore, prova la sola riga sospetta. Nel lotto nativo una riga singola usa
il riferimento scalare. Per verificare la gestione del canale senza un
dispositivo particolare usa le [prove del protocollo](../../prove/test_canale.py).

### Verificare il percorso vettoriale

Su Apple Silicon esegui le [prove NEON](../../prove/test_neon.py) con Clang
e le [prove di selezione](../../prove/test_scelta.py) con tempi controllati.

```sh
python3 -B -m unittest -v prove.test_neon prove.test_scelta
```

Nelle misure di `--compila --lotto -` cerca la riga `CPU NEON`. Se il comando esclude il
candidato, leggi la motivazione prima di confrontare i tempi. Per distinguere
preparazione e costo a regime ripeti [due lotti della stessa dimensione](unita.md#riutilizzare-la-scelta-fra-lotti).

## Dove spendere il tempo

| Domanda | Prima prova dalla radice | Evidenza da cercare |
| --- | --- | --- |
| La frase ha il senso voluto? | `./talec esempi/gradino.tale --verifica` | Contratto accettato. Per una diagnosi prova anche un nome sconosciuto. |
| Un legame rispetta il suo ramo? | `python3 -B -m unittest prove.test_legami` | Una sottrazione resta sicura nel ramo positivo. Spostarla nel ramo opposto espone il minimo intero. |
| Le direttive `usa` portano ai contratti previsti? | `./talec compilatore/avvio.tale --piano` | `scorri` e `seleziona` sono pronte prima di `avvio`. |
| Il compilatore usa il nucleo TALE sul Mac? | `python3 -B -m unittest prove.test_avvio` | Le richieste raggiungono il processo TALE. L’immagine prima della firma coincide con quella del percorso iniziale. |
| L’obbligo è giustificato? | `python3 -B -m unittest discover -s prove -p 'test_dimostrazioni.py'` | Una proprietà vera e la sua negazione respinta |
| I byte corrispondono al calcolo? | `python3 -B -m unittest discover -s prove -p 'test_riscontro.py'` | Un’alterazione controllata del codice viene rifiutata |
| Che cosa riceve l’utente? | `python3 -B -m unittest discover -s prove -p 'test_tale.py'` | Uscita, stato, diagnosi e integrità del file precedente |
| Il cambiamento è pronto? | `make prova` | Riepilogo completo delle prove, delle omissioni e degli eventuali errori |

Per controllare un solo comportamento si può invocare un metodo preciso
dalla radice, per esempio
`python3 -B -m unittest prove.test_tale.Tale.test_rami_pigri`.
Nelle modifiche alla logica cerca prima l’ingresso che rompe la promessa.
Nelle modifiche di macchina esegui il programma ottenuto sul Mac.

## Organizzare più persone o agenti

Assegna le interfacce prima dei file. Per il controllo di una chiamata, una
persona definisce l’informazione che il lettore passa alla verifica. Un’altra
ricava gli obblighi al punto di chiamata. Chi lavora sulla macchina segue la
convenzione di chiamata. Chi scrive i casi negativi conosce il contratto pubblico
e può tentare di smentirlo senza leggere le soluzioni degli altri.

Condividi una frase di ingresso, il tipo atteso e la proprietà da preservare.
Chi conclude un incarico indica i file interessati, una prova ripetibile e
le eventuali lacune. Chi integra ricontrolla la differenza, riesegue i casi e
verifica le ipotesi introdotte dalle singole parti. Il [mandato operativo](../../AGENTS.md)
vale anche per gli agenti che propongono lemmi. La loro autorità si ferma
alla proposta. Il controllo della prova rimane obbligatorio.

## Come far crescere una capacità

Prendi la [funzione composta area](../../esempi/area.tale). Fissa il contratto del
quadrato prima di modificare la chiamata. Il chiamante deve provare che
l’argomento appartiene al dominio del quadrato. In cambio può usare le
garanzie pubblicate del chiamato. Sostituisci il calcolo del quadrato con
un’implementazione equivalente e verifica che la prova del chiamante dipenda
solo dall’interfaccia dichiarata. Poi indebolisci la garanzia che il chiamante
usa. Quest’ultima modifica deve fermare il controllo del chiamante.

Per ogni capacità nuova prendi in esame quattro situazioni.

- **Uso reale.** Quale programma prima impossibile ora si può scrivere? Quale parte di TALE potrà usarlo?
- **Rifiuto.** Qual è la più piccola modifica che rende il programma errato? Quale riga deve spiegare l’errore?
- **Composizione.** La regola vale anche in un ramo, in un contratto e accanto a costrutti già disponibili, quando i tipi lo consentono?
- **Costo.** Quali risultati si possono riusare dopo aver cambiato un solo dettaglio? Quale [misura](prestazioni.md) rende visibile il costo?

Se una decisione cambia il significato di un sorgente, registra la frase
prima e dopo, le conseguenze per i programmi esistenti e la prova che le
distingue. Per una nuova parola scegli una forma italiana unica, verifica
accenti e articoli ed esamina i nomi che la nuova riserva renderebbe illegali.
Le diagnosi devono dire quale affermazione ha fallito e dove cercarla.

## Quando qualcosa si ferma

| Esito | Azione minima |
| --- | --- |
| Controesempio | Ripeti il calcolo sul dato indicato. Isola il ramo. Decidi con la specifica se correggere il programma o la promessa. |
| Dominio vuoto | Cerca un dato ammesso e verifica una congiunzione alla volta. |
| Verifica inconclusa | Riduci la formula o aggiungi un lemma dimostrabile. Il comando `--obblighi` scrive il file solo dopo una verifica riuscita. |
| Riscontro fallito | Riduci l’espressione, conserva le parole macchina essenziali, controlla operandi e salto con una fonte indipendente. |
| Firma o caricamento falliti | Verifica architettura, permessi, esito di `codesign` e versione del sistema. Ripeti in una cartella temporanea. |
| Programma più lento | Confronta gli stessi ingressi con lo stesso contratto e separa costo della prova, costo del compilatore e durata del programma. |

Un file di destinazione già presente può appartenere a una compilazione
precedente. Controlla lo stato di uscita prima di avviarlo. I file nativi,
le formule esportate e le copie temporanee possono contenere dati del
programma. Usa cartelle private e rimuovi i prodotti di prova non più utili.

## Consegna e licenza

Se distribuisci una versione modificata del compilatore, controlla il
contenuto del pacchetto con la [guida alla ridistribuzione](../../README.md#licenza)
e la sezione 4 della [licenza Apache 2.0](../../LICENSE).
Per una dipendenza documenta provenienza, versione, condizioni
di ridistribuzione e nuove ipotesi di fiducia. Prima di proporre l’integrazione
controlla `git status -sb`, `git diff --check` e i file nuovi. Riporta il
comando che un’altra persona può ripetere e le condizioni che non hai potuto
verificare. Le modifiche editoriali possono essere integrate dopo il controllo
dei relativi esempi e riferimenti.

## Comporre il manuale

Per verificare le formule guarda il [calcolo scalare](teoria.md#assiomi-equazionali-del-calcolo-scalare)
e la [derivazione completa](semantica.md#una-derivazione-completa).
Il generatore converte le formule fra `$` o `$$` in MathML. Controlla che
frazioni e indici siano leggibili anche su uno schermo stretto.

La cartella `manuale` nel ramo `main` conserva i sorgenti delle edizioni.
La pubblicazione usa anche i file del marchio in `docs/identita`. Dalla radice,
con Python 3.9 o successivo, prepara l’ambiente una sola volta.

```sh
python3 -m venv build/venv-manuale
build/venv-manuale/bin/python -m pip install -r manuale/requirements.txt
```

Per ricostruire il sito e controllare i collegamenti usa:

```sh
build/venv-manuale/bin/python -B manuale/verifica.py
build/venv-manuale/bin/python -B manuale/genera.py
python3 -m http.server 8837 --bind 127.0.0.1 --directory build/manuale
```

Apri la copertina su `http://127.0.0.1:8837/`. Il generatore ricrea interamente
`build/manuale`. La cartella è riservata all’uscita HTML. Il flusso
[Manuale di TALE](../../.github/workflows/manuale.yml) genera e pubblica su
GitHub Pages quando cambiano i sorgenti o il tema su `main`. Scegli GitHub Actions
come origine delle Pages. Il collegamento a GitHub segue `GITHUB_REPOSITORY`.

### Controllare la specifica

Per verificare gli esempi servono Python 3.9 o successivo e Z3 nel `PATH`.
[Il controllo](../../manuale/verifica.py) prende l’ultima
edizione elencata. Nel Markdown usa questi indicatori dopo i tre accenti gravi.

| Indicatore | Esito atteso |
| --- | --- |
| `tale` | Programma completo che supera `./talec FILE --verifica`. |
| `tale rifiuta: Garanzia violata` | Programma respinto con codice 1, uscita ordinaria vuota e la diagnosi indicata dopo i due punti. |
| `tale frammento` | Estratto che richiede il contesto spiegato nel testo, per esempio un ramo. |
| `ebnf` | Produzione del capitolo sulla grammatica. Ogni nome deve avere una sola definizione. |
| `text riservate` nel lessico | Elenco delle parole riservate, confrontato con quello del lettore. |

Per documentare `usa`, presenta il modulo prima del programma che lo
importa nello stesso capitolo. Il controllo salva ogni programma in una
cartella temporanea con il nome della funzione pubblica. GitHub Pages esegue
la verifica degli esempi prima di pubblicare. Per le edizioni archiviate
usa il compilatore dell’edizione corrispondente.

### Preparare un’edizione successiva

Ogni edizione usa tre numeri separati da punti. Per esempio, per passare
da `0.1.0` a `0.2.0` segui questi passi.

1. Copia `manuale/0.1.0` in `manuale/0.2.0` e cambia il titolo in `0.2.0/indice.json`.
   Lascia i capitoli della versione 0.1.0 nei loro percorsi. Conserva i nomi dei capitoli
   corrispondenti e usa collegamenti Markdown relativi fra capitoli.
2. Scrivi in `0.2.0/edizione.md` le differenze, con un programma minimo ammesso,
   la variazione respinta, la diagnosi attesa e il riferimento alla prova.
   Distingui le regole della lingua dai limiti del compilatore. Indica per
   ogni modifica se un programma precedente cambia valore o richiede una migrazione.
3. Aggiungi `"0.2.0"` in coda a [edizioni.json](../../manuale/edizioni.json). L’ultima voce
   determina il frontespizio alla radice. Ogni edizione ha indice, ricerca
   e collegamenti con il proprio prefisso. Controlla entrambe le copertine,
   l’archivio e la ricerca prima di pubblicare.

I prefissi `/01/` e `/2026/` conservano i collegamenti alla versione 0.1.0,
compresi i frammenti di sezione. Per le nuove citazioni usa `/0.1.0/`.

Per proporre una modifica segui la [guida ai contributi](../../CONTRIBUTING.md).
I sorgenti delle guide tematiche si trovano nei capitoli elencati in
[indice.json](../../manuale/0.1.0/indice.json). Aggiungi i rimandi nel testo in cui
servono e controlla i collegamenti dopo ogni spostamento.

Markdown-it-py legge il testo e le tabelle, mdit-py-plugins delimita le formule, latex2mathml le traduce in MathML, Pygments distingue le parole
di TALE e i comandi di shell, Jinja2 compone i modelli e Beautiful Soup
controlla pagine e destinazioni. Gli esempi si verificano con il compilatore
della versione descritta. Le pagine usano risorse locali. I caratteri latini
WOFF2 provengono da Fontsource e conservano le rispettive licenze in
[tema/font](../../manuale/tema/font/).
