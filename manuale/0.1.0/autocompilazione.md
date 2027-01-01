<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il compilatore scritto in TALE

**Il traguardo è un compilatore TALE scritto in TALE, capace di compilare
il proprio sorgente e di verificare le proprie trasformazioni.** Il primo
avvio deve riuscire su un Mac senza un compilatore TALE già installato.

Oggi [talec](../../talec) avvia un compilatore scritto in Python. Il generatore
scrive istruzioni AArch64 direttamente. È già possibile produrre un programma
autonomo. Il compilatore dipende ancora da Python, Z3 e dagli strumenti
di firma di macOS. Ogni modulo ha un ingresso pubblico e fino a quindici funzioni private.

Questo è il primo dei due traguardi. Un compilatore in TALE può ancora
chiedere aiuto a Z3 per la ricerca delle prove. Il [secondo traguardo](risolutore.md)
sostituisce anche questo strumento con codice TALE. Per evitare un circolo,
il controllore elementare deve poter controllare la prova del risolutore
prima che la nuova generazione lo usi.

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

Il byte 55 rappresenta 7 e il byte 56 rappresenta 8. Il primo passo produce
−9223372036854775807. Il secondo restituisce il codice 1 per superamento.
Il terzo riceve la cifra con direzione negativa e produce −9223372036854775808.

### Come parte la compilazione sul Mac

1. Il comando legge [avvio.tale](../../compilatore/avvio.tale). Le direttive
   `usa carattere`, `usa scorri`, `usa seleziona` e `usa separa` indicano le quattro funzioni che il
   [lettore dei moduli](../../tale/moduli.py) rende private nell’unità di avvio.
   Il lettore e il codificatore di avvio in Python costruiscono il primo programma.
2. Z3 verifica `carattere`, `scorri`, `seleziona` e `separa`, poi il corpo di `avvio` e il ciclo con il suo invariante. Il riscontro controlla l’immagine. Il comando
   firma il programma in una cartella temporanea e lo avvia una volta sola.
3. All’apertura di ciascun file il [lettore dei moduli](../../tale/moduli.py)
   invia al nucleo il testo completo. Riceve insieme gli intervalli dei nomi,
   le parole, i segni e i risultati decimali.
   [Le direttive `usa`](../../tale/moduli.py), le firme e il corpo conservano
   le coordinate del documento originale. Il
   [generatore](../../tale/nativo.py) affida a [operazioni](../../compilatore/operazioni.tale)
   la scelta dei [passi scalari](catena.md#come-si-traduce-un-espressione-scalare)
   e chiede a `seleziona` la codifica
   della scelta con segno `>` per due registri.
4. Sul [canale privato](../../tale/canale.py) una posizione occupa quattro byte.
   La risposta contiene valore, stato e posizione assoluta su 64 bit ciascuno.
   La [descrizione del canale](scansione.md#sommare-i-byte) distingue
   caricamento, lettura, costante isolata e scelta dei registri.

Questa parte di TALE gira durante la compilazione. L’eseguibile consegnato
all’utente contiene il proprio calcolo e le sue funzioni. Il lettore degli
argomenti a esecuzione avviata usa ancora il codice macchina di ingresso.
Fuori da macOS arm64 restano disponibili le verifiche con il lettore Python.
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
e altri caratteri. Il legame `sia cifra = codice - 48` abbrevia l’espressione
usata nel ramo residuale di `esamina`. Per osservare le tre classi, esegui

```sh
printf '45\n48\n65\n' | ./talec esempi/cifre.tale --lotto -
```

Le righe contengono −2, 0 e −1. Ogni ingresso ricomincia da capo.
Nella [vista del sorgente](../../prove/test_vista_decimale.py) `-0012)` letto
a partire da zero restituisce −12 e 5. La parentesi occupa il byte 5.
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
Restano da trasferire la raccolta degli eventi,
il controllo delle risposte, le viste sui nodi, la posizione del lettore,
la gestione dei legami, l’espansione
dei tipi e i controlli semantici successivi.

| Capacità da aggiungere | Parte del compilatore da scrivere in TALE | Confronto che decide il passaggio |
| --- | --- | --- |
| Viste di intervalli e prestiti | Lettura di una vista senza copiare il corpo | Valore e primo byte non consumato, compresi zeri iniziali e ingressi troncati |
| Alternative tipate, strutture, unioni e collezioni | Lettore di espressioni e risoluzione dei nomi | Stesso albero tipato secondo una rappresentazione documentata, con diagnosi nel punto corretto |
| Dipendenze fra moduli su più livelli, ricorsione giustificata e libreria fondamentale | Generazione degli obblighi e controllo delle derivazioni | Stesso enunciato con le stesse ipotesi, rifiuto di una prova riferita a un’altra dichiarazione |
| [Operazioni scalari](catena.md#come-si-traduce-un-espressione-scalare) | Trasferire a TALE la visita dell’albero e il calcolo della disponibilità dei parametri che oggi precedono [la scelta in TALE](../../compilatore/operazioni.tale) | Stessi passi, ordine dei rami e immagini prima della firma, anche con chiamate annidate |
| Blocchi, salti, disposizioni di memoria e scrittura di byte | Generatore e lettore indipendente dell’immagine nativa | Semantica preservata, codice alterato respinto, esecuzione osservata su macOS |
| File, argomenti ed errori del sistema | Comando completo con pubblicazione atomica | Un solo programma TALE costruisce e verifica il compilatore successivo |

Una parte promossa sostituisce il percorso precedente nel compilatore di
lavoro. Mantieni nella catena iniziale solo ciò che serve a ricostruirlo.
Dichiara le differenze di copertura se una tappa sa elaborare soltanto un
sottoinsieme. Evita una seconda grammatica dedicata al sorgente del compilatore.

## Come si ricostruiscono tre generazioni del lettore?

Su macOS arm64 esegui `make rilettura`. Il [controllo](../../tale/generazioni.py)
copia una volta i sorgenti di `compilatore/` in una cartella privata.
Costruisce la prima serie con la grammatica iniziale. La seconda usa il
lettore firmato della prima e affida a `operazioni` della prima la selezione
dei passi scalari, anche per ricostruire `operazioni` stesso. Il nucleo
`seleziona` codifica la scelta fra registri. La terza usa i programmi della seconda.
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
entrambi i rami, il caso di uguaglianza e i due estremi a 64 bit. Sostituendo
`>` con `<` pretende una garanzia violata con controesempio. Un esito
inconcluso interrompe anche questa prova negativa.

La [prova negativa](../../prove/test_generazioni.py) cambia un’importazione,
un obbligo, una voce del piano e un byte dell’immagine. Controlla anche che
una generazione incompleta venga respinta. Il confronto copre i nuclei del
lettore e la selezione delle operazioni scalari. Python continua a coordinare i passaggi, a generare le formule e
a completare le immagini. Z3 decide gli obblighi.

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
