# Corpus negativo — grammatica Seed v1 (PNT-0008)

Fixture di rifiuto deterministico per la grammatica LL(1) di TALE-Seed v1.
Non sono eseguibili; non passano da `taleas`/`taleld` (PNT-0005). Un
analizzatore / lower conforme a PNT-0008 deve rifiutarle.

Catalogo: [`catalogo.yml`](catalogo.yml).

Verifica automatica (Onda D4): `make verifica-seed-lower` (oracolo
[`strumenti/seed-lower.py`](../../../../../strumenti/seed-lower.py)) esercita
questi vettori e richiede i codici `diagnosi` del catalogo.
