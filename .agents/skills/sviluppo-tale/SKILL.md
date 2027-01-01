---
name: sviluppo-tale
description: Usa questa skill per ogni incarico sul linguaggio TALE, anche senza citarlo quando lavori nel suo repository. Copre sviluppo, diagnosi, revisione, prove, documentazione, prestazioni Apple Silicon e autocompilazione. Riconosci anche talec, file .tale e richieste come «continua dal prossimo passo» nel contesto di TALE.
---

# Sviluppare TALE

Lavora in italiano. Usa come fonte la copia del progetto in
`.agents/skills/sviluppo-tale/SKILL.md` se disponibile. Applica le regole
di `AGENTS.md` dalla radice. Se hai solo una chat, chiedi i file o gli
esiti strettamente necessari e distingui le prove proposte da quelle eseguite.

Per scrivere o correggere un programma con il linguaggio disponibile,
segui anche [programma-tale](../programma-tale/SKILL.md).

## Trova la prova che decide la modifica

1. Leggi `git status -sb` e identifica le modifiche già presenti. In parallelo
   cerca la proprietà in `manuale/0.1.0/progetto.md`, nei sorgenti e nelle prove.
   Per «continua», verifica il primo passo aperto sul codice attuale.
   Se l'esempio indicato è già accettato, prova il suo caso limite prima
   di scegliere il passo successivo.
