# Stato effettivo del progetto

Questa pagina descrive lo stato osservabile del deposito. È informativa e deve
essere letta insieme all’[indice PNT](../normativa/INDICE.md): una capacità può
essere normata ma non ancora attuata, oppure presente come esperimento senza
essere ancora canone.

## Quadro sintetico

| Componente | Stato | Evidenza principale |
| --- | --- | --- |
| Processo PNT | Operativo | `make docs-check`, controllo `talenorma` |
| TALO minimo | Attuato nel profilo iniziale | vettori e validatore PNT-0002 |
| AArch64 minimo | Attuato nel profilo iniziale | catalogo e vettore `exit42` PNT-0003 |
| Mach-O minimo | Attuato nel profilo iniziale | riferimento binario pre-firma e prova di esecuzione PNT-0004 |
| TALE-Seed | Attuato per la catena corrente | sorgenti `.seed`, interprete-oracolo e macchina Seed |
| seedbc / macchina Seed | Attuati | validazione del formato e prove minime della macchina su macOS arm64 |
| Abbassamento Seed | Attuato nei profili ufficiali | equivalenza byte con i riferimenti e percorso su macchina Seed |
| `taleas` | Attuato per exit42 e un catalogo AArch64 circoscritto | sorgente Seed e prove dedicate |
| `taleld` | Attuato per il TALO minimo | validazione, CRC e costruzione Mach-O del profilo |
| `talec` | Attuato per il profilo aritmetico F2–F3km | analisi consolidata, emissione AArch64/TALO e prove F |
| Procedure intere | Catena prodotto candidata completa; non ancora canone | PNT-0318 Bozza, frontend/TALE-0/backend Seed, VM sorgente → Mach-O → uscita 42 |

## Che cosa sa fare oggi `talec`

Il compilatore Seed riconosce un modulo molto piccolo: fino a tre binding
immutabili di interi nell’intervallo `0…255`, seguiti da una restituzione
aritmetica. Gli operandi possono essere letterali o nomi definiti dai binding;
gli operatori sono `più`, `meno` e `per`; la valutazione è da sinistra verso
destra. Il limite corrente è di settantaquattro operandi.

Se il modulo è valido, l’analisi produce un valore tra `0` e `255`. Da quel
valore il compilatore può emettere la sequenza AArch64 di terminazione o un
oggetto TALO minimo. La catena successiva produce il Mach-O corrispondente.
Dettagli e limiti sono in
[`docs/linguaggio/profilo-aritmetico.md`](../linguaggio/profilo-aritmetico.md).

## Che cosa non va ancora promesso

Il deposito non dimostra ancora:

- il linguaggio TALE completo delineato nel documento fondativo;
- una forma TALE-0 generale per tutti i costrutti previsti;
- una RI completa e stabile;
- procedure oltre il profilo puro `Intero` di PNT-0318; il candidato completo
  esiste nel prodotto, ma la proposta resta Bozza e non estende il canone;
- concorrenza strutturata, che resta legata a una PNT non Accettata;
- un assemblatore e un collegatore generali per l’intera piattaforma;
- l’autocompilazione del compilatore TALE;
- portabilità oltre Apple Silicon / Mach-O.

Il marcatore di prontezza della catena indica che esiste un prodotto reale nel
profilo dimostrato; non certifica la completezza del linguaggio.

## Debito strutturale riconosciuto

La famiglia F3 è stata estesa mediante una PNT e un verificatore per quasi ogni
combinazione di lunghezza e numero di binding. L’implementazione principale è
già consolidata e usa un ciclo, ma la documentazione normativa, i vettori e la
storia delle prove conservano la matrice originaria.

La riorganizzazione corrente affronta il problema su tre livelli:

1. una guida umana descrive il profilo come un solo modello parametrico;
2. un oracolo consolidato conserva la compatibilità dei comandi e dei casi;
3. nuove PNT in Bozza propongono il meccanismo formale con cui consolidare la
   famiglia senza riscrivere PNT Accettate.

Fino all’eventuale accettazione delle nuove proposte, il canone resta la serie
indicata nell’indice ufficiale.

## Prossimo incremento utile

Il passo più utile non è aggiungere un settantacinquesimo caso quasi identico.
È sottoporre PNT-0318 al processo e, senza anticiparne l'accettazione, preparare
il successivo incremento qualitativo sulle variabili locali. Ogni
incremento dovrà essere accompagnato da una proprietà osservabile e da una
prova che non dipenda dalla duplicazione manuale dei casi precedenti.
