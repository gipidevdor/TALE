# Base fidata

La base fidata comprende ciò che deve comportarsi correttamente perché le
evidenze TALE siano credibili, ma che non è ancora verificato integralmente da
TALE stesso. Questo inventario è informativo e va ridotto nel tempo.

| Elemento | Necessità attuale | Prodotto o verifica | Controllo disponibile | Riduzione prevista |
| --- | --- | --- | --- | --- |
| Nuclei macchina AArch64 | Avviano la macchina di fondazione e scrivono formati minimi | Prodotto di fondazione | confronto con vettori canonici | sostituzione progressiva con strumenti TALE ricompilabili |
| Macchina di fondazione | Esegue il codice storico `seedbc` | Prodotto di fondazione | formato PNT-0007, prove positive e negative | mantenere un nucleo minimo e ricostruibile |
| Sorgenti TALE-Fondazione | Esprimono assemblatore, collegatore e compilatore iniziali | Prodotto | macchina di fondazione e confronti byte per byte | riscrittura nel Profilo di autocompilazione |
| Traduttore di fondazione | Trasforma sorgenti di fondazione in codice della macchina | Prodotto nel perimetro PNT-0012 | confronto con riferimenti committati | ricostruzione da uno strumento TALE |
| Interprete Python di riferimento | Fornisce diagnosi e confronto rapido | Solo verifica | differenziale contro la macchina di fondazione | ridurre il suo ruolo a controllo indipendente |
| Altri strumenti Python | Generano riferimenti, validano formati e orchestrano prove | Solo verifica | confronti incrociati e controlli documentali | sostituire prima validazione e serializzazione con programmi TALE |
| Specifica AArch64 | Definisce le istruzioni della piattaforma | Fonte esterna | catalogo PNT-0003 e prove di codifica | non eliminabile; restringere il sottoinsieme fidato |
| Specifica Mach-O | Definisce il contenitore eseguibile Apple | Fonte esterna | PNT-0004 e riferimenti binari | non eliminabile sulla piattaforma iniziale |
| TALO, TALI, TALP | Separano oggetti, interfacce e pacchetti | TALO è normato; TALI/TALP sono prodotti canonici PNT-0332…0349 | validatori e corpus negativi | verificatori scritti nel Profilo |
| RIM1 | Separa semantica validata e parte posteriore fino alla vista byte con ingresso file | Due prodotti canonici PNT-0350…0358 da 50.559/30.495 byte | validatore Seed, diagnostiche TRD1 posizionate, confine byte-identico e confronto col monolite | sostituire l'involucro ospitante con un caricamento controllato quando necessario |
| Strumenti macOS | Firma ad hoc e avvio degli eseguibili | Solo fase finale di verifica | stato di uscita e confronto pre-firma | la firma resta esterna; il contenuto pre-firma deve essere riproducibile |
| Comandi di costruzione | Ordinano generazione e prove | Orchestrazione | obiettivi `make` e integrazione continua | descrivere ingressi, versioni e risultati senza logica semantica nascosta |
| Passaggi manuali | Approvazione PNT e gestione delle credenziali | Governo | indice, revisione e registri | non automatizzare decisioni normative |

## Misure

Ad ogni incremento si registrano almeno:

- byte e responsabilità dei nuclei macchina fidati;
- procedure del prodotto ancora generate o interpretate soltanto da Python;
- formati verificati dal prodotto e soltanto dall'ambiente ospitante;
- passaggi manuali necessari per ottenere l'artefatto pre-firma;
- eccezioni non rappresentabili in TALE-0 o nella RI;
- generazioni riproducibili disponibili.

Una crescita della base esterna richiede una motivazione e una successiva
condizione di rimozione. Un nuovo strumento Python non è progresso di prodotto
se sostituisce logica che il Profilo deve infine esprimere.

## Ipotesi fidate residue

Si assume che il processore esegua AArch64 come specificato, che macOS carichi
Mach-O secondo il contratto adottato, che il sistema di file conservi i byte e
che gli strumenti di confronto non alterino gli ingressi. La firma ad hoc non
fa parte dell'artefatto deterministico: il confronto avviene prima della firma.

L'autocompilazione completa richiederà di dichiarare versioni, sorgenti,
configurazione e impronte della base rimasta. Nessuna coincidenza fra
generazioni è significativa senza questo perimetro.
