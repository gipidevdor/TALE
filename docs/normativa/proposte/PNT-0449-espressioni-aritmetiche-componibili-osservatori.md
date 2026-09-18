---
pnt: 0449
titolo: "Espressioni aritmetiche componibili negli osservatori"
stato: Bozza
tipo: Standard
creata: 2026-09-10
aggiornata: 2026-09-10
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0006
  - 0007
  - 0013
  - 0316
  - 0363
  - 0365
  - 0366
  - 0411
  - 0414
  - 0416
  - 0443
  - 0445
  - 0446
  - 0447
  - 0448
grado: G2
---

# PNT-0449 — Espressioni aritmetiche componibili negli osservatori

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0449 |
| Titolo | Espressioni aritmetiche componibili negli osservatori |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-10 / 2026-09-10 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0448 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta sostituisce, nella classe composta PNT-0411, i due corpi rigidi
`<letterale> più <letterale>` con espressioni aritmetiche pure costruite
dall'analizzatore sintattico e dal costruttore T0Z1 comuni. Sono riusati i nodi e gli operatori
esistenti per letterale, somma, sottrazione controllata e prodotto; lo stadio
RIG1 specializzato abbassa gli alberi mediante `AbbassaEspressioneRIG0` e
deriva dimensioni e valori virtuali. Nomi, firme, tipi, profili, ABI e formati
non cambiano. La proposta è **Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0445 condivideva soltanto un costruttore di somma a due letterali. Dopo la
tabella nominale completa PNT-0446, il corpo degli osservatori restava l'unico
frammento della classe PNT-0411 ancora ricostruito da quattro valori scalari
estratti a offset fissi. Questo impediva di usare la stessa infrastruttura di
espressione già necessaria ai conteggi, agli indici e alle dimensioni di un
compilatore.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Osservatori nullari con espressioni finite di letterali `Intero` combinate mediante `più`, `meno` e `per` |
| Nuova proprietà del compilatore | Corpi variabili diventano alberi T0Z1 e sequenze SSA RIG1 con dimensioni derivate, senza costruttori ad hoc per ogni forma |
| Avvicinamento a `talec` in TALE | Lo stesso percorso Seed ora rappresenta calcoli composti utili per offset, conteggi e limiti interni |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere costruttori rigidi per catene di tre o quattro operandi | Moltiplica i casi e conserva offset incorporati; respinta |
| Delegare la lettura al coordinatore ospite | Aumenta la base fidata e viola il confine della parte anteriore; respinta |
| Rendere subito generali chiamate, locali e selezioni negli osservatori | Estende firme e dipendenze oltre il minimo verificabile; rinviata |
| Riusare analizzatore sintattico, validatore di postfix, costruttore T0Z1 e abbassatore RIG1 esistenti | Incremento minimo, tipato e riproducibile; adottata |

## 5. Specifica / soluzione

### 5.1 Dominio sorgente candidato

Le due prime dichiarazioni PNT-0411 restano funzioni nullarie pure con
risultato `Intero`. Dopo `restituisce`, ciascun corpo contiene una o più
costanti `u16` e zero o più operatori `più`, `meno`, `per`, letti nell'ordine
del sorgente dall'analizzatore sintattico comune. La sottrazione conserva la verifica statica
esistente: per corpi nullari il suo operando sinistro e quello destro devono
essere letterali e il risultato non può essere negativo.

La forma postfix deve superare `EspressioneComponenteCalcolataValidaF0`:
chiamate, parametri, locali, selezioni, aggregati ed effetti restano fuori
dalla classe. Il punto finale deve seguire l'intera espressione; operandi
mancanti o residui producono la diagnostica sintattica vigente.

### 5.2 Costruzione T0Z1

`EspressioneCentraleZ0` converte la forma postfix nei nodi T0Z1 già
esistenti:

- `[10, 1, valore:u16]` per il letterale;
- `[13, 1, operatore, 2, ...]` per somma `1`, sottrazione `2` e prodotto `3`.

`DocumentoOsservazioniFaseCalcolateRisultatiInoltratiEspressioniTuttiNomiZ0`
riceve i due alberi e deriva lunghezze dei corpi, dei record e del documento.
La coda con verificatori, consumatore e `principale` è riusata byte per byte.
Il riconoscitore rilegge ricorsivamente ogni albero prima di selezionare il
traduttore specializzato.

### 5.3 Abbassamento RIG1

Ogni corpo viene passato a `AbbassaEspressioneRIG0` con ambiente nullario. Le
istruzioni prodotte usano valori virtuali densi; una sola istruzione terminale
restituisce la radice. Il riconoscitore RIG1 ammette esclusivamente carichi di
letterali e operazioni Intero di somma, sottrazione o prodotto, richiede usi di
valori già definiti e confronta integralmente la coda composta invariata.

La nuova istanza positiva produce:

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 567 byte | `5b14ce968c2f4daf3478517258fced5e5a51e5942321c372dda5aac1a0214bfb` |
| RIG1 | 818 byte | `e48479fe04c8f2e51e408ab605ce0621a8437e3c1ff29efd529b09ae838780f3` |
| TALO | 1.300 byte | `2b113233d3c0e1b8a48d7917e206bad7d4ba3c9c323bb68253ee74ae808279b7` |

Il primo osservatore valuta `1 più 2 per 2 più 1` a 7; il secondo valuta
`5 meno 3` a 2. Il controllo composto conserva quindi l'uscita nativa 42.

