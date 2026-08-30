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
| `talec` | Attuato: profilo aritmetico F2–F3km **e** nucleo di controllo (`talec-funzioni*`) | analisi/emissione F; procedure…iterazione PNT-0318…0322 |
| Nucleo semantico | Oracolo candidato completo nel profilo intero puro; non ancora prodotto né canone | PNT-0361/0362 Bozze, `funzione`, riferimenti risolti, tipi ed effetti vuoti |
| TALE-0 semantica | Confine centrale testuale completo nell'oracolo; primo sottoinsieme binario nel prodotto Seed | PNT-0363/0365/0367/0368/0371…0411 Bozze, sessantacinque `T0Z1` tipizzate e risolte; trentasei prodotti diretti fino a due osservazioni scalari calcolate che alimentano verifiche binarie con risultati composti e ripiego scalare, con T0K1 relegato a oracolo storico; vettore funzionale di riferimento da 108 byte sulla macchina Seed |
| RI generale | Catena candidata separata nel prodotto Seed fino al Mach-O pre-firma, con diagnostica TRG1; non ancora canone | PNT-0364/0366…0411 Bozze; il nuovo profilo calcola due osservazioni in funzioni nulle, le inoltra a verifiche binarie che producono `Somma[Intero,Intero]` e usa un ripiego `Intero`; T0Z1/RIG1/TALO misurano 538/793/1.255 byte, il Mach-O da 20.480 byte è byte-identico all'oracolo; ritorno scalare `X0`, ABI composta `X0`/`X1` e consumo `X0`…`X4` verificati per le uscite 42, 30, 24 e 37 |
| Calcolo funzionale ricorsivo | Oracolo e catena Seed candidati completi; non ancora canone | PNT-0360…0368 Bozze: ricorsione disciplinata, unioni esplicite, confini binari separati e macchina Seed → Mach-O nativo → uscite 55, 120 e 42 |
| Procedure intere | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0318 Accettata, frontend/TALE-0/backend Seed, VM sorgente → Mach-O → uscita 42 |
| Legami locali immutabili | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0319 Accettata, forma `T0V1`, frame AArch64, VM sorgente → Mach-O → uscita 42 |
| Selezione intera pura | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0320 Accettata, forma `T0S1`, `CSET`/`CSEL`, VM sorgente → Mach-O → uscita 42 |
| Ambiti e controllo condizionale | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0321 Accettata, forma `T0C1`, salti e ambiti fratelli, VM sorgente → Mach-O → uscita 42 |
| Iterazione limitata | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0322 Accettata, forma `T0I1`, riduzione immutabile, `B.HS` e arco all'indietro, VM sorgente → Mach-O → uscita 42 |
| Coppia indicizzabile | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0323 Accettata, forma `T0D1`, accesso totalizzato con ripiego e `CSEL`, VM sorgente → Mach-O → uscita 42 |
| Vettore immutabile nominabile | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0324 Accettata, forma `T0A1`, descrittore `u64` da 1…3 elementi, frame e accesso totalizzato, VM sorgente → Mach-O → uscita 42 |
| Passaggio del vettore per valore | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0325 Accettata, forma `T0P1`, descrittore compatto in `X0`, inoltro e accesso totalizzato, VM sorgente → Mach-O → uscita 42 |
| Memoria posseduta nel frame | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0326 Accettata, forma `T0M1`, quattro membri impacchettati in una cella del frame, nessun alias, VM sorgente → Mach-O → uscita 42 |
| Prestito immutabile | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0327 Accettata, forma `T0R1`, `presta(dati)`, durata call-scoped, puntatore di sola lettura in `X0`, VM sorgente → Mach-O → uscita 42 |
| Due prestiti immutabili | Canone Accettato; prodotto nel profilo `talec-funzioni*` | PNT-0328 Accettata, forma `T0B1`, proprietari distinti, puntatori di sola lettura in `X0`/`X1`, VM sorgente → Mach-O → uscita 42 |
| Collegamento separato | Canone Accettato; prodotto Seed dedicato | PNT-0329 Accettata, due TALO indipendenti, simbolo esterno `_incrementa`, rilocazione `CALL26`, VM → Mach-O → uscita 42 |
| Moduli sorgente | Canone Accettato; prodotto Seed dedicato | PNT-0330 Accettata, `modulo`/`esporta`/`usa`, due sorgenti → due TALO → VM → Mach-O → uscita 42 |
| Interfaccia multi-simbolo | Canone Accettato; prodotto Seed dedicato | PNT-0331 Accettata, due esportazioni/usi, due `CALL26` verso offset distinti, VM → uscita 42 |
| Interfaccia binaria di modulo | Canone Accettato; prodotto Seed dedicato | PNT-0332 Accettata, TALI v1 parametrica prodotta e consumata sulla VM → uscita 42 |
| Codegen guidato dall'interfaccia | Canone Accettato; prodotto Seed dedicato | PNT-0333 Accettata, simboli `[incrementa,raddoppia]`/`[raddoppia,incrementa]`, rilocazioni `[0,1]`/`[1,0]`, linker per nome → 42 |
| Importi parametrici | Canone Accettato; prodotto Seed dedicato | PNT-0334 Accettata, piano iterato, TALI minima, TALO 260/261/320 byte, VM → 42 |
| Firme TALI nullarie | Canone Accettato; prodotto Seed dedicato | PNT-0335 Accettata, firme `[1,1,0]`, `costante()` senza argomento sintetico, VM → 42 |
| Firma TALI binaria | Canone Accettato; prodotto Seed dedicato | PNT-0336 Accettata, firme `[1,1,0,2]`, `somma(20, 22)` in `X0`/`X1`, VM → 42 |
| Tre moduli separati | Canone Accettato; prodotto Seed dedicato | PNT-0337 Accettata, due TALI autonome, tre TALO, `somma(incrementa(19),22)`, VM → 42 |
| Dipendenza transitiva | Canone Accettato; prodotto Seed dedicato | PNT-0338 Accettata, `applicazione → matematica → algebra`, tre `CALL26`, VM → 42 |
| Grafo a diamante | Canone Accettato; prodotto Seed dedicato | PNT-0339 Accettata, quattro TALO, sette `CALL26`, `matematica` e `calcolo` → `algebra`, VM → 42 |
| Ordine oggetti indipendente | Canone Accettato; prodotto Seed dedicato | PNT-0340 Accettata, classificazione completa, duplicati/estranei rifiutati, VM → 42 |
| Pacchetto di oggetti | Canone Accettato; prodotto Seed dedicato | PNT-0341 Accettata, TALP v1, quattro lunghezze validate, VM → 42 |
| Pacchetto parametrico | Canone Accettato; prodotto Seed dedicato | PNT-0342 Accettata, TALP v2 con 2–4 TALO, tre esecuzioni VM → 42 |
| Grafo derivato dai metadati | Canone Accettato; prodotto Seed dedicato | PNT-0343 Accettata, `SIMBOLI`/`STRINGHE` → ruoli, validazione integrale separata, VM → 42 |
| Ordinamento topologico | Canone Accettato; prodotto Seed dedicato | PNT-0344 Accettata, risoluzione univoca, spareggio lessicografico, cicli rifiutati, VM → 42 |
| Piano topologico parametrico | Canone Accettato per N=2…4; N=5 in PNT-0348 | PNT-0345 Accettata, N=2…4; il caso cinque resta in PNT-0348 |
| Pacchetto topologico | TALP v2 candidato integrato col piano fino a cinque oggetti; non ancora canone | PNT-0346/0349 Bozza, intervalli validati prima dell'estrazione, piano dai simboli, quattro VM → 42 |
| Emissione generale TALO | Linker candidato senza profili chiusi fino a cinque oggetti; non ancora canone | PNT-0347/0348 Bozza, layout e `CALL26` dal grafo, rinomina verificata, quattro VM → 42 |
| Rappresentazione intermedia minima | Confine candidato serializzato, fornito come file esterno e consumato direttamente fino alla vista byte con lunghezza nominale verificata; non ancora canone | PNT-0350…0358 Bozze, RIM1 profili 0…9, riferimento 421 byte, diagnostica TRD1 sugli ingressi ostili, VM → Mach-O → 42 |
| Sequenza byte e testo UTF-8 compatti | Valore immutabile incorporato di 1…3 byte, accesso totale e UTF-8 canonico; non ancora sequenza generale | PNT-0351 Bozza, `T0Q1`, RIM1 profilo 6, casi positivi/negativi e uscita 42 |
| Sequenza byte parametrica | Descrittore compatto passato per valore; la stessa procedura osserva lunghezze diverse in esecuzione | PNT-0352 Bozza, `T0L1`, RIM1 profilo 7, casi positivi/negativi e uscita 42 |
| Inoltro sequenza byte | Descrittore e lunghezza conservati lungo una pipeline di procedure | PNT-0353 Bozza, `T0N1`, RIM1 profilo 8, firma aggregata a ogni chiamata e uscita 42 |
| Vista byte immutabile | Prefisso variabile di un vettore posseduto, senza copia né fuga del prestito | PNT-0354…0356 Bozze, `T0W1`, RIM1 profilo 9, ABI `X0` puntatore/`X1` lunghezza, somma e legame staticamente provati `1…4`, accesso totalizzato e uscita 42 |