2. Esprimi il risultato atteso con un ingresso ammesso e una sola variazione
   che lo smentirebbe. Riproduci entrambi con `./talec` in una cartella
   temporanea privata. Per una revisione usa il caso per verificare il rilievo.
   Per la sola redazione controlla i riferimenti e i comandi interessati.
   Scrivi le guide tematiche nei capitoli di `manuale/0.1.0/` e registra ogni
   capitolo in `manuale/0.1.0/indice.json`. Per le Pages usa l’[ambiente del manuale](../../../manuale/0.1.0/sviluppo.md#comporre-il-manuale).
   Esegui `build/venv-manuale/bin/python -B manuale/verifica.py` per controllare
   produzioni, voci dell’indice, programmi e diagnosi di rifiuto, poi
   `build/venv-manuale/bin/python -B manuale/genera.py` per i rimandi interni.
3. Riusa la prova esistente più vicina. Dalla radice esegui
   `python3 -B .agents/skills/sviluppo-tale/scripts/prova.py` per vedere
   quali prove importano direttamente i moduli modificati, quali sono cambiate
   e quali citano i sorgenti TALE cambiati, inclusi quelli nuovi.
   Se ci sono lavori sovrapposti, indica
   solo i tuoi percorsi dopo il comando, ad esempio `tale/dimostra.py`.
   Aggiungi `--esegui` per avviare i file selezionati. Dopo la prima correzione
   o se manca il caso atteso, aggiungi `--estendi` per seguire gli import indiretti
   e le direttive `usa`. Per `compilatore/seleziona.tale` includi così anche
   le prove di `compilatore/avvio.tale` come `prove/test_flusso.py`.
   Per esempio, da `tale/registri.py` raggiungi anche `prove/test_chiamate_native.py`
   attraverso il riscontro e il generatore. Per i processi esterni usa la
   tabella di `AGENTS.md`. Il selettore riconosce anche le stringhe `talec`
   e `./talec` come dipendenze di `tale/comando.py`. Per isolare un solo caso usa
   `python3 -B -m unittest discover -s prove -p 'test_dimostrazioni.py' -k garanzia_condizionata -v`.
   Verifica che il caso sia stato eseguito e abbia osservato la causa prevista.
   Togli il filtro dopo la correzione. Per la consegna applica tutti
   i controlli previsti da `AGENTS.md`, incluso `make prova` per il codice.

## Riduci il lavoro da ripetere

- Per gli indici variabili esegui
  `python3 -B -m unittest -v prove.test_indici_viste prove.test_finestra_nativa`.
  Confronta `./talec esempi/finestra.tale --piano` con le prove di copertura
  e di uguaglianza di ciascun indice. Ometti un ingresso e scambia due celle
  dello stesso valore. Entrambe le alterazioni devono bloccare la firma.
- Per le viste fra funzioni esegui
  `python3 -B -m unittest -v prove.test_firme_viste prove.test_effetti_viste prove.test_durate prove.test_viste_native`.
  Controlla `./talec esempi/viste.tale --piano | z3 -in -smt2`. Cambia l’origine
  a parità di intervallo e verifica anche la durata di una vista temporanea
  usata nella garanzia. Confronta la firma precedente dopo un rifiuto.
- Per i blocchi locali esegui
  `python3 -B -m unittest -v prove.test_blocchi prove.test_prestiti prove.test_memoria_locale prove.test_memoria_locale_nativa`.
  Verifica `./talec esempi/prestito.tale --piano` con Z3.
  Una vista derivata conserva la madre fino all’ultimo uso sul proprio percorso.
  Altera la scrittura visibile in un solo ramo. Controlla che il rifiuto
  preservi la firma precedente anche per una scrittura senza lettori.
  Confronta il testo ARM64 con l’espressione scalare diretta.
- Per la ricorsione in coda esegui
  `python3 -B -m unittest -v prove.test_ricorsione prove.test_coda_nativa prove.test_riscontro_coda`.
  La misura costante deve fallire prima dell'ipotesi induttiva. Un salto
  con collegamento al posto della ripresa deve impedire la firma.
- Per gli alberi binari senza capienza esegui
  `python3 -B -m unittest -v prove.test_induzione_alberi prove.test_alberi_nativi prove.test_memoria_alberi prove.test_riscontro_alberi`.
  Prova entrambi i versi di sbilanciamento a 10 001 livelli, la discesa
  sui due figli e il rifiuto di un ingresso troncato.
- Per strutture e varianti nelle chiamate ricorsive esegui
  `python3 -B -m unittest -v prove.test_ricorsione_composta prove.test_induzione_composti prove.test_riscontro_ricorsivi_composti`.
  Confronta interprete e binario di consegna a 0, 1 e 2 passi. La scrittura
  dell’indice nel caso base deve conservare il codice ancora da leggere.
  Una misura invariata in un solo verso o la copia di un campo sopra i
  parametri del padre deve bloccare la firma.
- Per più risultati composti nello stesso passo aggiungi `prove.test_fratelli_nativi`.
  Confronta `turni(7)` nei due percorsi e attendi `7 49`. Altera soltanto
  il terzo richiamo e verifica che abbia un obbligo di discesa proprio.
  Una parola del secondo figlio sopra il primo deve bloccare la firma.
  Riutilizzare due campi dello stesso legame deve conservare una sola visita.
- Per guardie o argomenti che leggono un esito ricorsivo esegui
  `python3 -B -m unittest -v prove.test_induzione_percorsi prove.test_fratelli_condizionali_nativi prove.test_riscontro_percorsi prove.test_ricorsione_composta`.
  Confronta gradini a 0, 1, 2 e 7. A 1 salta la seconda visita e anche il
  calcolo del suo argomento. Il salto invertito, la lettura di un campo
  futuro e il calcolo anticipato di una somma fuori limite devono bloccare la firma.
- Per richiami nella guardia o nel caso base esegui
  `python3 -B -m unittest -v prove.test_induzione_guardie`.
  Un piano che salta una visita con risultato zero deve essere respinto.
  Con `prove.test_ricorsione` controlla che `azzera` in coda accetti ancora
  il minimo intero con misura matematica 2⁶³.
  Per cornici estese controlla `prove.test_ricorsione_composta`,
  `prove.test_cornici_grandi_native` e `prove.test_riscontro_cornici_grandi`.
  Altera il passo di 4096 byte e la lettura oltre la parola 4095.
  Il lettore deve respingere entrambe le immagini prima della firma.
- Per firme di lunghezze diverse esegui
  `python3 -B -m unittest -v prove.test_firme_miste prove.test_induzione_firme prove.test_firme_native prove.test_riscontro_firme`.
  Dimostra la discesa nei due versi. Controlla che la fase selezioni la firma
  del padre e che la cornice basti alla massima somma locale di parametri e
  figli. Una lettura alterata deve impedire la firma e un lotto errato deve
  essere rifiutato per intero.
- Per tre o quattro interi e misure calcolate esegui
  `python3 -B -m unittest -v prove.test_misure prove.test_induzione_misure prove.test_riscontro_misure prove.test_ingresso_nativo`.
  Confronta la riserva di segmento su 999998 e 1000000 con quella su 0 e 2.
  Un limite calcolato sul primo dato e la perdita del quarto dato fra fratelli
  devono impedire la firma.
- Per una funzione pubblica che delega il calcolo ricorsivo esegui
  `python3 -B -m unittest -v prove.test_induzione_ingresso prove.test_ingresso_nativo prove.test_riscontro_ingresso prove.test_argomenti_ricorsivi prove.test_gruppi`.
  Un ingresso fuori dal dominio della privata deve dare un controesempio.
  A parità di precondizione confronta i byte con la versione diretta.
- Per la ricorsione reciproca o più di due chiamate per passo esegui
  `python3 -B -m unittest -v prove.test_gruppi prove.test_induzione_gruppi prove.test_gruppi_nativi prove.test_riscontro_gruppi`.
  Confronta le destinazioni a parità di argomento, il terzo risultato e il
  passaggio da tre a quattro chiamate che porta la cornice da 32 a 48 byte.
  Una garanzia privata falsa o una fase alterata deve impedire la firma.
- Per le chiamate fuori coda esegui
  `python3 -B -m unittest -v prove.test_ricorsione_espressioni prove.test_accumula prove.test_accumulazione_nativa prove.test_sospese prove.test_sospese_native prove.test_riscontro_sospese`.
  Controlla il caso n = 1 di Fibonacci e il rifiuto prima della firma
  se cambia la guardia che protegge una lettura.
- Per la ricorsione strutturale senza capienza esegui
  `python3 -B -m unittest -v prove.test_catene prove.test_catene_native prove.test_riscontro_catene`.
  La lista di 10 001 nodi deve entrare, la chiamata sul dato intero deve
  fallire e la riga troncata deve annullare il lotto.
- Per una variante ricorsiva con capienza dichiarata, esegui
  `python3 -B -m unittest -v prove.test_ricorsivi`. L'ottavo nodo di
  `esempi/lista.tale` deve entrare e il nono deve produrre un controesempio
  anche con tutte le teste a zero. Una coda inattiva non nulla deve far
  rifiutare l'intero lotto, senza stampare nemmeno le righe valide precedenti.
- Per parole aggiuntive e lotti composti controlla
  `python3 -B -m unittest -v prove.test_ampi prove.test_lotto_composti`.
  La copia di 128 parole deve conservare anche l'ultima. Una riga con un
  indice impossibile in un blocco successivo deve indicare la riga esatta.
- Se cambia una firma composta o l’ordine dei campi, esegui
  `python3 -B -m unittest -v prove.test_pubblici prove.test_riscontro_composti`.
  Nell’eseguibile di `esempi/esito.tale` gli ingressi `0 1` e `0 0` devono dare rispettivamente
  `0 0` e `1 0`. L’ingresso `0 2` deve uscire con codice 65 e senza risultati.
  La prova sul contratto indebolito deve trovare un controesempio nel chiamante.

- Per gli intervalli nelle firme esegui `python3 -B -m unittest -v prove.test_raffinamenti`.
  Con `python3 -B -m tale.nucleo esempi/restanti.tale esempi/restanti.prova`
  ricontrolla i due estremi senza Z3. In una copia cambia il testimone da
  `0 0` a `0 1`: entrambi i numeri sono rappresentabili ma la coppia
  viola il dominio. Cambia poi solo l’ultima somma in `somma 1 0 0 0`.
  Il nucleo deve rifiutare anche questa prova con testimone valido.
- Se cambia il nucleo aritmetico, esegui `python3 -B -m unittest -v prove.test_nucleo`.
  Controlla `esempi/quadrato.prova` senza Z3. In una copia alza a 3037000500
  il massimo di `quadrato` e usa `python3 -B -m tale.nucleo copia.tale --controesempio 3037000500`.
  Il valore precedente deve essere respinto come controesempio. Su un dominio
  simmetrico sostituisci solo il secondo fattore con il suo opposto e verifica
  il rifiuto della regola `quadrato` anche a parità di intervalli.
- Per `ordine 1` esegui `python3 -B -m unittest -v prove.test_massimo prove.test_ordine_concreto`.
  Con `python3 -B -m tale.nucleo esempi/massimo.tale --genera-ordine` confronta
  l’uscita con `esempi/massimo.prova`. Inverti la guardia in una copia privata.
  La ricerca deve lasciare vuota l’uscita ordinaria e `--controesempio 1 0`
  deve confermare la prima garanzia violata. Togli solo la parità nella
  disgiunzione di `prove.test_ordine_concreto` e controlla il rifiuto di `insieme`.
- Se passa una promessa falsa, controlla prima che il contratto escluda
  il risultato errato. Usa l'esperimento sulla funzione a gradini in `manuale/0.1.0/sviluppo.md`.
  Distingui sempre controesempio, dominio vuoto, esito inconcluso ed errore
  dello strumento. Una prova inconclusa blocca la firma.
- Se cambia la durata di una sessione Z3, esegui
  `python3 -B -m unittest -v prove.test_dimostrazioni prove.test_precedenza`.
  Confronta gli obblighi di `quadrato` e `precedenza` a processi separati e
  nella sessione. Una risposta `unknown` sull’ultima garanzia deve impedire
  la firma anche dopo un testimone valido.
- Se cambia un operatore infisso, esegui
  `python3 -B -m unittest -v prove.test_precedenza prove.test_ripeti`.
  Controlla che il lotto di `compilatore/precedenza.tale` coincida con il primo
  avvio su entrambe le parole. Altera solo il minimo destro di `implica`
  da 0 a 1: la prova deve rifiutare la garanzia e il lettore deve respingere
  il lotto alterato. Verifica anche che `10 - 3 - 2` valga 5.
- Se cambia la costruzione dei nodi degli operatori, esegui
  `python3 -B -m unittest -v prove.test_nodi prove.test_avvio`.
  Con `105 109 1 2` attendi `110 1 0 111 -1 2`. Sostituire −1 con 1 deve
  produrre un controesempio nel sorgente e fermare il lettore nel lotto.
  Confronta albero, obblighi e immagine di `nodi.tale` prima della firma
  dopo la rilettura con il nucleo nativo.
- Se cambia la lettura degli atomi o la riduzione di una forma implicita, esegui
  `python3 -B -m unittest -v prove.test_atomi prove.test_impliciti prove.test_avvio prove.test_equivalenza_espressioni`.
  Confronta `49 0 2` e `49 0 0` in `atomi.tale`: attendi `8 0` e `6 6`.
  Con `5 1 2 3 4` in `impliciti.tale` attendi `61 1 2 0 63 -1 3 4`.
  Abbassare il livello del meno a 4 o scambiare i due rami deve bloccare
  sia la verifica del sorgente alterato sia la lettura della risposta alterata.
  Su più sorgenti nello stesso `strumenti()` conta un solo lotto di 1134 righe
  per gli atomi e uno di sette per gli impliciti. Tronca l’ultima riga e
  verifica che anche la prima sia inutilizzabile. Due casi di `esamina`
  devono mantenere rami e origini distinti. Per lo scambio breve esegui anche
  `prove.test_canale` con invio e risposta spezzati.
- Per la scelta dei nomi e il consumo delle parole esegui
  `python3 -B -m unittest -v prove.test_ruoli prove.test_delimitatori prove.test_avvio prove.test_equivalenza_espressioni`.
  Controlla che un parametro nasconda un legame e lasci visibile il predicato.
  Su più letture nella stessa sessione attendi un solo lotto di 256 righe per
  i ruoli e 96 per i delimitatori. Altera un solo campo della risposta:
  anche una diagnosi diversa a parità di passo deve fermare il lettore.
- Se cambia la lettura delle firme o delle espressioni esegui
  `python3 -B -m unittest -v prove.test_fasi prove.test_rilettura_fasi prove.test_confini prove.test_confini_lettore`.
  Dopo `diminuisce` la prima garanzia è obbligatoria. Il passo
  `2 4 0 0` di `fasi.tale` deve dare `6 2` lasciando intatta la parola.
  Una graffa interna non può chiudere il corpo esterno.
- Se un canale viene costruito alla prima richiesta, esegui da solo
  `python3 -B -m unittest prove.test_unicode.Unicode.test_il_passo_rilegge_se_stesso_e_ricostruisce_il_lotto`.
  La prima lettura deve preparare anche i canali necessari alle due successive,
  che bloccano la normalizzazione Python.
- Se cambi il passaggio da un lettore al successivo, esegui `make rilettura`
  e `python3 -B -m unittest -v prove.test_generazioni`. Ogni sorgente di
  `compilatore/` deve produrre la stessa immagine intera prima della firma
  in tre generazioni. Cambia un solo byte o una dipendenza privata e attendi
  il rifiuto prima di pubblicare la nuova immagine.
- Per la memoria dell’albero esegui
  `python3 -B -m unittest -v prove.test_richieste prove.test_arena prove.test_arena_lettore prove.test_avvio prove.test_riscontro_nastro`.
  In `richieste.tale` scambia la colonna con la riga nel calcolo della posizione.
  La garanzia deve fallire. Scambia due figli validi nella risposta del nucleo
  e verifica che il lettore si fermi prima di inviare i comandi ad `arena`.
  Controlla che i due usi di `y` in `sia y = x + 1` seguito da `y + y`
  condividano lo stesso nodo. Altera un arco e attendi il rifiuto del lettore.
- Se una scansione cambia, verifica `./talec compilatore/avvio.tale --scansione --piano`.
  Il piano deve comprendere la scansione dei byte. Esegui
  `python3 -B -m unittest -v prove.test_invariante prove.test_riscontro_scansione prove.test_vista_decimale prove.test_identificatori`.
  Con `accetta` controlla anche la posizione in byte dopo un nome in forma
  decomposta e la ripresa dal separatore nella stessa vista. Con
  `python3 -B -m unittest -v prove.test_intervalli` controlla la risposta
  vuota e i quattro byte del nome sul limite di 65 536 byte. Un separatore
  senza intervallo deve permettere la ripresa puntuale nella stessa vista.
  Con `parole` esegui `python3 -B -m unittest -v prove.test_parole_chiave`.
  Controlla il codice di `se`, l’intervallo libero di `se_2` e la parola
  sull’ultimo byte. Il riscontro deve rifiutare anche un arco in più.
  Per i separatori esegui `python3 -B -m unittest -v prove.test_separazione`.
  La seconda barra di `//` apre il commento, una barra sola deve apparire
  nella diagnosi. Dopo LF controlla che `>=` arrivi in un solo intervallo.
  Per la rilettura Unicode esegui in isolamento
  `python3 -B -m unittest -v prove.test_unicode.Unicode.test_il_passo_rilegge_se_stesso_e_ricostruisce_il_lotto`.
  Avvia i nuclei richiesti dalle strutture su byte distinti prima di bloccare
  la normalizzazione Python. Confronta sorgente, obblighi e immagine a ogni rilettura.
  Per la vista Unicode esegui `./talec compilatore/unicode.tale --verifica`,
  `python3 -B strumenti/coppie_unicode.py --verifica` e
  `python3 -B -m unittest -v prove.test_unicode`. Con U+0F43 seguito da `+7`
  verifica la diagnosi sul secondo scalare NFC in colonna 2. Nel corpo di
  `unicode` cambia `memoria.ultima < dato.classe` in `memoria.ultima <= dato.classe`.
  La garanzia deve respingere la composizione fra segni di classe uguale.
  Per la decodifica e i nastri NFC esegui
  `python3 -B -m unittest -v prove.test_utf8 prove.test_ciclo_nfc prove.test_trasformazioni_nastro prove.test_riscontro_nastro`.
  La sequenza E2 82 in un modulo privato deve indicare il primo byte errato.
  Per il riuso dei tratti e dei processi di prova esegui
  `python3 -B -m unittest -v prove.test_equivalenza_unicode prove.test_dimostrazioni`.
  Un tratto ripetuto va decodificato una volta e la sequenza troncata che
  segue deve indicare il byte originale. Controlla che il piano di ogni nucleo
  coincida fra avvii distinti e contesti azzerati. Dopo `(assert false)` e
  una risposta `unsat`, la domanda vuota nel nuovo contesto deve dare `sat`.
  Con `./talec compilatore/utf8.tale --nastro --piano` ripeti la prova su
  indirizzi e contatore. Un salto oltre il controllo della cella ferma la firma.
  Con `coordinate` esegui `python3 -B -m unittest -v prove.test_coordinate`.
  La prima cifra dopo il segno ha una posizione propria. La forma composta
  e la decomposta devono dare la stessa diagnosi. Alla fine di 65 536 LF
  attendi riga 65 537 e colonna 1. In una copia di `avvio.tale` sostituisci
  `byte >= 128` con `byte > 128` nel campo `colonna`. La prova del passo
  deve respingere il conteggio di un byte di continuazione.
  Verifica `./talec compilatore/carattere.tale --verifica`. In una copia
  privata sostituisci nel corpo `distanza > 0` con `distanza >= 0`.
  La garanzia deve respingere il trattino basso in testa.
  La guardia che legge anche all’indice finale deve fallire nella prova,
  il salto che scavalca il controllo deve fallire nel riscontro.
- Per la portata ARM64 esegui
  `python3 -B -m unittest -v prove.test_salti_estesi prove.test_riscontro_salti_estesi`.
  La seconda parola usa il proprio PC. Un ingresso laterale alla coppia
  e la perdita di una destinazione durante l’estensione devono fermare la firma.
- Per il ciclo di modifica con `--continuo` esegui
  `python3 -B -m unittest -v prove.test_tale prove.test_dimostrazioni prove.test_riscontro`.
  Su `quadrato` cambia solo un commento. Ripeti `get-value` e verifica che
  il lettore parallelo ritrovi i verdetti indipendenti. Una chiusura
  anomala di Z3 deve scartare anche le risposte già lette dalla sessione.
  Se a `sat` segue un modello illeggibile, ripeti anche `check-sat`.
  Con `prove.test_canale` controlla la scrittura interrotta. Al prossimo
  Invio il compilatore deve riaprire il lettore.
  Chiudere l’ingresso senza completare la riga deve lasciare l’ultimo esito.
  Dopo una firma valida, rendi la misura costante. Il programma precedente
  deve sopravvivere al rifiuto. Cambia la cornice e verifica la nuova domanda a Z3.

- Se un salto resta nel codice ma cambia percorso, esegui
  `python3 -B -m unittest -v prove.test_flusso`. Sposta la destinazione di una
  parola prima della composizione del file. Il riscontro deve bloccare la
  firma anche se l’etichetta del generatore concorda con il ramo errato.
  Controlla anche lo scambio fra i ritorni privati e quelli del ciclo.
- Per la sessione senza argomenti esegui
  `printf 'sia lato = 3\nlato * lato\n' | ./talec` e attendi 3 e 9.
  Per le frecce e Tab usa lo pseudoterminale di `prove/test_sessione.py`
  con una cartella personale temporanea. Verifica il completamento dopo
  un operatore senza spazi e richiama con ↑ lo stesso blocco dopo `:esci`
  e Ctrl+D. Al riavvio i nomi restano da dichiarare.
  Con `:carica esempi/area.tale` controlla `area(4)` e `quadrato(12)`:
  devono dare 16 e 144. In `prove/test_sessione.py` una garanzia privata
  falsa deve impedire di registrare anche il nome pubblico.
  Con `:carica esempi/cammino.tale` controlla la delega alla privata:
  `cammino(1,5,0,3)` e `avanza(1,5,3,0)` devono dare 12 anche dopo
  il rifiuto di `cammino(6,5,0,3)`.
  Con un tubo verifica la risposta prima della fine dei dati
  e la conservazione dei nomi dopo un errore.
- Se fallisce un lotto, ripeti gli stessi dati con
  `./talec esempi/sequenza.tale` e con `--compila --lotto -` su Mac
  arm64. Confronta codice e uscita ordinaria in `prove/test_interprete.py`.
  La riga `501 0` deve dare codice 1 e uscita ordinaria vuota anche dopo
  la riga valida `12 7`. Ripeti l'intero lotto ed escludi risultati parziali.
  Per ottenere un binario in una cartella privata usa `-o` e avvialo solo
  dopo il successo della compilazione.
- Se il lavoro è ampio, assegna a persone o agenti distinti il caso avverso,
  la modifica e il riscontro indipendente. Concorda i file e la proprietà
  prima di scrivere. Chi integra ripete le prove sul risultato complessivo.
- Per accelerare il ciclo modifica-firma, misura in isolamento lo stesso
  carico prima e dopo secondo `manuale/0.1.0/prestazioni.md`. Individua la fase
  dominante e intervieni su quella. Verifica equivalenza e registri, poi
  confronta il tempo complessivo al 95º percentile a parità di controlli.

## Aggiorna la skill durante lo sviluppo

Prima di chiudere ogni modifica, verifica se è cambiato un comando,
se un controllo ha mancato un difetto o se hai eliminato un passaggio
ripetibile. Se sì, aggiorna subito questa copia nel repository nei limiti
dell'incarico. Sostituisci la regola superata con la condizione osservabile,
l'azione più breve e il risultato atteso. Preferisci il rimando a una prova
esistente. Conserva qui solo procedure riutilizzabili.

Ripeti il caso che ha motivato la modifica e una variante che deve fallire.
Per una scorciatoia confronta gli esiti con il percorso completo e verifica
il risparmio di passaggi o tempo. Se la selezione salta una prova rilevante,
correggi il criterio nello script e ripeti il confronto. Scarta la scorciatoia
se perde un errore o indebolisce una garanzia. Esegui
`python3 -B -m unittest discover -s prove -p 'test_skill.py' -v` e
`git diff --check`. Riporta la regola cambiata e la prova che la giustifica.
Se la copia è in sola lettura, fornisci la modifica precisa da applicare.
Se manca un miglioramento verificato, conserva la versione corrente.
