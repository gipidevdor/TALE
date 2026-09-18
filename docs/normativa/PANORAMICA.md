# Panoramica della normativa

Questa pagina è una vista informativa del canone. Serve a trovare le PNT
pertinenti senza leggere il registro come un’unica sequenza di quasi cinquecento
documenti. Lo stato ufficiale resta quello dell’[INDICE](INDICE.md).

## Nucleo del progetto

La [PNT-0001](proposte/PNT-0001-documento-fondativo.md) è il documento
fondativo. Definisce identità, principi e orizzonte architetturale. Non ogni
elemento del fondativo è già attuato: le PNT successive delimitano i profili
concreti e il codice deve fornire evidenze proporzionate alle affermazioni.

La [PNT-0000](proposte/PNT-0000-processo.md) governa il ciclo di vita delle
proposte. La [PNT-0015](proposte/PNT-0015-evoluzione-governo-pnt.md) aggiunge
tracciabilità e controlli senza sostituire il processo originario.

## Primo artefatto nativo

Le PNT 0002–0004 definiscono il tratto finale della catena:

| PNT | Contratto |
| --- | --- |
| [0002](proposte/PNT-0002-talo-minimo.md) | formato oggetto TALO minimo |
| [0003](proposte/PNT-0003-aarch64-minimo.md) | istruzioni AArch64 necessarie al primo traguardo |
| [0004](proposte/PNT-0004-mach-o-minimo.md) | eseguibile Mach-O e punto d’ingresso |

Il vettore comune termina il processo con codice `42`. Il numero non possiede
un significato semantico speciale nel linguaggio: è un valore di regressione
facile da riconoscere lungo tutti gli strati.

## Catena di avvio

Le PNT 0005–0010 e 0012 stabiliscono come arrivare agli strumenti ufficiali
senza adottare una catena permanente affidata all’ambiente ospite:

- la PNT-0005 richiede che gli strumenti del prodotto siano scritti in TALE o
  nel linguaggio di avvio ammesso;
- la PNT-0006 definisce TALE-Seed;
- le PNT-0007–0009 definiscono macchina, formato e struttura dei moduli Seed;
- la PNT-0010 delimita l’oracolo ospite, che rimane una prova e non il prodotto;
- la PNT-0012 governa l’emissione seedbc strutturata.

Le specifiche esecutive vivono sotto `src/bootstrap/`; i sorgenti ufficiali
Seed sotto `src/seed/`.

## Primo compilatore TALE

La [PNT-0013](proposte/PNT-0013-talec-fase6.md) delimita la prima fase di
`talec`. La [PNT-0016](proposte/PNT-0016-sottoinsieme-talec-f2.md) introduce il
programma minimo `restituisce 42.`.

Le PNT 0017–0315 estendono poi il profilo con binding, nomi, operatori e catene
sempre più lunghe. Dal punto di vista concettuale, la famiglia realizza un
unico profilo aritmetico:

- zero, uno, due o tre binding immutabili;
- valori e risultati nell’intervallo `0…255`;
- operatori `più`, `meno` e `per`;
- valutazione da sinistra verso destra;
- catene fino a settantaquattro operandi;
- emissione del codice di terminazione corrispondente.

La [guida al profilo](../linguaggio/profilo-aritmetico.md) offre una
spiegazione leggibile. Il canone corrente resta però distribuito nelle PNT
Accettate fino a quando un consolidamento non sarà formalmente adottato.

## Estensioni Accettate oltre il profilo aritmetico