## Che cosa sa fare oggi `talec`

`talec` ufficiale espone due profili canone:

**Profilo aritmetico** (`talec.seed`, PNT-0317): fino a tre binding immutabili
di interi nell’intervallo `0…255`, restituzione aritmetica con `più`, `meno` e
`per`, fino a settantaquattro operandi. L’analisi produce un valore `0…255` e
può emettere AArch64 di terminazione o TALO minimo. Dettagli:
[`profilo-aritmetico.md`](../linguaggio/profilo-aritmetico.md).

**Profilo nucleo di controllo** (`talec-funzioni*`, PNT-0318…0328 Accettate):
procedure intere, legami locali immutabili, selezione pura, ambiti/controllo
terminale, iterazione limitata, coppia, vettore nominabile, passaggio per
valore, possesso nel frame e prestiti call-scoped (singolo e doppio)
(`T0F1`…`T0B1`), fino a Mach-O eseguito sulla Seed VM. Dettagli:
[`profilo-nucleo-controllo.md`](../linguaggio/profilo-nucleo-controllo.md).
I moduli `*-funzioni*` / `*-dati*` / `*-aggregati*` / `*-passaggio-aggregati*`
/ `*-memoria*` / `*-prestiti*` / `*-doppio-prestito*` sono il prodotto ufficiale
di questo nucleo (profilo canone nominato); non sono un tool «ombra» e non
sostituiscono `talec.seed` per F2–F3km.

