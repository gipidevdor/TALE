# Matrice di conformità

Questa matrice informativa collega capacità, norma, attuazione e prova senza
trasformare il codice in fonte normativa. `Accettata` indica lo stato PNT;
`candidato` indica attuazione guidata da una Bozza.

## Linguaggio: autorità e significato

| Capacità | Termine | PNT | Sintassi | Semantica | Stato normativo |
| --- | --- | --- | --- | --- | --- |
| Espressioni intere | dichiarazione immutabile, espressione | 0016…0315 | definita | definita | Accettata nei profili F2–F3km |
| Procedure intere | procedura, parametro, chiamata | 0318 | proposta | proposta | Bozza |
| Stato locale | dichiarazione immutabile | 0319 | proposta; niente mutabilità generale | proposta | Bozza |
| Selezione e ambiti | selezione, ambiente dei nomi | 0320/0321 | proposta | proposta | Bozze |
| Iterazione | iterazione strutturata | 0322 | proposta e limitata | proposta | Bozza |
| Dati indicizzabili | vettore, accesso totalizzato | 0323…0326 | proposta per piccole cardinalità | proposta | Bozze |
| Prestiti | proprietà, prestito, durata | 0327/0328 | proposta per chiamata | proposta | Bozze |
| Record e unioni discriminate | record, unione discriminata | — | non definita | non definita | Progettato |
| Sequenze e testo UTF-8 | sequenza, testo | — | non definita in forma generale | non definita | Progettato |
| Errori strutturati | risultato d'errore, diagnostica | — | diagnostiche locali | contratto generale assente | Parziale |

## Linguaggio: rappresentazione, attuazione ed evidenza

| Capacità | TALE-0 | RI | Attuazione | Prova positiva | Prova negativa | Evidenza | Dipendenza ospitante | Stato attuativo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Espressioni intere | incorporata | non autonoma | `talec.seed` | profili F3 | corpus F3 | riferimenti confrontati | oracolo e costruzione | Attuata e provata |
| Procedure intere | `T0F1` | RIM1 profilo 0 | `talec-funzioni*` e traduttore RI | chiamate e restituzioni | arità e tipi | uscita, RI e byte | generazione dei riferimenti | Candidato provato |
| Stato locale | `T0V1` | RIM1 profilo 1 | catena variabili e traduttore RI | letture definite | inizializzazione e nomi | uscita, RI e byte | generazione dei riferimenti | Candidato provato |
| Selezione e ambiti | `T0S1`/`T0C1` | RIM1 profili 2/3 | catene controllo e percorso RI | rami e ambiti | tipi, nomi e RI ostile | uscita, RI e byte | adattatore TALE-0 nella parte posteriore | Candidato provato |
| Iterazione | `T0I1` | arco incorporato | catena iterazione | zero e più passi | limiti e tipi | uscita e byte | generazione dei riferimenti | Candidato provato |
| Dati indicizzabili | `T0D1`/`T0A1`/`T0M1` | assente | catene dati e memoria | costruzione e accesso | indice e forma illeciti | uscita e byte | generazione dei riferimenti | Candidato provato |
| Prestiti | `T0R1`/`T0B1` | assente | catene prestiti | prestiti validi | alias e durata illeciti | uscita e byte | generazione dei riferimenti | Candidato provato |
| Record e unioni discriminate | assente | assente | assente | assente | assente | assente | totale | Progettato |
| Sequenze e testo UTF-8 | assente | assente | assente | assente | assente | assente | totale | Progettato |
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
| RI minima | PNT-0350 Bozza | traduttore e validatore RIM1 nel prodotto | confronto su quattro profili e macchina di fondazione | sette corruzioni strutturali | adattatore TALE-0 nella parte posteriore | Candidato parziale provato |
| RI generale | futura PNT | assente oltre RIM1 | assente per iterazione e dati | assente | forme successive ancora incorporate | Progettato |
| `talec` nel Profilo | futura PNT | assente | assente | assente | compilatore di fondazione | Progettato |
| Autocompilazione | futuro contratto | assente | due generazioni | divergenze classificate | base fidata da ridurre | Progettato |

## Regola di lettura

Una riga è completa soltanto quando possiede norma applicabile, rappresentazione
autonoma dove richiesta, attuazione ufficiale, prove positive e negative ed
evidenza riproducibile. Una Bozza attuata rimane un candidato. I dettagli e i
comandi aggiornati restano in [STATO.md](STATO.md), evitando di duplicarli qui.
