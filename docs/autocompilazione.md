<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il compilatore scritto in TALE

**Il traguardo è un compilatore TALE scritto in TALE, capace di compilare
il proprio sorgente e di verificare le proprie trasformazioni.** Il primo
avvio deve riuscire su un Mac senza un compilatore TALE già installato.

Oggi [talec](../talec) avvia un compilatore scritto in Python. Il generatore
scrive istruzioni AArch64 direttamente. È già possibile produrre un programma
autonomo. Il compilatore dipende ancora da Python, Z3 e dagli strumenti
di firma di macOS. Ogni modulo ha un ingresso pubblico e fino a quindici funzioni private.

Questo è il primo dei due traguardi. Un compilatore in TALE può ancora
chiedere aiuto a Z3 per la ricerca delle prove. Il [secondo traguardo](risolutore.md)
sostituisce anche questo strumento con codice TALE. Per evitare un circolo,
il controllore elementare deve poter controllare la prova del risolutore
prima che la nuova generazione lo usi.

## Come parte il nucleo del compilatore

Su macOS arm64, dalla radice del progetto, esegui `make -j4 compilatore`
per verificare i contratti e costruire i programmi in parallelo.
Con `--compila` o `-o`, `talec` ricostruisce [avvio](../compilatore/avvio.tale) in una
cartella temporanea anche quando esistono i file in `build`.

Per osservare come [scorri](../compilatore/scorri.tale) tratta l’ultima
cifra dei due estremi, esegui

```sh
./build/compilatore/scorri -922337203685477580 55
./build/compilatore/scorri -922337203685477580 56
./build/compilatore/scorri -922337203685477580 -56
```

Il byte 55 rappresenta 7 e il byte 56 rappresenta 8. Il primo passo produce
−9223372036854775807. Il secondo restituisce il codice 1 per superamento.
Il terzo riceve la cifra con direzione negativa e produce −9223372036854775808.

### Come parte la compilazione sul Mac

1. Il comando legge [avvio.tale](../compilatore/avvio.tale). Le direttive
   `usa carattere`, `usa scorri` e `usa seleziona` indicano le tre funzioni che il
   [lettore dei moduli](../tale/moduli.py) rende private nell’unità di avvio.
   Il lettore e il codificatore di avvio in Python costruiscono il primo programma.
2. Z3 verifica `carattere`, `scorri` e `seleziona`, poi il corpo di `avvio` e il ciclo con il suo invariante. Il riscontro controlla l’immagine. Il comando
   firma il programma in una cartella temporanea e lo avvia una volta sola.
3. Il [lettore](../tale/modello.py) invia il modulo al primo nome. Riceve
   insieme gli intervalli degli identificatori e i risultati decimali.
   [Le direttive `usa`](../tale/moduli.py), le firme e il corpo conservano
   le coordinate del documento originale. Il
   [generatore](../tale/nativo.py) chiede anche a `seleziona` la codifica
   della scelta con segno `>` per due registri.