### 5.4 Compatibilità

I tre vettori precedenti restano byte-identici:

- storico PNT-0411: T0Z1/RIG1 da 538/793 byte, SHA-256
  `1dfdc0bf9157335b710e63f4cececac649a5faa589dd818c8fde408a91d4f399` /
  `a97f1b141346f6ff15cb64572ef713f682c7c42a85feb9b1aa815a85ed63adcb`;
- osservatori nominali: 534/789 byte, SHA-256
  `5452337f36c245076e92a3d9155e87dd260d67375a3a31cf700fae3838fd8890` /
  `9c33a0f8f803726ee5f972e4a4fa0b7ebd4a4f1b31c6c98c616d91ede97100e1`;
- tabella nominale completa: 535/790 byte, SHA-256
  `ef560b730cca67bae4c158107fe1fc3e04c22a3f82bf0ad58fd729a4b9daaf45` /
  `17b44f93a7fb2fdf61e4e2796c1cfed09102e5e27a266df21f752a41ac95296f`.

## 6. Proprietà

### 6.1 Proprietà garantite

- ogni corpo viene consumato interamente e convalidato prima dell'emissione;
- T0Z1 e RIG1 usano soltanto nodi, tipi e codici operativi già esistenti;
- lunghezze di corpo, record e documento sono derivate dai dati effettivi;
- il traduttore RIG1 non ricostruisce più i corpi da quattro letterali;
- nodi T0Z1 sconosciuti, usi RIG1 futuri e forme sorgente fuori classe sono
  rifiutati senza uscita parziale;
- i prodotti precedenti restano byte-identici e il risultato nativo resta 42;
- il coordinatore ospite non analizza né costruisce espressioni.

### 6.2 Proprietà non garantite

La proposta non introduce precedenza fra operatori, parentesi, chiamate nei
corpi, variabili locali, riferimenti, condizioni o aritmetica oltre `u16`. Non
rende generali le firme PNT-0411 e non consolida T0Z1/RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-espressioni-aritmetiche.tale`](../vettori/nucleo-semantico/osservazioni-fase-espressioni-aritmetiche.tale)
   sulla macchina Seed e confrontare T0Z1/RIG1 con dimensioni e impronte del
   §5.3.
2. Convalidare separatamente T0Z1 e RIG1, abbassare a TALO e produrre il
   Mach-O con uscita 42.
3. Confrontare i tre prodotti precedenti con le impronte del §5.4.
4. Sostituire un corpo con una chiamata, provocare sottrazione statica
   negativa e rimuovere un operando: attendere TFD1 e nessuna uscita parziale.
5. Corrompere l'operatore di un nodo T0Z1 e introdurre in RIG1 un uso di valore
   virtuale futuro: entrambi devono essere rifiutati.
6. Rieseguire regressioni RIM1, T0Z1/RIG1, macchina Seed, comando pubblico,
   documentazione e terminologia.
7. Verificare `FILE_CAP`: la parte anteriore componibile misura 49.743 byte,
   contiene 100 procedure raggiungibili e ha SHA-256
   `e38d38aaab517b6601e717c68ff8ca0d759d5eb43f4846c3d95475611c52e298`;
   il validatore RIG1 misura 61.685 byte, contiene 107 procedure e ha SHA-256
   `c6ecd4cfa6b8da6c5cf174ef363f8edceab2e37cb52fc3c784c3c1dc7b7505dc`;
   la parte posteriore RIG1 misura 57.912 byte, contiene 130 procedure e ha
   SHA-256
   `879cde232ec5551bcce59d9cdd1a41839f8cac1a051f7ee4445d2c71f66b9bc6`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Un corpo variabile oltrepassa il record | Lunghezza derivata e consumo esatto sia in T0Z1 sia in RIG1 |
| Un nodo estraneo seleziona il traduttore composto | Riconoscitore T0Z1 ricorsivo chiuso ai soli tag `10` e `13` |
| Una RIG1 malformata aggira la validazione generale | Controllo locale di opcode, tipo, destinazioni dense, usi precedenti e terminale |
| La nuova logica altera i vettori storici | Costruttori storici conservati come oracoli e impronte byte-per-byte |
| Superamento di `FILE_CAP` | Golden rigenerato e verifica automatica della dimensione |

## 9. Evoluzione e compatibilità

La nuova funzione parametrica non cambia i formati: serializza combinazioni
già rappresentabili da T0Z1 e RIG1. Un incremento successivo potrà applicare
lo stesso costruttore a una classe che introduca parametri o locali necessari
al compilatore, con proposta separata se il comportamento osservabile cambia.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La classe continua a
essere riconosciuta dalla parte anteriore componibile senza discriminanti.

## 11. Sicurezza e determinismo

Sorgente, T0Z1 e RIG1 sono ingressi non fidati. Ogni lunghezza viene verificata
prima dell'accesso; la ricorsione T0Z1 riduce strettamente l'intervallo e il
cursore RIG1 cresce secondo dimensioni chiuse. I valori virtuali possono usare
soltanto definizioni precedenti. A parità di sorgente, T0Z1, RIG1, TALO e
Mach-O pre-firma sono deterministici.

## 12. Stato attuativo

La candidata è attuata nella parte anteriore Seed componibile, nel golden e
nelle prove differenziali, di macchina e del comando pubblico. Lo stato
**Bozza** rimane invariato: accettazione e consolidamento richiedono il processo
PNT-0000.
