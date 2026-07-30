# Vettori di prova (golden)

Artefatti documentali e binari di riferimento per il traguardo «eseguibile 42»
(PNT-0001 §36, PNT-0003 §5.5, PNT-0004).

| File | Contenuto |
| --- | --- |
| [exit42.a64.txt](exit42.a64.txt) | Sorgente assembly minimo (mnemonici PNT-0003) |
| [exit42.codice.hex](exit42.codice.hex) | Payload `CODICE` TALO: 12 byte little-endian |
| [exit42.codice.bin](exit42.codice.bin) | Stesso payload in binario |

Generatore di riferimento Mach-O (prova host, **non** `taleld`): previsto in
`strumenti/macho42-ref.py` (ancora non presente nel tree).

Finché `taleas`/`taleld` non esistono in `src/`, questi vettori sono oracoli di
prova e documentazione, non la catena produttiva.
