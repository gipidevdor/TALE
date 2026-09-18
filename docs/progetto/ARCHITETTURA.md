# Architettura del progetto

L’architettura di TALE comprende sia la catena di compilazione sia il modo in
cui il deposito rappresenta norma, codice e prove. Le due cose devono restare
allineate: una catena tecnicamente elegante ma priva di autorità normativa è
instabile; una norma senza attuazione o evidenza resta soltanto una decisione
da realizzare.

## La catena di compilazione

```text
                                  ┌──────────────┐
sorgente TALE ──→ TALE-0 ──→ RI ──→ AArch64     │
                                  └──────┬───────┘
                                         ↓
                                     taleas
                                         ↓
                                       TALO
                                         ↓
                                     taleld
                                         ↓
                                      Mach-O
```

`talec` governa il passaggio dal sorgente alle forme di più basso livello;
`taleas` codifica le istruzioni nel formato oggetto TALO; `taleld` valida e
collega l’oggetto in un eseguibile Mach-O. Nel profilo minimo attuale `talec`
può produrre direttamente il testo AArch64 o il TALO necessario alla
terminazione del processo. Tale percorso diretto è una proprietà del profilo,
non una ridefinizione dell’architettura completa.

### Verticale eseguibile del compilatore

Il primo percorso che assume la forma di un compilatore invocabile è ora:

```text
file .tale
    ↓  involucro meccanico, nessuna analisi ospitante
parte anteriore Seed scalare ───┐
                               ├─→ T0Z1 ─→ trasformatore Seed comune ─→ RIG1 ─→ TALO ─→ Mach-O
parte anteriore Seed composta ──┘                                      TRG1 ↗     TRG1 ↗
              │
              └─ incompatibile → parte anteriore storica ─→ RIM1 ─→ Mach-O
                                  TFD1 ↗                    TRD1 ↗
```

