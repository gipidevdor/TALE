# Matrice di conformità

Questa matrice informativa collega capacità, norma, attuazione e prova senza
trasformare il codice in fonte normativa. `Accettata` indica lo stato PNT;
`candidato` indica attuazione guidata da una Bozza.

## Linguaggio: autorità e significato

| Capacità | Termine | PNT | Sintassi | Semantica | Stato normativo |
| --- | --- | --- | --- | --- | --- |
| Espressioni intere | dichiarazione immutabile, espressione | 0016…0315 | definita | definita | Accettata nei profili F2–F3km |
| Nucleo, dialetti e garanzie | funzionale puro, imperativo controllato, di sistema; alta integrità come profilo | 0359 | dichiarazione rinviata | capacità, effetti, profili e interoperabilità proposti | Bozza architetturale |
| Calcolo fondamentale | valore, tipo, espressione, applicazione, ambiente, risultato, effetto | 0361 | indipendente dalla superficie | valutazione stretta ordinata e alternativa non stretta | Bozza; primo sottoinsieme nell'oracolo |
| Funzione e procedura | funzione pura, procedura con effetti dichiarati | 0362 | `funzione` candidata nella parte anteriore Seed; effetti rinviati | categorie funzione/procedura conservate in `T0Z1` e `RIG1`; effetti ancora vuoti | Bozza; distinzione parziale |
| Calcolo funzionale ricorsivo | funzione pura, misura decrescente, sottrazione controllata, prodotto | 0360/0367 | `funzione` nel canone del nucleo | componenti cicliche su `n meno 1`, dirette o mutue, con al massimo due destinazioni per corpo; fattoriale moltiplicativo nel prodotto | Bozza; prodotto parziale |
| Procedure intere | procedura, parametro, chiamata | 0318 | proposta | proposta | Bozza |
| Stato locale | dichiarazione immutabile | 0319 | proposta; niente mutabilità generale | proposta | Bozza |
| Selezione e ambiti | selezione, ambiente dei nomi | 0320/0321 | proposta | proposta | Bozze |
| Iterazione | iterazione strutturata | 0322 | proposta e limitata | proposta | Bozza |
| Dati indicizzabili | vettore, accesso totalizzato | 0323…0326 | proposta per piccole cardinalità | proposta | Bozze |
| Prestiti | proprietà, prestito, durata | 0327/0328 | proposta per chiamata | proposta | Bozze |
| Record e unioni discriminate | record, unione discriminata | — | non definita | non definita | Progettato |
| Sequenze e testo UTF-8 | sequenza, testo, `SequenzaByte`, `VistaByte` | 0351…0356 | valore compatto di 1…3 byte e vista call-scoped su vettore locale di quattro byte | proposta, con UTF-8 canonico, provenienza locale e lunghezza letterale, composta o nominale verificata | Bozze |
| Errori strutturati | risultato d'errore, diagnostica | — | diagnostiche locali | contratto generale assente | Parziale |

## Linguaggio: rappresentazione, attuazione ed evidenza

