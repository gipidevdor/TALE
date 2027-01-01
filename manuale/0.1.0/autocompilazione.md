<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il compilatore scritto in TALE

**Il traguardo è un compilatore TALE scritto in TALE, capace di compilare
il proprio sorgente e di verificare le proprie trasformazioni.** Il primo
avvio deve riuscire su un Mac senza un compilatore TALE già installato.

Oggi [talec](../../talec) avvia il compilatore Python. Su macOS il generatore
emette direttamente le istruzioni AArch64 di un programma autonomo.
Per costruirlo, il compilatore usa anche Z3 e gli strumenti di firma di
macOS. Ogni modulo ammette una funzione pubblica e fino a quindici private.

Il compilatore scritto in TALE potrà ancora affidare a Z3 la ricerca delle
prove. Per raggiungere il [secondo traguardo](risolutore.md#prova-di-indipendenza-su-macos)
occorrerà riscrivere il risolutore in TALE. Potrà contribuire alla verifica
del proprio codice se un nucleo indipendente ne ricontrollerà le prove.

Per seguire una compilazione sul Mac, comincia dall’ultima cifra di un
intero. Segui il [lettore](lettore.md) fino alla [costruzione dell’albero](costruzione.md)
e controlla quali passi precedono la [firma del programma](catena.md).
Per verificare che il lettore sappia rileggersi, confronta le immagini
prodotte da tre generazioni prima della firma.

## Come parte il nucleo del compilatore

Su macOS arm64, dalla radice del progetto, esegui `make -j4 compilatore`
per verificare i contratti e costruire i programmi in parallelo.
Con `--compila` o `-o`, `talec` ricostruisce [avvio](../../compilatore/avvio.tale) in una
cartella temporanea anche quando esistono i file in `build`.

Per osservare come [scorri](../../compilatore/scorri.tale) tratta l’ultima
cifra dei due estremi, esegui

```sh
./build/compilatore/scorri -922337203685477580 55
./build/compilatore/scorri -922337203685477580 56
./build/compilatore/scorri -922337203685477580 -56
```

Il primo argomento conserva il prefisso con segno negativo o nullo.
Per il prefisso di cifre `922337203685477580` passa quindi
`-922337203685477580` sia che il numero finale inizi col meno, sia che
sia positivo. Il secondo
indica quale cifra aggiungere e con quale segno. Il codice ASCII 55
rappresenta la cifra 7, il 56 la cifra 8.

Con 55 il passo restituisce −9223372036854775807. Con 56 servirebbe
l’intero positivo 9223372036854775808, che supera il massimo di una unità.
Il passo segnala il superamento con il codice 1. Con −56 la stessa ultima
cifra appartiene a un numero negativo. Il risultato −9223372036854775808
è esattamente il minimo rappresentabile.

### Come parte la compilazione sul Mac

1. Il comando legge [avvio.tale](../../compilatore/avvio.tale). Le direttive
   `usa carattere`, `usa scorri`, `usa seleziona` e `usa separa` indicano le quattro funzioni che il
   [lettore dei moduli](../../tale/moduli.py) rende private nell’unità di avvio.
   Il lettore e il codificatore di avvio in Python costruiscono il primo programma.
2. Z3 verifica `carattere`, `scorri`, `seleziona` e `separa`, poi il corpo di
   `avvio` e l’invariante del suo ciclo. Dopo il riscontro dell’immagine,
   il comando firma il programma in una cartella temporanea e lo avvia
   una volta sola.
3. All’apertura di ciascun file il [lettore dei moduli](../../tale/moduli.py)
   invia al nucleo il testo completo. Riceve insieme gli intervalli dei nomi,
   le parole, i segni e i risultati decimali.
   [Le direttive `usa`](../../tale/moduli.py), le firme e il corpo conservano
   le coordinate del documento originale.
   Il [generatore](../../tale/nativo.py) affida a [operazioni](../../compilatore/operazioni.tale)
   la scelta dei [passi scalari](catena.md#come-si-traduce-un-espressione-scalare).
   Quando i due valori sono già nei registri, chiede a `seleziona`
   di codificare la scelta che segue il confronto con segno `>`.
4. Sul [canale privato](../../tale/canale.py) una posizione occupa quattro byte.
   La risposta contiene valore, stato e posizione assoluta su 64 bit ciascuno.
   La [descrizione del canale](scansione.md#il-canale-della-scansione) distingue
   caricamento, lettura, costante isolata e scelta dei registri.

Questi nuclei lavorano mentre compili. Quando avvii l’eseguibile così
ottenuto, il suo codice di ingresso legge gli argomenti e passa i valori
alle funzioni del programma. Su altre piattaforme puoi verificare i
sorgenti con il lettore Python.
Le [prove di avvio](../../prove/test_avvio.py) osservano i dati realmente
scambiati e confrontano le immagini prima della firma. Una prova rilegge
anche i sorgenti del nucleo con il suo eseguibile e confronta l’albero,
gli obblighi e i byte del programma ricostruito con quelli del primo avvio.
Le [misure](misure-scansione.md#quanto-costa-leggere-gli-identificatori-in-tale) separano
il tempo di lettura dal tempo fino alla firma.

### Dal confronto fra due interi alla scelta del registro

In [massimo](../../esempi/massimo.tale) i due valori da scegliere si trovano già
nei registri. Con il programma di selezione puoi controllare una delle parole
che il generatore inserisce nel [corpo ARM64](chiamate-arm64.md).

[seleziona](../../compilatore/seleziona.tale) codifica la singola istruzione
`CSEL x0, xVero, xFalso, GT`. Dopo un confronto con segno la macchina
sceglie il primo registro se il termine sinistro è maggiore del destro.
I registri ammessi vanno da 0 a 30 escluso il 18, riservato alla piattaforma.
La [prova nativa](../../prove/test_seleziona.py) confronta la parola con
quella emessa per [massimo](../../esempi/massimo.tale) e ripete il confronto
scambiando i parametri nella firma.

## Quale parte si può trasferire adesso?

Il [classificatore ASCII](../../esempi/cifre.tale) distingue cifre, segni
e altri caratteri. In `esamina` i primi due casi riconoscono i segni.
Nel ramo `altrimenti` si usa il legame `sia cifra = codice - 48` per
controllare se il valore è fra 0 e 9. Invia il meno, lo zero e la lettera A.

```sh
printf '45\n48\n65\n' | ./talec esempi/cifre.tale --lotto -
```

Il comando stampa −2, 0 e −1. Le righe sono indipendenti.

Nella [vista del sorgente](../../prove/test_vista_decimale.py) prova invece
a leggere `-0012)` dalla posizione zero. Il canale restituisce tre parole, −12, 0 e 5.
La prima è il valore, la seconda lo stato di successo e la terza la posizione della parentesi,
che il lettore deve ancora consumare.

Il nucleo restituisce anche gli [intervalli degli identificatori](../../prove/test_identificatori.py)
e il [codice delle parole complete](lettore.md#chi-riconosce-le-parole-chiave).
TALE riconosce [spazi, commenti e operatori](lettore.md#chi-decide-se-una-barra-apre-un-commento).
Il nucleo calcola anche le [coordinate](lettore.md#in-quale-punto-inizia-la-diagnosi).
Il [passo Unicode](lettore.md#chi-prepara-il-testo-nfc) ricompone i nomi. TALE assegna
la [precedenza e il livello minimo a destra](costruzione.md#come-si-raggruppano-le-espressioni)
agli operatori infissi moderni e determina i [nodi degli operatori espliciti](costruzione.md#chi-costruisce-i-nodi-degli-operatori).
TALE sceglie anche [come leggere gli atomi](costruzione.md#come-inizia-un-espressione) e
produce i [nodi impliciti](costruzione.md#da-dove-vengono-i-nodi-impliciti).
[Richieste](costruzione.md#come-si-preparano-i-comandi) calcola le posizioni e le arità.
[Arena](costruzione.md#dove-si-conservano-le-espressioni) dispone sul nastro i nodi e gli archi.
Per seguire una nuova funzione dal sorgente alla firma resta da portare
in TALE il codice che raccoglie gli eventi, controlla le risposte e offre
le viste sui nodi. Occorre anche conservare la posizione del lettore,
gestire i legami, espandere i tipi ed eseguire i controlli semantici.
La tabella indica come verificare ciascun trasferimento.

| Capacità da aggiungere | Parte del compilatore da scrivere in TALE | Confronto che decide il passaggio |
| --- | --- | --- |
| Viste di intervalli e prestiti | Lettura di una vista senza copiare il corpo | Valore e primo byte non consumato, compresi zeri iniziali e ingressi troncati |
| Alternative tipate, strutture, unioni e collezioni | Lettore di espressioni e risoluzione dei nomi | Stesso albero tipato secondo una rappresentazione documentata, con diagnosi nel punto corretto |
| Dipendenze fra moduli su più livelli, ricorsione giustificata e libreria fondamentale | Generazione degli obblighi e controllo delle derivazioni | Stesso enunciato con le stesse ipotesi, rifiuto di una prova riferita a un’altra dichiarazione |
| [Operazioni scalari](catena.md#come-si-traduce-un-espressione-scalare) | Trasferire a TALE la visita dell’albero e il calcolo della disponibilità dei parametri che oggi precedono [la scelta in TALE](../../compilatore/operazioni.tale) | Stessi passi, ordine dei rami e immagini prima della firma, anche con chiamate annidate |
| Blocchi, salti, disposizioni di memoria e scrittura di byte | Generatore e lettore indipendente dell’immagine nativa | Semantica preservata, codice alterato respinto, esecuzione osservata su macOS |
| File, argomenti ed errori del sistema | Comando completo con pubblicazione atomica | Un solo programma TALE costruisce e verifica il compilatore successivo |

Quando una parte supera il confronto, usala al posto della versione precedente
nel compilatore di lavoro. Conserva nella catena di avvio ciò che occorre per
ricostruire il compilatore. Se una generazione legge solo un sottoinsieme
della lingua, specifica quali costrutti ammette. Usa la stessa grammatica
per il compilatore e per i programmi che scrivono gli utenti.

## Come si ricostruiscono tre generazioni del lettore?

Su macOS arm64 esegui `make rilettura`. Il [controllo](../../tale/generazioni.py)
copia una sola volta i sorgenti di `compilatore/` in una cartella privata.
Ogni generazione lavora sulla stessa copia.

1. Il lettore iniziale costruisce la prima serie di eseguibili.
2. Il lettore firmato della prima generazione legge gli stessi sorgenti.
   La funzione `operazioni` della prima generazione sceglie i passi scalari
   anche durante la ricostruzione di `operazioni`. Il nucleo `seleziona`
   codifica la scelta fra registri.
3. La terza generazione ripete il lavoro usando gli eseguibili della seconda.

I canali restano separati. Un solo lavoro alla volta usa il documento attivo
e i registri della generazione precedente.

Per ogni nucleo confrontiamo il materiale sorgente, compresi i moduli
importati, l’albero con le coordinate, il testo degli obblighi, il piano
del riscontro e tutti i byte dell’eseguibile prima della firma. Una differenza
interrompe la costruzione. Ogni immagine passa inoltre per dimostrazione,
riscontro indipendente, firma locale e verifica della firma. L’ingresso
Unicode con accenti fuori ordine attiva anche i nastri facoltativi. Le
sette funzioni ausiliarie vengono compilate anche come programmi separati
e confrontate con l’interprete su una riga ciascuna.

Ogni generazione compila, firma ed esegue anche una funzione nuova che
sceglie il maggiore di due interi. Il controllo registra la richiesta
effettiva al selettore e confronta l’immagine prima della firma. Esegue
entrambi i rami, il caso di uguaglianza e i due estremi a 64 bit. Poi
sostituisce `>` con `<`. Il verificatore deve trovare una coppia di ingressi
che smentisca la garanzia. Un esito inconcluso interrompe anche questa prova
negativa.

La [prova negativa](../../prove/test_generazioni.py) cambia un’importazione,
un obbligo, una voce del piano e un byte dell’immagine. Controlla anche che
il sistema respinga una generazione incompleta.

Il confronto copre i nuclei del lettore e la selezione delle operazioni
scalari. Python coordina ancora i passaggi, genera le formule e completa
le immagini. Z3 decide gli obblighi.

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

Usa una cartella e una destinazione distinta per ogni generazione.
Conserva l’immagine appena prodotta e firmane una copia per eseguirla su macOS.
Confronta **l’intera immagine prima della firma**. Il confronto include
comandi di caricamento, dati, costanti, librerie incorporate e byte di
riempimento. Se cambia un byte, cerca il primo passaggio in cui i due
percorsi divergono. Il criterio di confronto deve restare quello fissato
prima di osservare l’esito.

Ripeti la costruzione da una seconda cartella vuota e poi su un secondo Mac
con lo stesso profilo. A ogni passaggio registra le impronte di ingressi e
uscite, la destinazione, le opzioni, le ipotesi, le versioni e i controlli
eseguiti. Le impronte facilitano il confronto fra macchine. Quando hai entrambi
i file, confronta anche i byte.

Per verificare che sia avvenuta davvero una ricompilazione, modifica
intenzionalmente il compilatore e osserva se la modifica si propaga alle
generazioni interessate. Una copia preconfezionata fallirebbe questo controllo.

### Come distinguere un punto fisso da una copia?

**Criterio R1.** Scegli una costante usata nel testo di una diagnosi del
compilatore e cambia una sola parola, mantenendo valido il sorgente. Fissa
prima un file che raggiunge proprio quella diagnosi. Se compili con C₁ il
sorgente modificato, il nuovo C₂ deve emettere la nuova parola sul file
scelto. Ripeti il controllo con C₃. Ricompila anche il sorgente originario
e ritrova la diagnosi precedente. Se modifichi soltanto un commento, il
compilatore può generare gli stessi byte in entrambe le versioni.

Questa prova si applica al compilatore completo. Nel percorso attuale
[la variazione della guardia](#come-si-ricostruiscono-tre-generazioni-del-lettore)
controlla una proprietà più circoscritta. Il verificatore deve fermarsi sulla
garanzia falsa prima che il programma alterato possa diventare un nuovo
strumento della generazione successiva.

## Tre garanzie da tenere separate

**Autocompilazione.** C₁ legge e compila S. Se un programma Python continua
a interpretare una parte del sorgente o a emettere istruzioni per conto di C₁,
indica con precisione quali operazioni esegue. Per dichiarare la piena
autonomia, anche la verifica ordinaria deve poter procedere in TALE, con
un nucleo controllabile e nessuna dipendenza obbligatoria dall’ambiente Python.
Gli strumenti di sistema necessari alla firma rimangono nel profilo macOS.

**Riproducibilità.** C₂ e C₃ coincidono e una ricostruzione indipendente
ripete il confronto. Un errore condiviso può riprodursi perfettamente.
Una seconda catena iniziale indipendente permette di confrontare le costruzioni
anche quando il primo avviatore non è considerato affidabile.

**Correttezza del compilatore.** Un controllore indipendente verifica
la dimostrazione che ogni trasformazione preserva il significato del programma.
Verifica anche che il compilatore eseguito corrisponda a quello oggetto della
prova. Per ciascuna generazione dichiara da quali strumenti e ipotesi dipende
il risultato, compresi gli strumenti di avvio e il [confine con macOS](catena.md).
Questo è il criterio più forte dei tre.

## Esperienze da cui ricaviamo il metodo

- Le [generazioni di compilazione di Rust](https://rustc-dev-guide.rust-lang.org/building/bootstrapping/what-bootstrapping-does.html) mostrano perché occorre ricostruire insieme compilatore e libreria e distinguere la generazione distribuita da quella di controllo.
- [CakeML](https://cakeml.org/) collega la semantica del linguaggio al codice macchina e permette di studiare l’avvio di un compilatore verificato.
- La [definizione di costruzione riproducibile](https://reproducible-builds.org/docs/definition/) impone di specificare ambiente, sorgenti e prodotti confrontati.
- La [doppia compilazione con strumenti diversi](https://dwheeler.com/trusting-trust/) spiega come confrontare sorgente e binario sotto ipotesi di indipendenza da rendere esplicite.