RIM1 `0…9` e la relativa parte posteriore appartengono al canone
PNT-0350…0358. PNT-0412 aggiunge l'ingresso sorgente esterno; PNT-0413 appende
nel candidato i discriminanti `10…14` per aggregati, memoria e prestiti;
PNT-0414 fonde l'ingresso pubblico e rende interna a Seed la scelta della forma
minima sufficiente. PNT-0415 porta nello stesso comando una prima classe che
combina funzioni, chiamate, legami, calcoli e risultati composti e la conserva
in RIG1. PNT-0416 aggiunge una parte anteriore scalare da sorgente a T0Z1,
seguita dal trasformatore RIG1 separato, e il controllo che unisce un `RisultatoIntero` nella
parte composta. PNT-0417 porta i legami `sia` immutabili nella stessa
grammatica scalare: diventano scope T0Z1 annidati e valori virtuali RIG1,
senza memoria implicita o nuovi profili. PNT-0418 porta anche l'iterazione
finita nello stesso percorso: T0I1 resta interno al parser, mentre T0Z1 e RIG1
espongono la riduzione e il suo arco all'indietro. PNT-0419 fa convergere anche
la coppia T0D1: l'indice del ciclo raggiunge un accesso totalizzato RIG1, senza
indirizzamento a memoria e senza un nuovo profilo. PNT-0420 riusa T0A1 soltanto
come normalizzazione interna: il vettore binario nominato confluisce in T0Z1 e
nelle operazioni RIG1 di prodotto, senza esporre un formato o un profilo.
PNT-0421 conserva quel prodotto come valore virtuale dominante durante il
ciclo e lo accede con indice calcolato tramite il codice candidato RIG1 `20`;
la costruzione non viene duplicata nel corpo.
PNT-0422 fonde quella verticale col descrittore PNT-0324: il valore `u64` da
uno a tre elementi attraversa T0Z1, RIG1, una sola cella del telaio e TALO,
mentre l'accesso totalizzato usa spostamento, maschera e selezione condizionale
senza derivare indirizzi. I codici candidati RIG1 `21` e `22` non introducono
un profilo.
PNT-0423 conserva lo stesso tipo `5` oltre il confine di procedura: il normale
`chiama` confronta la firma e trasferisce il descrittore in `X0`, il normale
`parametro` lo deposita nel telaio del chiamato e l'accesso totalizzato riusa
il codice `22`. T0P1 resta soltanto una normalizzazione storica interna e non
un percorso pubblico.
PNT-0424 distingue quindi la cella posseduta di tipo `6`; PNT-0425 applica il
tipo prestato `7` soltanto al parametro del chiamato. La RIG1 conserva
proprietario e prestito come tipi distinti, mentre il backend materializza
l'indirizzo esclusivamente nell'arco di chiamata e non lo rende un valore RI.
PNT-0426 ammette la stessa relazione due volte con proprietari distinti:
ordine e non alias sono verificati prima del backend, che materializza i due
indirizzi in `X0`/`X1`. T0M1, T0R1 e T0B1 restano oracoli storici di
migrazione, non profili pubblici.
PNT-0427 aggiunge un ingresso per due unità, non una RI modulare alternativa:
la parte anteriore Seed convalida `modulo`/`esporta`/`usa` sui due testi distinti,
risolve l'unico legame ammesso e produce procedure RIG1 ordinarie. Il percorso
Accettato a due TALO resta separato e verificato; backend e collegatore comuni
non ricevono un selettore di profilo.
PNT-0428 aggiunge nello stesso comando la seconda strategia modulare già
normata: la libreria produce TALI e TALO in stadi distinti, il principale
consuma quella TALI e produce il proprio TALO, quindi il collegatore riceve i
due oggetti. Il coordinatore non ricostruisce i formati e può soltanto
conservarli o passarli allo stadio successivo.
PNT-0429 sostituisce nei due stadi pubblici interessati l'associazione
posizionale chiusa con i prodotti PNT-0333: il TALO conserva l'ordine degli
importi e il collegatore raggiunge le definizioni confrontando i nomi. I
confini e il comando non cambiano.
PNT-0430 innesta quindi il piano PNT-0334 negli stessi stadi: il principale
può dichiarare uno o due importi, il layout TALO è derivato dalla quantità e
dall'ordine effettivi e il collegatore percorre soltanto le rilocazioni
prodotte. La TALI completa del comando e le TALI minime accettate dallo stadio
autonomo verificano che il consumo resti guidato dall'interfaccia.
PNT-0431 integra la firma nullaria PNT-0335 senza un nuovo percorso pubblico:
la libreria produce una TALI da 108 byte, il principale verifica arità e tipo
del record `costante`, quindi genera direttamente `BL` senza un valore in `X0`.
Il collegatore accetta soltanto la coppia di TALO 258/259 definita dal prodotto
Accettato e rifiuta gli incroci con gli oggetti PNT-0430.
PNT-0432 integra nello stesso percorso la firma binaria PNT-0336: la TALI da
126 byte governa `somma(20, 22)`, il principale conserva l'ordine sorgente nei
registri `X0`/`X1` e il collegatore accetta soltanto la coppia TALO 297/264.
PNT-0433 estende lo stesso comando alle tre unità PNT-0337. I due produttori
TALI e i due compilatori di libreria restano invocazioni separate; il
principale riceve entrambe le TALI e il collegatore riceve i tre TALO. Il
coordinatore conserva cinque file intermedi ma non ne interpreta nomi, firme o
rilocazioni.
PNT-0434 mantiene la stessa invocazione ma realizza PNT-0338: il compilatore di
`matematica` riceve esplicitamente `algebra.tali`, produce una TALI autonoma e
un TALO non foglia con due rilocazioni; il compilatore di `applicazione` riceve
soltanto `matematica.tali`. Il collegatore Seed distingue le terne complete e
rifiuta gli incroci con PNT-0337.
PNT-0435 estende gli stessi ruoli al diamante PNT-0339. `matematica` e
`calcolo` ricevono la stessa sequenza `algebra.tali`, producono TALI/TALO
autonomi e il principale riceve soltanto le due interfacce derivate. Il
collegatore Seed riceve quattro TALO e converge sull'unica definizione
`_incrementa`; il coordinatore non interpreta il grafo.
PNT-0436 applica allo stesso confine la classificazione PNT-0340: il
coordinatore passa i quattro TALO in un ordine non canonico stabile e il
collegatore Seed ne determina i ruoli dal contenuto completo, rifiuta duplicati
o corruzioni e normalizza prima del collegamento. L'ordine dei sorgenti e delle
TALI non cambia.
PNT-0437 applica PNT-0341 allo stesso percorso: un primo stadio Seed produce
TALP v1 dai quattro TALO completi e un secondo stadio Seed riceve soltanto il
pacchetto, ne verifica delimitazione e consumo e produce il Mach-O. I quattro
TALO restano prodotti autonomi; `oggetti.talp` è un ottavo artefatto
conservabile, non una nuova rappresentazione dei moduli.
PNT-0438 sostituisce il confine della sola invocazione comune con TALP v2
PNT-0342: i due moduli minimi, i tre indipendenti e il diamante usano lo stesso
produttore parametrico e lo stesso consumatore Seed con `N=2`, `N=3` o `N=4`.
Il minimo non viene più appiattito in RIG1; TALI e TALO restano autonomi. Le
famiglie non comprese nel dominio chiuso PNT-0342 conservano i collegatori
precedenti e TALP v1 resta nel prodotto Accettato dedicato.
PNT-0439 compone nel caso `N=4` il prodotto Accettato PNT-0343: il consumatore
TALP deriva algebra, matematica, calcolo e principale da importi e definizioni
nelle sezioni `SIMBOLI`/`STRINGHE`, poi autentica integralmente gli oggetti e
produce lo stesso Mach-O. Il pacchetto e il coordinatore ospite non cambiano.
PNT-0440 sostituisce quindi la classificazione iniziale con il pianificatore
Accettato PNT-0344: produttore e consumatore costruiscono il piano topologico,
applicano lo spareggio lessicografico e rifiutano i cicli prima della stessa
autenticazione chiusa. PNT-0441 porta poi il pianificatore parametrico Accettato
PNT-0345 nello stesso percorso: `N=2`, `N=3` e `N=4` usano un solo algoritmo
topologico, mentre il conteggio seleziona l'emettitore storico soltanto dopo il
piano. PNT-0442 integra infine PNT-0346 e PNT-0347: il prodotto topologico
delimita ed estrae i TALO, calcola il piano e affida layout e `CALL26` a un solo
emettitore generale, mantenendo chiuso il dominio pubblico a `N=2…4`.
PNT-0443 torna quindi al confine anteriore ed elimina la divergenza residua:
anche la parte composta restituisce T0Z1, e
`TalecRIG1ParteAnterioreDaT0Z` instrada forme scalari e composte nello stesso
prodotto di abbassamento. I due seedbc anteriori restano segmentati
soltanto per `FILE_CAP`; non rappresentano profili differenti.
PNT-0444 rende parametrico il primo percorso composto: le dichiarazioni
effettive alimentano la tabella nominale minima, i riferimenti sono risolti
prima di T0Z1 e le dimensioni dei record attraversano l'abbassatore comune.
PNT-0445 applica lo stesso passaggio ai due osservatori della composizione
PNT-0411 e produce entrambe le somme con un solo costruttore T0Z1; i quattro
nomi residui e il grafo di controllo restano delimitati. PNT-0446 legge anche
i due verificatori e il consumatore, risolve tutte le cinque chiamate e deriva
i record T0Z1/RIG1; soltanto l'ingresso `principale` conserva il nome fisso.
PNT-0447 estrae il controllo di unicità e la risoluzione in una tabella
compatta di intervalli sorgente, condivisa da PNT-0405, PNT-0406 e PNT-0411;
la classe PNT-0406 legge ora anche i nomi dei due produttori e li conserva nei
due confini binari. PNT-0448 divide nella stessa classe la raccolta delle tre
testate dalla lettura dei corpi: la prima fase Seed produce una tabella interna
da 24 byte, la seconda consuma soltanto gli intervalli convalidati e la
costruzione T0Z1 avviene dopo il successo di entrambi i passaggi. PNT-0449
generalizza infine i due corpi osservatore: la forma postfix, l'albero T0Z1 e
la sequenza RIG1 sono prodotti dai percorsi aritmetici comuni, mentre firme,
tipi, coda composta e formati restano invariati. PNT-0450 aggiunge a ciascun
osservatore un solo legame `Intero` immutabile: l'inizializzatore usa ambiente
vuoto, il corpo risolve l'indice locale 0 e RIG1 riusa la stessa destinazione
virtuale a ogni lettura. PNT-0451 estende l'ambiente a un secondo legame di
indice 1: il suo inizializzatore deve leggere il primo, il corpo deve leggere
il secondo e l'abbassamento conserva entrambe le valutazioni nel DAG. PNT-0452
antepone a questo ambiente zero o un parametro `Intero`: la firma e la chiamata
concordano, il parametro usa un indice distinto dai locali e il chiamante
riutilizza un letterale SSA equivalente quando già disponibile.
PNT-0453 consente infine alla chiamata unaria di usare una misura aritmetica
chiusa: il frontend Seed ne controlla ogni risultato nel dominio `0…65535` e
la normalizza nel letterale T0Z1 equivalente, lasciando invariato RIG1.
PNT-0454 aggiunge nel chiamante un legame locale `Intero` inizializzato da una
somma di letterali: T0Z1 conserva il legame all'indice 0 e sposta i due
risultati agli indici 1/2; RIG1 emette la somma una volta e ne riusa la stessa
destinazione nelle due chiamate. Operandi e somma forniscono anche i valori
attesi, così il contratto di risorse del backend resta invariato.
PNT-0455 antepone una base letterale e rende la misura dipendente da quel locale:
T0Z1 conserva gli indici `0/1/2/3`, RIG1 riusa l'unica definizione della base
come entrambi gli operandi e conserva un'unica definizione della misura per i
due osservatori. Il grafo usa quindici componenti e non amplia il contratto.
PNT-0456 estrae lo stesso grafo in `coordina(base: Intero)`: T0Z1 conserva il
parametro, tre locali e la settima procedura `principale`; RIG1 mantiene il
caricamento del parametro e la chiamata esplicita dall'involucro nullario.
PNT-0457 rende nominali coordinatrice, parametro, misura e risultati: T0Z1
conserva procedura e parametro, risolve i legami negli indici locali e RIG1
conserva il nome della coordinatrice senza cambiare codifica o grafo SSA.
PNT-0458 rende infine parametrica la sequenza scalare della coordinatrice entro
il limite già vigente: con zero misure locali il parametro alimenta direttamente
valori attesi e osservatori e i risultati occupano gli indici `0/1`; con una
misura restano gli indici `0/1/2`. PNT-0459 lascia invariata tale procedura ma
permette a `principale` di ricavarne l'argomento da un accesso totalizzato a
vettore compatto, composto con nodi T0Z1 e operazioni RIG1 già esistenti.
PNT-0460 antepone all'arco verso la coordinatrice una chiamata al secondo
osservatore: il risultato dell'accesso `%2` produce `%3`, poi la coordinatrice
produce `%4`; T0Z1 conserva la medesima composizione annidata.
PNT-0461 rende nominale la scelta fra i due osservatori: l'indice `0` o `1`
attraversa T0Z1/RIG1 senza nuovi nodi o operazioni, e il primo osservatore rende
la trasformazione dell'ingresso osservabile prima della coordinatrice.
PNT-0462 separa quel ruolo dagli osservatori: `preparaFase` è raccolta come
ottava procedura unaria, usa l'indice `5` nei due confini e sposta la
coordinatrice all'indice `6`, senza nuovi nodi, operazioni o ABI.
PNT-0463 rende composto quel confine: la fase costruisce un
`Prodotto[Intero,Intero]` con `forma_prodotto`, la coordinatrice riceve lo stesso
tipo per valore e lo riduce con `componente_prodotto`; T0Z1 conserva il nodo
prodotto e l'accesso totalizzato, mentre `principale` annida le due chiamate
senza ricostruzioni ospitanti.
PNT-0464 proietta in ordine entrambe le componenti del prodotto: la prima
alimenta il cammino sintattico ed è anche il ripiego della coordinatrice, la
seconda alimenta il cammino dei tipi. Le due destinazioni SSA restano distinte
e il contratto massimo resta di sedici componenti.
PNT-0465 sostituisce nella coordinatrice la riduzione scalare con una selezione
fra i due esiti composti: due blocchi di ramo confluiscono in un'unione
`Somma[Intero,Intero]`, restituita e recuperata soltanto in `principale`. I nove
valori virtuali restano entro sedici; il deposito interno delle componenti usa
diciannove delle 32 celle ammesse.
PNT-0466 conserva la coordinatrice e richiama poi il consumatore storico
`combina` da `principale`: l'esito selezionato, `errore(0)` e il ripiego zero
attraversano una chiamata ternaria distinta. Il documento resta di otto
procedure e non introduce nuovi nodi, operazioni o ABI.
PNT-0467 conserva lo stesso grafo ma produce il carico del secondo esito con
la chiamata unaria `sondaSintassi(1)`: il valore scalare è definito una volta,
alimenta la costruzione `errore` e precede la chiamata ternaria in T0Z1/RIG1.
PNT-0468 sostituisce anche il ripiego finale zero con `sondaTipi(1)`: la
seconda chiamata è ordinata dopo la costruzione dell'errore, riusa il letterale
uno e alimenta direttamente il terzo argomento della totalizzazione.
PNT-0469 sostituisce la costruzione diretta dell'errore con la chiamata
binaria `controllaSintassi(0, sondaSintassi(1))`: T0Z1 e RIG1 conservano il
verificatore nominato e l'esito strutturato ottenuto alimenta direttamente il
secondo argomento di `combina`.
PNT-0470 sostituisce il ripiego scalare diretto con
`recupera(controllaTipi(0, sondaTipi(1)), 1)`: RIG1 conserva la seconda
verifica strutturata attraverso `salta_somma`, due bracci e un blocco di
unione parametrico; soltanto lo scalare unito alimenta il terzo argomento.
PNT-0471 nomina lo stesso esito in `r: RisultatoIntero`: T0Z1 conserva il
legame e il riferimento locale zero, mentre RIG1 valuta la catena una volta e
riusa il valore SSA nel medesimo grafo di recupero.
PNT-0472 usa quel medesimo locale anche come secondo argomento strutturato di
`combina`: T0Z1 conserva due riferimenti risolti verso il locale zero e RIG1
inoltra e ispeziona un'unica definizione SSA, senza ripetere la verifica.
PNT-0473 interpone `inoltraDiagnostica`, identità tipata sul risultato: il
parametro e il ritorno composti attraversano un ulteriore confine nominale,
mentre il recupero continua a usare la stessa produzione SSA del locale.
PNT-0474 aggiunge `s: RisultatoIntero`, prodotto dalla verifica sintattica e
inoltrato dall'identità, mentre `r` resta la produzione distinta che controlla
il recupero; i due valori convivono nell'ambito senza fusione o rivalutazione.
PNT-0475 sposta lo scrutinio nel consumatore: `combina` riceve l'esito della
coordinatrice, quello inoltrato da `s` e il distinto `r`, tutti ancora
`RisultatoIntero`, e applica la politica in sette blocchi RIG1 ordinati.
PNT-0476 aggiunge al coordinamento pubblico un secondo candidato Seed per la
grammatica PNT-0407: produce la T0Z1 già definita, che attraversa lo stesso
trasformatore RIG1 e la stessa parte posteriore. Python seleziona soltanto il
primo prodotto Seed riuscito e non riconosce lessico, sintassi o tipi.
PNT-0477 aggiunge il candidato successivo per la grammatica PNT-0408: la T0Z1
già definita attraversa ancora il trasformatore comune, conservando i due
risultati in `X0`…`X3` e il ripiego scalare nel quinto argomento `X4`. Anche in
questo caso il coordinatore ospitante seleziona e trasporta soltanto prodotti
Seed.
PNT-0478 aggiunge il candidato PNT-0409: due verificatori unari costruiscono
risultati dipendenti dai parametri e li consegnano alla stessa politica. La
T0Z1 attraversa il dispatcher comune da 60.000 byte; l'ospite continua a non
riconoscere parametri, alternative, tipi o ABI e `FILE_CAP` resta invariato.
PNT-0479 aggiunge il candidato PNT-0410: i verificatori sono binari e
mantengono distinti valore atteso e osservato, confronto e contenuto d'errore.
La T0Z1 attraversa il dispatcher comune corrente da 62.735 byte; l'ospite
continua a selezionare soltanto prodotti Seed e `FILE_CAP` resta invariato.
RIG1 deriva rispettivamente quindici o sedici componenti senza cambiare
formato, ABI o profilo.
Gli oggetti delle quattro famiglie restano distinti e gli incroci sono rifiutati.
Se più parti anteriori rifiutano lo
stesso sorgente, una diagnosi semantica specifica prevale sul rifiuto sintattico
generico di un ripiego. Il candidato compila così file distinti di tutte le
quindici classi già attuate senza spostare lessico, sintassi, tipi o generazione
in Python e senza aggiungere altri profili. Lo strumento trasporta byte, invoca
la macchina Seed, presenta le diagnostiche e applica facoltativamente la firma
ad hoc; non è un'implementazione alternativa di `talec`.

