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
   cerca la propriindice in `docs/progetto.md`, nei sorgenti e nelle prove.
   Per «continua», verifica il primo passo aperto sul codice attuale.
   Se l'esempio indicato è già accettato, prova il suo caso limite prima
   di scegliere il passo successivo.
2. Esprimi il risultato atteso con un ingresso ammesso e una sola variazione
   che lo smentirebbe. Riproduci entrambi con `./talec` in una cartella
   temporanea privata. Per una revisione usa il caso per verificare il rilievo.
   Per la sola redazione controlla i riferimenti e i comandi interessati.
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
   tabella di `AGENTS.md`. Per isolare un solo caso usa
   `python3 -B -m unittest discover -s prove -p 'test_dimostrazioni.py' -k garanzia_condizionata -v`.
   Verifica che il caso sia stato eseguito e abbia osservato la causa prevista.
   Togli il filtro dopo la correzione. Per la consegna applica tutti
   i controlli previsti da `AGENTS.md`, incluso `make prova` per il codice.

## Riduci il lavoro da ripetere

- Per la ricorsione in coda esegui
  `python3 -B -m unittest -v prove.test_ricorsione prove.test_coda_nativa prove.test_riscontro_coda`.
  La misura costante deve fallire prima dell'ipotesi induttiva. Un salto
  con collegamento al posto della ripresa deve impedire la firma.
- Per gli alberi binari senza capienza esegui
  `python3 -B -m unittest -v prove.test_induzione_alberi prove.test_alberi_nativi prove.test_memoria_alberi prove.test_riscontro_alberi`.
  Prova entrambi i versi di sbilanciamento a 10 001 livelli, la discesa
  sui due figli e il rifiuto di un ingresso troncato.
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

- Se passa una promessa falsa, controlla prima che il contratto escluda
  il risultato errato. Usa l'esperimento sulla funzione a gradini in `docs/sviluppo.md`.
  Distingui sempre controesempio, dominio vuoto, esito inconcluso ed errore
  dello strumento. Una prova inconclusa blocca la firma.
- Se una scansione cambia, verifica `./talec compilatore/avvio.tale --scansione --piano`.
  Il piano deve comprendere la scansione dei byte. Esegui
  `python3 -B -m unittest -v prove.test_invariante prove.test_riscontro_scansione prove.test_vista_decimale prove.test_identificatori`.
  Con `accetta` controlla anche la posizione in byte dopo un nome in forma
  decomposta e la ripresa dal separatore nella stessa vista. Con
  `python3 -B -m unittest -v prove.test_intervalli` controlla la risposta
  vuota e i quattro byte del nome sul limite di 65 536 byte. Un separatore
  senza intervallo deve permettere la ripresa puntuale nella stessa vista.
  Verifica `./talec compilatore/carattere.tale --verifica`. In una copia
  privata sostituisci nel corpo `distanza > 0` con `distanza >= 0`.
  La garanzia deve respingere il trattino basso in testa.
  La guardia che legge anche all’indice finale deve fallire nella prova,
  il salto che scavalca il controllo deve fallire nel riscontro.
- Se un salto resta nel codice ma cambia percorso, esegui
  `python3 -B -m unittest -v prove.test_flusso`. Sposta la destinazione di una
  parola prima della composizione del file. Il riscontro deve bloccare la
  firma anche se l’etichetta del generatore concorda con il ramo errato.
  Controlla anche lo scambio fra i ritorni privati e quelli del ciclo.
- Per la sessione senza argomenti esegui
  `printf 'sia lato = 3\nlato * lato\n' | ./talec` e attendi 3 e 9.
  Per le frecce e Tab usa lo pseudoterminale di `prove/test_sessione.py`
  e verifica il completamento anche dopo un operatore senza spazi.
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
  la modifica e il riscontro indipendente. Concorda i file e la propriindice
  prima di scrivere. Chi integra ripete le prove sul risultato complessivo.
- Per accelerare il ciclo modifica-firma, misura in isolamento lo stesso
  carico prima e dopo secondo `docs/prestazioni.md`. Individua la fase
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