4. Sul [canale privato](../tale/canale.py) una posizione occupa quattro byte.
   La risposta contiene valore, stato e posizione assoluta su 64 bit ciascuno.
   La [descrizione del canale](lingua.md#una-scansione-di-byte) distingue
   caricamento, lettura, costante isolata e scelta dei registri.

Questa parte di TALE gira durante la compilazione. L’eseguibile consegnato
all’utente contiene il proprio calcolo e le sue funzioni. Il lettore degli
argomenti a esecuzione avviata usa ancora il codice macchina di ingresso.
Fuori da macOS arm64 restano disponibili le verifiche con il lettore Python.
Le [prove di avvio](../prove/test_avvio.py) osservano i dati realmente
scambiati e confrontano le immagini prima della firma. Una prova rilegge
anche i sorgenti del nucleo con il suo eseguibile e confronta l’albero,
gli obblighi e i byte del programma ricostruito con quelli del primo avvio.
Le [misure](prestazioni.md#quanto-costa-leggere-gli-identificatori-in-tale) separano
il tempo di lettura dal tempo fino alla firma.

### Dove finisce un identificatore?

Il lettore incontra la prima lettera e chiede a TALE le posizioni iniziale
e finale. Sono indici in byte a partire da zero. L’estremo finale è escluso.
Nel sorgente `x unità_2)` la risposta è `(2, 10)`. La parentesi occupa il byte
10 e sarà letta di nuovo. Se si scrive `à` come `a` e U+0300, la fine sale
a 11. Il nome normalizzato e la colonna della parentesi restano gli stessi.

La [funzione carattere](../compilatore/carattere.tale) riceve il byte e la
distanza dalla base. Il [ciclo](../compilatore/avvio.tale) verifica il primo
byte anche quando il nome occupa un solo carattere. La [prova per induzione](verifica.md#che-cosa-prova-il-lettore-del-compilatore)
distingue il primo byte, le continuazioni e il separatore respinto.
Su testo ASCII viaggiano direttamente i byte del file. Per il testo UTF-8
Python fornisce la classe Unicode dei casi speciali mantenendo inalterata
la lunghezza di ogni carattere. Python conserva anche NFC, le parole riservate,
i commenti e le colonne delle diagnosi.

Il [canale](../tale/comando.py) raggruppa le letture in una richiesta.
Il nucleo [emette un intervallo](../tale/lotto_nativo.py) quando riconosce
un nome o una costante. Spazi e separatori lasciano fermo il puntatore di
scrittura. L’inizio e l’ultimo byte consumato occupano due campi di 16 bit.
Così `leggi.identificatore(inizio)` restituisce `(base, fine)`, con la fine
esclusa, anche sul byte 65 535. Il lettore usa le origini degli intervalli
per accedere al nome successivo e riparte dallo stesso documento se serve
una lettura interna. Con `-9223372036854775808` una richiesta che salta il
meno deve segnalare il superamento del limite positivo.

Lo [stesso nucleo](../prove/test_avvio.py) rilegge i propri moduli e ricostruisce
albero, obblighi e immagine prima della firma. Le [misure](prestazioni.md#quanto-si-guadagna-inviando-solo-gli-intervalli)
confrontano anche i byte degli eseguibili firmati sui programmi di prova.

### Dove si decide il limite a 64 bit?

Il lettore riconosce l’inizio di una costante. La [scansione in TALE](../compilatore/avvio.tale)
legge il segno adiacente e decide dove finisce la sequenza ASCII. Se la prima
posizione è una cifra, `inizio` vale `base`. Dopo un segno vale `base + 1`.
La guardia protegge il caricamento e `accetta` lascia il separatore al lessico.
Con `x-1` il lettore distingue il meno binario dal segno della costante e
controlla che il valore positivo sia rappresentabile. Per le cifre Unicode
della forma storica Python normalizza le cifre prima della richiesta isolata.

Su ARM64 x25 punta al documento, x20 conserva la base assoluta, x23 la
lunghezza, x27 il primo byte, x24 la direzione, x26 l’indice, x19 il
prefisso e x21 il byte corrente. Il risultato passa in x0 e lo stato da
x21 a x1. x28 conserva il ritorno della chiamata scalare. La pila riserva
32 byte di controllo, 64 KiB di sorgente e fino a 1 MiB per i risultati con
16 byte di spazio allineato per il conteggio. Dopo il caricamento x22
punta alla prima posizione libera della risposta. Con una richiesta
singola resta zero. Per il blocco x2 contiene prima il marcatore decimale
e poi l’intervallo compresso. x20 avanza fino alla fine e al termine punta
al conteggio da inviare. x22 diventa la lunghezza da trasferire. Il
[protocollo degli intervalli](lingua.md#risposta-per-intervalli) usa quattro
byte per nome e sedici per costante, compreso il suo valore.
Il [riscontro indipendente](../tale/riscontro.py)
rilegge le espressioni del sorgente e le destinazioni dei salti prima della
firma. La [prova sui byte alterati](../prove/test_riscontro_scansione.py)
cambia anche l’indice del caricamento e la quantità consumata dal passo.

Il codice iniziale è 256 più il primo byte. `scorri` distingue meno (−1),
più (1), cifra da rileggere (2) e candidato a nome (0). Almeno una cifra
deve seguire il segno. Il ciclo applica il segno al codice ASCII.
TALE riconosce le cifre da 48 a 57 e tiene il prefisso
negativo o nullo. Prima di calcolare `prefisso * 10 - cifra` rifiuta i
prefissi minori di −922337203685477580. A parità di prefisso ammette 7
come ultima cifra positiva e 8 come ultima cifra negativa.

La clausola `conserva` tiene l’indice fra la base e la lunghezza e il prefisso
entro il limite del segno. Un prefisso positivo interrompe la lettura.
Il codice 1 indica il superamento e 2 un inizio errato o un segno isolato.
Il blocco `dimostra` del passo confronta la funzione privata con la ricorrenza
matematica `successivo == prefisso * 10 - (byte - 48)` per ogni cifra ammessa.
Per induzione, dopo zero cifre il prefisso vale zero e dopo ogni cifra valida
vale l’opposto del valore decimale dei byte consumati dopo il segno.
La clausola `diminuisce` prova che a ogni iterazione resta un byte in meno.
All’uscita con stato zero l’indice coincide con la lunghezza oppure
`fermato` è vero. Nel secondo caso il byte letto è fuori da 48…57 e
l’indice lo indica ancora. Poiché ogni passo ha consumato esattamente una
cifra, questo è il primo byte libero. Il segno determina il risultato. Le [prove di avvio](../prove/test_avvio.py) alterano
il trattamento dello zero e il limite positivo. Z3 respinge entrambe le versioni.

Per ripetere la verifica e leggere gli obblighi del ciclo, usa

```sh
./talec compilatore/avvio.tale --scansione --verifica
./talec compilatore/avvio.tale --scansione --piano
mkdir -p build
./talec compilatore/avvio.tale --obblighi build/avvio.smt2
z3 -smt2 build/avvio.smt2
```

Per ogni domanda serve una risposta `unsat`. Le [prove di lettura](../prove/test_lettura_coppie.py)
confrontano i valori con il primo avvio, comprese le posizioni degli errori.

[seleziona](../compilatore/seleziona.tale) codifica la singola istruzione
`CSEL x0, xVero, xFalso, GT`. Dopo un confronto con segno la macchina
sceglie il primo registro se il termine sinistro è maggiore del destro.
I registri ammessi vanno da 0 a 30 escluso il 18, riservato alla piattaforma.
La [prova nativa](../prove/test_seleziona.py) confronta la parola con
quella emessa per [massimo](../esempi/massimo.tale) e ripete il confronto
scambiando i parametri nella firma.

## Quale parte si può trasferire adesso?

Il [classificatore ASCII](../esempi/cifre.tale) distingue cifre, segni
e altri caratteri. Il legame `sia cifra = codice - 48` abbrevia l’espressione
usata nel ramo residuale di `esamina`. Per osservare le tre classi, esegui

```sh
printf '45\n48\n65\n' | ./talec esempi/cifre.tale --lotto -
```

Le righe contengono −2, 0 e −1. Ogni ingresso ricomincia da capo.
Nella [vista del sorgente](../prove/test_vista_decimale.py) `-0012)` letto
a partire da zero restituisce −12 e 5. La parentesi occupa il byte 5.
Il nucleo restituisce anche gli [intervalli degli identificatori](../prove/test_identificatori.py).
Il prossimo passo è riconoscere spazi, commenti e operatori in TALE.

| Capacità da aggiungere | Parte del compilatore da scrivere in TALE | Confronto che decide il passaggio |
| --- | --- | --- |
| Viste di intervalli e prestiti | Commenti, operatori e posizioni di riga | Valore e primo byte non consumato, compresi zeri iniziali e ingressi troncati |
| Alternative tipate, strutture, unioni e collezioni | Lettore di espressioni e risoluzione dei nomi | Stesso albero tipato secondo una rappresentazione documentata, con diagnosi nel punto corretto |
| Dipendenze fra moduli su più livelli, ricorsione giustificata e libreria fondamentale | Generazione degli obblighi e controllo delle derivazioni | Stesso enunciato con le stesse ipotesi, rifiuto di una prova riferita a un’altra dichiarazione |
| Blocchi, salti, disposizioni di memoria e scrittura di byte | Generatore e lettore indipendente dell’immagine nativa | Semantica preservata, codice alterato respinto, esecuzione osservata su macOS |
| File, argomenti ed errori del sistema | Comando completo con pubblicazione atomica | Un solo programma TALE costruisce e verifica il compilatore successivo |

Una parte promossa sostituisce il percorso precedente nel compilatore di
lavoro. Mantieni nella catena iniziale solo ciò che serve a ricostruirlo.
Dichiara le differenze di copertura se una tappa sa elaborare soltanto un
sottoinsieme. Evita una seconda grammatica dedicata al sorgente del compilatore.

## Quando possiamo dire che TALE si ricompila?

Siano S i sorgenti completi del compilatore e delle sue librerie, e A il
profilo iniziale necessario per compilarli. Il primo compilatore può essere
più lento e meno sofisticato. Deve però saper compilare tutti i costrutti
di S con la semantica specificata, anche in combinazioni nuove.

| Generazione futura | Costruzione | Cosa si controlla |
| --- | --- | --- |
| C₀ | Costruzione dell’avviatore da sorgenti e dipendenze dichiarate sul Mac pulito | Registro degli strumenti iniziali, licenze, versioni e ipotesi. Nessun eseguibile TALE richiesto in ingresso |
| C₁ | C₀ compila S nel profilo A | Il primo compilatore scritto in TALE compila un caso nuovo, rifiuta una garanzia falsa e sa compilare S |
| C₂ | C₁ compila S e le librerie dalla stessa fotografia dei sorgenti | Prima generazione ottenuta per autocompilazione. Rieseguire i controlli esterni e le prove native |
| C₃ | C₂ ripete la compilazione di S con le stesse regole e opzioni | Confronto byte per byte fra C₂ e C₃ prima della firma, poi verifica delle firme ed esecuzione di entrambe |

Le generazioni usano destinazioni e cartelle separate. Per eseguire un
compilatore su macOS si firma una copia dell’immagine previamente conservata.
Si confronta **l’intera immagine prima della firma**. Sono inclusi i comandi
di caricamento, i dati, le costanti, le librerie incorporate e il riempimento.
Una discrepanza richiede di individuare il primo passaggio divergente. È
vietato scartare byte differenti dopo aver osservato l’esito.

Ripetere da una seconda cartella senza risultati precedenti, poi su un secondo
Mac con lo stesso profilo. Per ogni passaggio registrare impronte di ingressi e
uscite, destinazione, opzioni, ipotesi, versioni e controlli eseguiti. Le
impronte facilitano il confronto fra macchine. Dove sono disponibili i file,
confrontare anche i byte. Una modifica intenzionale del compilatore deve
propagarsi alle generazioni interessate. Questa prova esclude che una copia
preconfezionata sia stata scambiata per una ricompilazione.

## Tre garanzie da tenere separate

**Autocompilazione.** C₁ legge e compila S. Se un programma Python continua
a interpretare una parte delle frasi o a emettere istruzioni per conto di C₁,
annotare precisamente la parte ancora ospitata. Per dichiarare la piena
autonomia, anche la verifica ordinaria deve poter procedere in TALE, con
un nucleo controllabile e nessuna dipendenza obbligatoria dall’ambiente Python.
Gli strumenti di sistema necessari alla firma rimangono nel profilo macOS.

**Riproducibilità.** C₂ e C₃ coincidono e una ricostruzione indipendente
ripete il confronto. Un errore condiviso può riprodursi perfettamente.
Una seconda catena iniziale indipendente permette di confrontare le costruzioni
anche quando il primo avviatore non è considerato affidabile.

**Correttezza del compilatore.** Un controllore separato verifica la prova
che le trasformazioni conservano il significato. Va controllato anche il
legame tra il compilatore provato e quello effettivamente avviato. Pubblicare
la base di fiducia di ogni generazione, compresi gli strumenti di avvio e
il [confine con macOS](catena.md). Questo è il criterio più forte dei tre.

## Esperienze da cui ricaviamo il metodo

- Le [generazioni di compilazione di Rust](https://rustc-dev-guide.rust-lang.org/building/bootstrapping/what-bootstrapping-does.html) mostrano perché occorre ricostruire insieme compilatore e libreria e distinguere la generazione distribuita da quella di controllo.
- [CakeML](https://cakeml.org/) collega la semantica del linguaggio al codice macchina e permette di studiare l’avvio di un compilatore verificato.
- La [definizione di costruzione riproducibile](https://reproducible-builds.org/docs/definition/) impone di specificare ambiente, sorgenti e prodotti confrontati.
- La [doppia compilazione con strumenti diversi](https://dwheeler.com/trusting-trust/) spiega come confrontare sorgente e binario sotto ipotesi di indipendenza da rendere esplicite.