## La catena di avvio

Un compilatore autonomo non può comparire dal nulla. TALE usa una catena di
avvio a strati:

1. piccoli nuclei macchina, descritti e verificabili, forniscono le operazioni
   indispensabili;
2. la macchina Seed esegue il formato `seedbc`;
3. il traduttore Seed porta i moduli TALE-Seed nel formato eseguibile dalla
   macchina;
4. `taleas`, `taleld` e `talec` sono espressi in TALE-Seed;
5. l’evoluzione successiva dovrà portare gli strumenti oltre Seed e infine
   all’autocompilazione.

Il passaggio 4 è dimostrato nel profilo del primo traguardo. Il passaggio 5 non
è ancora completo.

## Responsabilità delle cartelle

| Albero | Deve contenere | Non deve diventare |
| --- | --- | --- |
| `docs/normativa/` | decisioni formali, indice, proposte, vettori normativi | una raccolta di guide informali non distinguibili dal canone |
| `docs/progetto/` | spiegazioni stabili di identità, architettura e stato | una copia del documento fondativo |
| `docs/terminologia/` | repertorio, corrispondenze e regole redazionali | una fonte normativa concorrente o una rinomina cieca della storia |
| `docs/linguaggio/` | guide leggibili ai profili e ai concetti | una fonte normativa concorrente |
| `docs/agentic/` | metodo operativo, controlli e playbook | documentazione del linguaggio destinata agli utenti |
| `src/bootstrap/` | nuclei macchina e specifiche dell’avvio | una catena parallela affidata all’ambiente ospite |
| `src/seed/` | strumenti ufficiali in TALE-Seed e artefatti associati | una raccolta di riferimenti binari privi del sorgente autorevole |
| `strumenti/` | oracoli, controlli e generatori di sviluppo | il prodotto ufficiale mascherato da supporto |
| `prove/` | criteri e scenari di verifica | una seconda implementazione normativa |

