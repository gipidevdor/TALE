# Vettori RIM1

Questi vettori riguardano le PNT-0350…0358 in stato **Bozza**. Non
estendono il canone Accettato.

`controllo.rim1.hex` conserva il nome storico ed è la serializzazione
deterministica del dimostratore nel quale `principale` definisce
`limite: Intero = 1 più 1` e presta lo stesso vettore di quattro byte a
`misura` prima con la lunghezza diretta `1 più 0`, poi con `limite`. La prova
statica `1…4` del legame non diventa autorità serializzata: il validatore RIM1
la ricostruisce dall'inizializzatore osservabile. Puntatore e lunghezza
attraversano separatamente la chiamata e l'accesso è totalizzato. Il prodotto
di fondazione e l'oracolo devono produrre gli stessi 421 byte; la parte
posteriore consuma il formato direttamente, senza ricostruire TALE-0.

Lo stesso riferimento costituisce il confine riproducibile fra
`talec-ri-minima.seedbc` (49.792 byte) e
`talec-ri-minima-backend-e2e.seedbc` (30.495 byte). La prova sulla macchina di
fondazione usa l'uscita del primo stadio come file esterno dell'involucro
seedbc del secondo e verifica che il Mach-O coincida con il prodotto
monolitico storico. Ingressi vuoto, troncato, con magia corrotta o byte residuo
sono materializzati senza interpretazione ospitante e producono dal prodotto
diagnostiche `TRD1` di 35 byte, con codice stabile e posizione 0, 0, 420 e 421.

Verifica: `make verifica-ri-minima-tale` e, su macOS arm64,
`make prova-talec-ri-minima-vm`.