## Che cosa non va ancora promesso

Il deposito non dimostra ancora:

- il linguaggio TALE completo delineato nel documento fondativo;
- una forma TALE-0 generale per tutti i costrutti previsti;
- il calcolo funzionale ricorsivo come parte del canone Accettato o in RIM1;
  PNT-0360…0411 restano Bozze, pur essendo dimostrate nell'oracolo e, dai
  rispettivi confini osservabili, nel prodotto Seed;
- una RI completa e stabile; RIM1 copre soltanto procedure, locali, selezione,
  controllo terminale, iterazione limitata, la coppia incorporata di T0D1 e la
  sequenza/testo compatta di T0Q1, il parametro `SequenzaByte` di T0L1, il suo
  inoltro in T0N1 e la vista call-scoped di T0W1, pur essendo consumati direttamente;
- procedure oltre i profili Accettati `Intero` (PNT-0318) e i profili candidati
  aggregati omogenei e la firma isolata `(VistaByte, Intero)`;
  PNT-0325 Accettata chiude il passaggio per valore del descrittore compatto;
  PNT-0326 Accettata chiude il possesso di un vettore da quattro membri nel
  frame, senza alias né cessione;
  PNT-0327 Accettata chiude il prestito immutabile call-scoped;
  PNT-0328 Accettata chiude due prestiti immutabili nella stessa chiamata;
- variabili mutabili, assegnazione o ombreggiamento; PNT-0319 Accettata copre
  soltanto legami locali immutabili;
- controllo generale annidato o non terminale; PNT-0321 Accettata copre soltanto
  due blocchi terminali, pur valutando realmente il solo ramo scelto;
- cicli generali, annidati o con uscita anticipata; PNT-0322 Accettata copre
  soltanto una riduzione crescente e finita su intervallo semiaperto;