Gli alberi `documentazione/` e `chatgpt/` alla radice sono conservati come
puntatori storici o aree ausiliarie. I nuovi contenuti stabili devono essere
collocati sotto `docs/`.

## Fonti di verità

| Informazione | Fonte autorevole |
| --- | --- |
| Stato di una PNT | `docs/normativa/INDICE.md` più metadati iniziali della proposta |
| Identità generale | PNT-0001 |
| Processo normativo | PNT-0000 e PNT di Processo Accettate |
| Contratto di un formato | PNT Accettata specifica e vettori da essa richiamati |
| Comportamento del prodotto | norma applicabile più sorgente e prova riproducibile |
| Stato di avanzamento | `docs/progetto/STATO.md`, aggiornato da evidenze eseguite |
| Obiettivo e priorità di autocompilazione | `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md` e `PIANO-DELLE-CAPACITA.md`, viste informative |
| Terminologia editoriale | `docs/terminologia/REPERTORIO.md`, subordinato alle PNT Accettate |

Le guide possono rendere più accessibile una fonte, ma devono sempre
permettere di risalire all’originale.

## Criteri di progettazione

La struttura privilegia, nell’ordine, correttezza, sicurezza, compatibilità
normativa, semplicità e verificabilità. Il determinismo viene prima delle
euristiche: artefatti pre-firma prodotti dallo stesso ingresso devono essere
confrontabili byte per byte quando la norma lo richiede.

La parametrizzazione è preferibile alla duplicazione. Un analizzatore capace
di percorrere una catena di operandi deve esprimere tale capacità con un ciclo
e un limite dichiarato; non con settantaquattro rami. Analogamente, una prova
parametrica deve mantenere i casi storici senza richiedere centinaia di copie
dello stesso algoritmo.