Dopo il profilo aritmetico il canone cresce in tre direzioni, tutte Accettate.
Il consolidamento precede le altre:
[PNT-0316](proposte/PNT-0316-granularita-consolidamento-pnt.md) adotta il
criterio di granularità e
[PNT-0317](proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md) sostituisce
PNT-0315/F3km con un profilo aritmetico parametrico
([#346](https://github.com/gpicchiarelli/TALE/issues/346)).

### Nucleo di controllo (`talec-funzioni*`)

| PNT | Questione | Contratto |
| --- | --- | --- |
| [0318](proposte/PNT-0318-funzioni-intere-minime.md)…[0322](proposte/PNT-0322-iterazione-limitata-riduzione.md) | [#347](https://github.com/gpicchiarelli/TALE/issues/347) | procedure intere, legami locali, selezione, controllo e iterazione limitata (`T0F1`…`T0I1`) |
| [0323](proposte/PNT-0323-coppia-indicizzabile-totalizzata.md) | [#348](https://github.com/gpicchiarelli/TALE/issues/348) | coppia indicizzabile (`T0D1`) |
| [0324](proposte/PNT-0324-vettore-immutabile-nominabile.md) | [#348](https://github.com/gpicchiarelli/TALE/issues/348) | vettore nominabile (`T0A1`) |
| [0325](proposte/PNT-0325-passaggio-vettore-per-valore.md) | [#348](https://github.com/gpicchiarelli/TALE/issues/348) | passaggio per valore (`T0P1`) |
| [0326](proposte/PNT-0326-vettore-posseduto-nel-frame.md) | [#349](https://github.com/gpicchiarelli/TALE/issues/349) | possesso nel frame (`T0M1`) |
| [0327](proposte/PNT-0327-prestito-immutabile-call-scoped.md) | [#349](https://github.com/gpicchiarelli/TALE/issues/349) | prestito immutabile limitato alla chiamata (`T0R1`) |
| [0328](proposte/PNT-0328-doppio-prestito-immutabile.md) | [#349](https://github.com/gpicchiarelli/TALE/issues/349) | doppio prestito immutabile (`T0B1`) |

### Moduli e collegamento separato

| PNT | Questione | Contratto |
| --- | --- | --- |
| [0329](proposte/PNT-0329-collegamento-due-oggetti-talo.md)…[0332](proposte/PNT-0332-interfaccia-binaria-parametrica-moduli.md) | [#350](https://github.com/gpicchiarelli/TALE/issues/350) | collegamento di due TALO, moduli sorgente minimi, interfaccia a due simboli e TALI v1 parametrica |
| [0333](proposte/PNT-0333-codegen-collegamento-guidati-interfaccia.md)…[0336](proposte/PNT-0336-firma-binaria-omogenea-tali.md) | [#351](https://github.com/gpicchiarelli/TALE/issues/351) | generazione e collegamento guidati dall’interfaccia, importi parametrici, firme nullarie e binaria |
| [0337](proposte/PNT-0337-collegamento-tre-moduli-due-interfacce.md)…[0340](proposte/PNT-0340-ordine-oggetti-indipendente.md) | [#352](https://github.com/gpicchiarelli/TALE/issues/352) | tre moduli, dipendenza transitiva, grafo a diamante e ordine indipendente degli oggetti |
| [0341](proposte/PNT-0341-pacchetto-oggetti-talo.md)…[0344](proposte/PNT-0344-ordinamento-topologico-grafo-talo.md) | [#353](https://github.com/gpicchiarelli/TALE/issues/353) | pacchetti TALP v1 e v2, grafo derivato dai metadati TALO e ordinamento topologico |
| [0345](proposte/PNT-0345-piano-topologico-parametrico.md)…[0349](proposte/PNT-0349-pacchetto-topologico-cinque-oggetti.md) | [#354](https://github.com/gpicchiarelli/TALE/issues/354) | piano, pacchetto topologico ed emissione generale per due–quattro oggetti e poi cinque |

### Rappresentazione intermedia minima

[PNT-0350](proposte/PNT-0350-rappresentazione-intermedia-minima.md)…
[PNT-0358](proposte/PNT-0358-diagnostica-rim1-strutturata.md) sono **Accettate**
([#355](https://github.com/gpicchiarelli/TALE/issues/355)): RIM1 tipizzata,
sequenze e testo UTF-8 compatti, viste byte con lunghezza verificata, ingresso
esterno della parte posteriore e diagnostica strutturata TRD1.

## Proposte aperte

Le PNT non Accettate devono essere considerate separatamente dal canone. Sono
in stato **Bozza**:

| PNT | Area | Che cosa descrivono |
| --- | --- | --- |
| [0011](proposte/PNT-0011-concorrenza-strutturata.md) | Concorrenza | compiti strutturati con determinismo osservabile |
| [0014](proposte/PNT-0014-ottimizzazione-isa-piattaforma.md) | Ottimizzazione | politica sull’intero insieme di istruzioni della piattaforma |
| [0359](proposte/PNT-0359-nucleo-semantico-dialetti-interoperabili.md)…[0411](proposte/PNT-0411-osservazioni-fase-calcolate-risultati-inoltrati.md) | Nucleo semantico | calcolo funzionale, TALE-0 semantica ([0363](proposte/PNT-0363-tale-zero-semantica-v1.md)), RI generale ([0364](proposte/PNT-0364-ri-generale-a-blocchi-v1.md)), prodotti, somme, risultati e osservazioni di fase |
| [0412](proposte/PNT-0412-ingresso-sorgente-esterno-catena-rim1.md)…[0479](proposte/PNT-0479-verifiche-binarie-comando-unificato.md) | Comando unificato | ingresso sorgente esterno e [comando unico](proposte/PNT-0414-ingresso-unificato-del-compilatore.md) da uno a quattro file `.tale` fino al Mach-O, con moduli e parte anteriore composta |

Una Bozza può possedere già un prototipo e prove verdi senza per questo
vincolare il progetto. Lo stato di attuazione di ciascuna è in
[`STATO.md`](../progetto/STATO.md).

## Come usare questa mappa

Per una modifica al formato TALO non serve leggere tutte le PNT F3: si parte
dalla PNT-0002 e dalle dipendenze esplicite pertinenti. Per una modifica al
analizzatore aritmetico si parte da PNT-0013, PNT-0016 e dalla testa vigente della
famiglia F3. Per una modifica al processo si parte da PNT-0000 e PNT-0015.

Il criterio è seguire la responsabilità, non il numero più recente.
