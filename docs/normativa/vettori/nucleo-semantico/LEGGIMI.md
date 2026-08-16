# Nucleo semantico, TALE-0 e RI generale

Vettori candidati delle PNT-0361…0364, tutte in stato **Bozza**.

`fibonacci-10.tale` usa esclusivamente dichiarazioni `funzione`, valori interi,
applicazioni, uguaglianza, alternativa non stretta, somma e sottrazione
controllata. La funzione principale attraversa inoltre una chiamata a due
argomenti, così da verificare che la parte posteriore non dipenda dalla sola
firma ricorsiva unaria. La verifica produce in `build/`:

- `nucleo-fibonacci-55.tale0.json`: significato sorgente tipato e risolto;
- `nucleo-fibonacci-55.rig1.json`: calcolo eseguibile a blocchi;
- `nucleo-fibonacci-55.codice.bin`: istruzioni AArch64;
- `nucleo-fibonacci-55.talo`: oggetto validato;
- `nucleo-fibonacci-55.macho.pre`: eseguibile prima della firma.

Il verificatore costruisce inoltre cinque RI ostili e deve rifiutare: formato
sconosciuto, operazione sconosciuta, uso non definito, arco verso un blocco
assente ed effetto non vuoto nel profilo puro.

```text
make verifica-nucleo-semantico-tale
make prova-nucleo-semantico-run  # Apple Silicon
```

L'oracolo non è `talec` e non costituisce attuazione del prodotto Seed.