- vettori vuoti, dinamici, mutabili, annidati, oltre quattro membri o
  restituibili; PNT-0326 Accettata copre un solo vettore da quattro membri
  posseduto dal frame, distinto dal descrittore compatto da uno a tre membri
  di PNT-0324/0325;
- sequenze di ingresso di lunghezza arbitraria, testo modificabile,
  concatenazione o normalizzazione Unicode; PNT-0351…0358 propongono valori
  compatti e una vista immutabile locale limitata a quattro byte e restano Bozze;
- concorrenza strutturata, che resta legata a una PNT non Accettata;
- un assemblatore e un collegatore generali per l’intera piattaforma;
- un sistema di moduli generale: PNT-0329…0345 Accettate chiudono fino a questo varco; PNT-0346…0349 restano Bozze per la coda successiva;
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
3. [PNT-0316](../normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)
   e [PNT-0317](../normativa/proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md)
   sono **Accettate**: processo di consolidamento e testa vigente del profilo
   aritmetico (PNT-0315 **Sostituita**).

Il canone del profilo aritmetico è PNT-0317; la serie storica 0016–0315 resta
agli atti (0315 Sostituita).

## Prossimo incremento utile

PNT-0316/0317 sono **Accettate** ([#346](https://github.com/gpicchiarelli/TALE/issues/346)).
PNT-0318…0322 sono **Accettate** ([#347](https://github.com/gpicchiarelli/TALE/issues/347));
PNT-0323…0325 sono **Accettate** ([#348](https://github.com/gpicchiarelli/TALE/issues/348));
PNT-0326…0328 sono **Accettate** ([#349](https://github.com/gpicchiarelli/TALE/issues/349)):
nucleo di controllo, aggregati, possesso e prestiti call-scoped
(`T0F1`…`T0B1`) nel **profilo canone nominato** `talec-funzioni*` (distinto da
`talec.seed` / F2–F3km).
PNT-0329…0332 sono **Accettate** ([#350](https://github.com/gpicchiarelli/TALE/issues/350)):
nucleo moduli (collegamento separato, sorgente minimi, due simboli, TALI v1).
PNT-0333…0340 sono **Accettate** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)/[#352](https://github.com/gpicchiarelli/TALE/issues/352));
PNT-0333…0340 sono **Accettate** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)/[#352](https://github.com/gpicchiarelli/TALE/issues/352));
PNT-0333…0340 sono **Accettate** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)/[#352](https://github.com/gpicchiarelli/TALE/issues/352));
PNT-0333…0340 sono **Accettate** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)/[#352](https://github.com/gpicchiarelli/TALE/issues/352));
PNT-0333…0344 sono **Accettate** ([#351](https://github.com/gpicchiarelli/TALE/issues/351)/[#352](https://github.com/gpicchiarelli/TALE/issues/352)/[#353](https://github.com/gpicchiarelli/TALE/issues/353));
PNT-0345…0345 sono **Accettate** ([#354](https://github.com/gpicchiarelli/TALE/issues/354)).
Prossimo varco tipico: PNT-0346 (pacchetto topologico). Evidenza (N=2, N=3, N=4 via verifica-piano-parametrico-tale + prova-taleld-piano-parametrico-vm):
`make verifica-piano-parametrico-tale`, `make prova-taleld-piano-parametrico-vm`.
Niente F3kn; niente merge `talec-funzioni*` → `talec.seed`; niente 0346+ qui.

Le PNT-0318…0358 devono attraversare il processo
senza anticiparne l'accettazione. La RIM1 minima è ora osservabile, consumata
direttamente e provata per una vista immutabile su memoria posseduta, con
puntatore in `X0`, lunghezza in `X1` e durata confinata alla chiamata. Il
PNT-0356 collega ora la prova di capacità a un legame immutabile, conservando
definizione e lettura locale in RIM1. PNT-0357 propone ora il file RIM1 esterno:
la parte anteriore con traduttore occupa 49.792 byte e la parte posteriore
RIM1→Mach-O o TRD1 30.495, con confine da 421 byte e risultato valido
byte-identico al monolite storico da 64.780. PNT-0358 propone il risultato
d'errore strutturato con codice e posizione. PNT-0359 e PNT-0360 aprono ora il
percorso funzionale: oracolo e prodotto Seed dimostrano ricorsione disciplinata
fino al Mach-O nativo con uscite 55 e 120. PNT-0364…0411 trasferiscono il
confine in `RI-generale-v1`/`RIG1`, lasciando RIM1 invariata, selezionano
`MUL` dai dati d'ingresso, trasportano un risultato attraverso un parametro
di blocco, dispongono un prodotto binario, analizzano esaustivamente una somma
binaria locale e portano prodotti incorporato, nominato e riusato dal sorgente
alla T0Z1 centrale e alla RIG1 fino all'uscita 42 sulla macchina
Seed. Il legame composto binario monouso è risolto ed eliminato prima della RI;
quando entrambe le componenti sono usate, PNT-0374 lo conserva in T0Z1 e genera
una sola costruzione RIG1. PNT-0375 elimina T0A1 dal percorso candidato di
questo caso e produce direttamente la T0Z1 byte-identica. PNT-0376 generalizza
il frontend diretto al prodotto nominato monouso; PNT-0377 porta sullo stesso
varco la coppia incorporata. Gli artefatti diretti riusato/nominato/incorporato
misurano 36.232/36.124/33.775 byte dopo la validazione condivisa PNT-0390;
PNT-0387, PNT-0388 e PNT-0389 restano isolate. I percorsi migrati misurano
64.418/64.310/64.194 byte. PNT-0378 conserva
due componenti aritmetiche nella T0Z1/RIG1 da 108 byte e usa un frontend
separato da 43.128 byte; il TALO da 340 byte e il Mach-O terminano con 42.
PNT-0379 conserva un legame intero precedente nella T0Z1 da 124 byte e ne
riusa un solo valore virtuale nella RIG1 da 102 byte; il frontend da 46.456
byte produce TALO da 332 byte e Mach-O con uscita 42. PNT-0380 annida due
legami interi nella T0Z1 da 156 byte e li elimina in due valori virtuali RIG1
condivisi; RIG1 110 byte, TALO 348 byte, frontend 46.624 byte e uscita 42.
PNT-0381 compone una procedura unaria, un legame locale e una chiamata: T0Z1
169 byte, RIG1 151 byte, TALO 420 byte, frontend 63.986 byte e uscita 42.
PNT-0382 distingue due parametri e due argomenti nella stessa composizione:
T0Z1 191 byte, RIG1 159 byte, TALO 436 byte, frontend 64.137 byte e uscita 42.
PNT-0383 inoltra poi il risultato di questa chiamata binaria a una seconda
procedura unaria: T0Z1 257 byte, RIG1 231 byte, TALO 559 byte, frontend 64.540
byte e uscita RI e nativa 42. PNT-0384 nomina il risultato composto in un
legame locale e lo usa due volte senza ricalcolo: T0Z1 289 byte, RIG1 239 byte,
TALO 575 byte, frontend 64.744 byte e uscita RI e nativa 42. PNT-0385 conserva
due risultati unari distinti come argomenti ordinati di una chiamata binaria:
T0Z1 269 byte, RIG1 240 byte, TALO 567 byte, frontend 64.588 byte e uscita RI
e nativa 42. PNT-0386 conserva gli stessi risultati in due legami distinti:
T0Z1 301 byte, RIG1 240 byte, TALO 567 byte, frontend 64.836 byte e uscita RI
e nativa 42. PNT-0387 distingue anche le procedure `incrementa` e `raddoppia`:
T0Z1 354 byte, RIG1 302 byte, TALO 681 byte, frontend dedicato 55.167 byte e
uscita RI e nativa 42; inversione e alias producono rispettivamente 54 e 32.
PNT-0388 riusa poi il risultato di `incrementa(12)` sia presso `aumenta` sia
nella chiamata finale: T0Z1 352 byte, RIG1 294 byte, TALO 671 byte, frontend
dedicato 56.272 byte con 9.264 byte di margine e uscita RI e nativa 42. La
sostituzione con il letterale equivalente resta fuori dal profilo.
PNT-0389 dirama invece `incrementa(8)` verso `aumenta` e `raddoppia`, poi
ricompone i risultati distinti: T0Z1 433 byte, RIG1 365 byte, TALO 793 byte,
frontend dedicato 57.725 byte con 7.811 byte di margine e uscita RI e nativa
42. L'inversione produce 48 e gli alias producono 36 o 54. PNT-0390 rende i
consumatori mutuamente esclusivi: T0K1 620 byte, T0Z1 337 byte, RIG1 438 byte,
TALO 816 byte e uscita RI e nativa 42; il selettore vero produce 24. La
macchina Seed usa stadi da 42.744/13.092/14.546/25.407/8.080 byte e rifiuta
anche il tipo corrotto della testata dell'alternativa. PNT-0391 sostituisce i
primi due stadi candidati con una parte anteriore monostadio da 52.936 byte: riceve il
sorgente, produce direttamente la stessa T0Z1 da 337 byte e lascia T0K1 al
solo oracolo storico. RIG1, TALO, Mach-O e uscite restano invariati. PNT-0392
introduce poi `RisultatoIntero`: T0Z1 116 byte, RIG1 216 byte, TALO 506 byte e
stadi Seed 20.667/2.354/31.967/6.840 byte conservano variante e contenuto lungo
due chiamate; `errore(7)` gestito produce 42 e `successo(24)` produce 24.
PNT-0393 nomina il risultato in un legame immutabile: T0Z1 132 byte e stadi
Seed 21.359/2.829/31.967/6.840 byte conservano tipo e ambito; RIG1/TALO/Mach-O
restano byte-identici a PNT-0392 e le uscite restano 42/24. PNT-0394 passa il
legame a `gestisce(esito: RisultatoIntero)`: T0Z1/RIG1/TALO misurano
179/272/619 byte, gli stadi Seed 22.535/3.972/32.198/7.292 byte e il parametro
composto attraversa `X0`/`X1` con uscite 42/24. PNT-0395 aggiunge
`ripiego: Intero`: T0Z1/RIG1/TALO misurano 198/280/635 byte, gli stadi Seed
22.882/4.170/32.230/7.356 byte e l'ABI `X0`/`X1`/`X2` produce 42/24/37.
PNT-0396 aggiunge `base: Intero` e `incremento: Intero`: il ripiego è la loro
somma reale nel blocco d'errore; T0Z1/RIG1/TALO misurano 233/302/675 byte, gli
stadi Seed 23.484/4.596/32.318/7.516 byte e l'ABI
`X0`/`X1`/`X2`/`X3` conserva le uscite 42/24/37. PNT-0397 nomina la somma in
un legame locale: T0Z1 cresce a 249 byte, gli stadi Seed misurano
23.869/4.754/32.318/7.516 byte e l'eliminazione pura e monouso torna agli
stessi RIG1/TALO/Mach-O di PNT-0396. PNT-0398 aggiunge `ripiego` come alias
tipato del locale `parziale`: T0Z1 cresce a 265 byte, gli stadi Seed misurano
24.280/4.924/32.318/7.516 byte e l'alias è eliminato senza cambiare ABI o
risorse. PNT-0399 rende il secondo legame una nuova somma dipendente:
T0Z1/RIG1/TALO crescono a 281/310/691 byte, gli stadi Seed misurano
25.676/5.060/32.350/7.580 byte e il criterio delle celle effettivamente
indirizzate accetta dodici accessi in diciotto posizioni riservate. PNT-0400
riusa `parziale` sia nel secondo sia nel terzo calcolo: T0Z1/RIG1/TALO
misurano 313/318/707 byte, gli stadi Seed 24.989/5.348/32.382/7.644 byte e
tredici celle sono indirizzate in venti posizioni riservate. PNT-0401 porta
`parziale` attraverso la diramazione verso due blocchi dominati: T0Z1/RIG1/TALO
misurano 334/385/771 byte, gli stadi Seed 25.247/5.806/32.650/7.900 byte e
quindici celle sono indirizzate in ventiquattro posizioni riservate. Il
PNT-0402 riunisce poi i valori dei due rami in un parametro `Intero` e lo
consuma in una somma successiva: T0Z1/RIG1/TALO misurano 366/416/779 byte, gli
stadi Seed 27.635/6.168/32.774/7.932 byte e sedici celle sono indirizzate in
ventisei posizioni riservate. PNT-0403 inoltra direttamente `parziale` dal
ramo falso e riusa il parametro di `unione` nelle somme di `ripiego` e
`totale`: T0Z1/RIG1/TALO misurano 382/416/779 byte, gli stadi Seed
27.759/6.328/32.774/7.932 byte e le sedici celle indirizzate restano entro
ventisei posizioni riservate. PNT-0404 trasporta invece due componenti
ordinate attraverso la stessa `unione`: i due predecessori usano `salta_con`
di arità due e la continuazione riceve parametri distinti. T0Z1/RIG1/TALO
misurano 403/417/779 byte, gli stadi Seed 26.167/6.388/32.778/7.932 byte e le
uscite native sono 42/24/30; il fotogramma conserva sedici celle indirizzate
in ventisei posizioni riservate. PNT-0405 trasporta quindi un solo
`RisultatoIntero` attraverso l'unione: variante e contenuto occupano un
parametro `Somma[Intero,Intero]` e alimentano `salta_somma` nella
continuazione. T0Z1/RIG1/TALO misurano 160/325/610 byte, gli stadi Seed
22.216/4.077/34.215/7.256 byte e le uscite native sono 42/24/30; il
fotogramma di `principale` conserva sedici celle indirizzate in diciotto
posizioni riservate. PNT-0406 conserva poi due risultati composti locali
prodotti da `iniziale()` e `alternativo()`: T0Z1/RIG1/TALO misurano
176/330/585 byte, gli stadi Seed 22.059/3.378/35.665/7.156 byte e le uscite
native 42/30/24 provano la priorità dei due recuperi; il fotogramma resta entro
quattordici posizioni. PNT-0407 inoltra poi i due risultati insieme a
`gestisce`: T0Z1/RIG1/TALO misurano 242/394/730 byte, gli stadi Seed
23.359/4.232/37.637/7.736 byte e le due coppie composte attraversano l'ABI in
`X0`/`X1` e `X2`/`X3`; le uscite native restano 42/30/24. PNT-0408 aggiunge
il ripiego scalare scelto dal chiamante: T0Z1/RIG1/TALO misurano
261/402/746 byte, gli stadi Seed 23.720/4.472/39.421/7.800 byte e `X4` resta
distinto dalle due coppie; le uscite native sono 42/30/24/37. PNT-0409 rende
poi unarie entrambe le produttrici: il codice zero produce successo, gli altri
codici diventano il contenuto dell'errore; l'esito attraversa unione, ritorno
e chiamata prima del consumatore ternario. T0Z1/RIG1/TALO misurano
394/643/1.003 byte, gli stadi Seed 24.890/5.940/42.655/8.828 byte e le uscite
native restano 42/30/24/37 senza aumentare il limite del frame. PNT-0410
separa quindi riferimento e misura: `verificaSintassi` e `verificaTipi`
ricevono `atteso` e `osservato`, confrontano i due parametri e conservano il
valore osservato nell'errore. T0Z1/RIG1/TALO misurano 436/659/1.035 byte, gli
stadi Seed 25.694/6.412/45.103/8.956 byte e le uscite native restano
42/30/24/37 con produttori binari. PNT-0411 calcola poi le osservazioni in due
funzioni nulle e pure, ciascuna composta da una somma, e le usa come secondi
argomenti annidati delle verifiche. T0Z1/RIG1/TALO misurano 538/793/1.255
byte, gli stadi Seed 27.268/7.632/48.277/9.836 byte e le uscite native restano
42/30/24/37. Il profilo rende osservabile il confine di chiamata scalare ma
non rappresenta ancora fasi reali di `talec`. Il prossimo incremento può
introdurre diagnostici strutturati, osservazioni prodotte da una fase reale o
un contratto di frame per osservatori parametrici;
provenienza diagnostica autenticata e contratto generale di traboccamento
restano rafforzamenti distinti.
Più definizioni, sezioni dati e collezioni oltre i limiti correnti sono
giustificate soltanto quando uno di questi dimostratori le richiede.

La [strategia di autocompilazione](STRATEGIA-DI-AUTOCOMPILAZIONE.md) e la
[scala di autosufficienza](SCALA-AUTOSUFFICIENZA.md) fissano i criteri di
ingresso e la mappa degli stadi. Un'altra soglia numerica interna non
costituisce un incremento prioritario.