| Capacità | TALE-0 | RI | Attuazione | Prova positiva | Prova negativa | Evidenza | Dipendenza ospitante | Stato attuativo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Espressioni intere | incorporata | non autonoma | `talec.seed` | profili F3 | corpus F3 | riferimenti confrontati | oracolo e costruzione | Attuata e provata |
| TALE-0 centrale, primo profilo | `T0Z1` binaria, risolta e priva del sorgente | non applicabile | trasformatore nel prodotto Seed, incluso primo ingresso diretto | trentadue forme, inclusi fattoriale ricorsivo e prodotti diretto/nominato/riusato, equivalenti all'oracolo; T0Z1 diretta byte-identica alla migrazione | trentadue ingressi sorgente/storici e dodici `T0Z1` ostili | seedbc riproducibile e macchina Seed, canone funzionale 108 byte | decodifica usata soltanto come oracolo | PNT-0365/0367/0372…0375 Bozze; prodotto parziale provato |
| Calcolo funzionale e composti RI | `TALE-0-semantica-v1` centrale; coppia letterale o vettore binario nominato con accesso statico, incluso legame composto riusato; somma RI senza sintassi sorgente | `RI-generale-v1` a blocchi e `RIG1` binaria; categorie funzione/procedura senza effetti, parametro di blocco, prodotto e somma binari locali; RIM1 invariata | Seed produce i composti da T0D1/T0A1, produce direttamente il riuso in T0Z1, abbassa e valida RIG1, genera AArch64/TALO e collega separatamente il Mach-O | Fibonacci 55, fattoriale 120, unione 42, prodotti diretto/nominato/riusato/RI 42 e somma 42; TALO da 871/495/478/292/292/316/316/572 byte e Mach-O da 20.480 byte, byte-identici fra Seed e oracolo | ingressi sorgente/T0Z1/RIG1/TALO ostili, inclusi riferimenti locali fuori ambito, indici dinamici o fuori profilo, arità composte, categorie, tipi, discriminanti e analisi non esaustive, producono rifiuto o `TRG1` | confini testuali/binari, seedbc riproducibili, diagnostica TRG1, AArch64, TALO, Mach-O ed esecuzione | forme storiche ancora necessarie per gli altri profili; costruzione degli involucri seedbc e firma ad hoc | Catena candidata separata e diagnosticata; PNT-0364…0375 Bozze |
| Procedure intere | `T0F1` | RIM1 profilo 0 | `talec-funzioni*` e traduttore RI | chiamate e restituzioni | arità e tipi | uscita, RI e byte | generazione dei riferimenti | Candidato provato |
| Stato locale | `T0V1` | RIM1 profilo 1 | catena variabili e traduttore RI | letture definite | inizializzazione e nomi | uscita, RI e byte | generazione dei riferimenti | Candidato provato |
| Selezione e ambiti | `T0S1`/`T0C1` | RIM1 profili 2/3 | catene controllo e percorso RI diretto | rami e ambiti | tipi, nomi e RI ostile | uscita, RI e byte | generazione dei riferimenti | Candidato provato |
| Iterazione | `T0I1` | RIM1 profilo 4 | catena iterazione e percorso RI diretto | zero e più passi | limiti, tipi e corpo RI corrotto | uscita, RI e byte | generazione dei riferimenti | Candidato provato |
| Dati indicizzabili | `T0D1`/`T0A1`/`T0M1` | RIM1 profilo 5 per `T0D1`; assente oltre | catene dati e memoria; percorso RI diretto per la coppia | costruzione e accesso | indice, forma e tag RI illeciti | uscita, RI e byte | generazione dei riferimenti | Candidato provato parzialmente nella RI |
| Prestiti | `T0R1`/`T0B1` | assente | catene prestiti | prestiti validi | alias e durata illeciti | uscita e byte | generazione dei riferimenti | Candidato provato |
| Record e unioni discriminate | assente | assente | assente | assente | assente | assente | totale | Progettato |
| Sequenze e testo UTF-8 | `T0Q1` compatta | RIM1 profilo 6 | parte anteriore e posteriore Seed | byte e UTF-8 validi | dominio byte e quattro classi UTF-8 illecite | RI, uscita e byte | generazione dei riferimenti | Candidato provato nel limite 1…3 byte |
| Sequenza byte parametrica | `T0L1` | RIM1 profilo 7 | parte anteriore e posteriore Seed | stessa procedura con lunghezze 1 e 2 | uso scalare, argomento intero, capacità e UTF-8 illeciti | RI, uscita e byte | generazione dei riferimenti | Candidato provato nel limite 1…3 byte |
| Inoltro sequenza byte | `T0N1` | RIM1 profilo 8 | parte anteriore e posteriore Seed | `principale → inoltra → misura` con due lunghezze | parametro scalare, uso scalare, firma incompatibile e RI ostile | RI, uscita e byte | generazione dei riferimenti | Candidato provato su due chiamate |
| Vista byte immutabile | `T0W1` | RIM1 profilo 9 | parte anteriore e posteriore Seed | stesso vettore prestato con `1 più 0` e col legame `limite = 1 più 1`; definizione/lettura locale e uscita 42 | lunghezza fuori intervallo, alias o selezione non provati, prestito assente, firma invertita, byte >255 e RI ostile | RI, uscita e byte | generazione dei riferimenti | Candidato provato con ABI `X0`/`X1` e proprietà nominale ricalcolata |
| Errori strutturati | parziale | assente | diagnostiche locali | casi validi locali | negativi locali | uscite classificate | oracoli | Parziale |

## Catena degli strumenti e formati

| Capacità | Fonte autorevole | Attuazione di prodotto | Prova positiva | Prova negativa | Dipendenza ospitante | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| Macchina di fondazione | PNT-0007/0012 Accettate | nuclei e codice `seedbc` | `make verifica-seedbc` e prove della macchina | opcodes e ingressi invalidi | firma ed esecuzione macOS | Normata nel perimetro |
| TALO minimo | PNT-0002 Accettata | `taleas`/`taleld` di fondazione | `make verifica-talo` | corpus TALO ostile | oracoli Python | Normata nel perimetro |
| AArch64 minimo | PNT-0003 Accettata | assemblatore di fondazione | `make verifica-decode` | codifiche rifiutate | confronto ospitante | Normata nel perimetro |
| Mach-O minimo | PNT-0004 Accettata | collegatore di fondazione | esecuzione con stato 42 | corpus Mach-O | firma ad hoc del sistema | Normata nel perimetro |
| Moduli separati | PNT-0329…0340 Bozze | compilatori e collegatori Seed storici | verifiche moduli e grafi | simboli, cicli e ordini illeciti | oracoli Python | Candidato provato |
| TALI e TALP | PNT-0332…0349 Bozze | produttori, validatori e collegatori | confronto e macchina di fondazione | lunghezze, firme e grafi illeciti | costruzione dei riferimenti | Candidato provato |
| RI minima | PNT-0350…0358 Bozze | traduttore, validatore e parte posteriore RIM1 in due prodotti Seed | confronto su dieci profili, file esterno, diagnostica TRD1 e macchina di fondazione | venti corruzioni interne e quattro ingressi esterni con codice e posizione | involucro seedbc costruito dall'ambiente ospitante senza semantica RIM1 | Candidato provato; stadi a 49.792 e 30.495 byte |
| RI generale | futura PNT | assente oltre RIM1 | assente per aggregati nominabili, sequenze variabili e memoria | assente | forme successive ancora incorporate | Progettato |
| `talec` nel Profilo | futura PNT | assente | assente | assente | compilatore di fondazione | Progettato |
| Autocompilazione | futuro contratto | assente | due generazioni | divergenze classificate | base fidata da ridurre | Progettato |

## Regola di lettura

Una riga è completa soltanto quando possiede norma applicabile, rappresentazione
autonoma dove richiesta, attuazione ufficiale, prove positive e negative ed
evidenza riproducibile. Una Bozza attuata rimane un candidato. I dettagli e i
comandi aggiornati restano in [STATO.md](STATO.md), evitando di duplicarli qui.
