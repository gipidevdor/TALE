# Vettori RIM1

Questi vettori riguardano la PNT-0350 in stato **Bozza**. Non estendono il
canone Accettato.

`controllo.rim1.hex` è la serializzazione deterministica del dimostratore con
procedura principale, due locali fratelli e diramazione terminale. Il prodotto
di fondazione e l'oracolo devono produrre gli stessi 259 byte.

Verifica: `make verifica-ri-minima-tale` e, su macOS arm64,
`make prova-talec-ri-minima-vm`.
