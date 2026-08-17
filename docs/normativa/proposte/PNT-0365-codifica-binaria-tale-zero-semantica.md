---
pnt: 0365
titolo: "Codifica binaria della TALE-0 semantica v1"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-17
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0006
  - 0318
  - 0363
grado: G2
---

# PNT-0365 — Codifica binaria della TALE-0 semantica v1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0365 |
| Titolo | Codifica binaria della TALE-0 semantica v1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-17 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0006, PNT-0318, PNT-0363 |
| Grado | G2 |
| Stato attuativo | Produttore Seed per procedure, funzioni pure, applicazioni, alternative, sottrazione provata, prodotto e ricorsione diretta o mutua disciplinata |

## 2. Abstract

La proposta assegna la firma `T0Z1` alla prima codifica binaria della TALE-0
semantica centrale. La codifica conserva dichiarazioni, firme, effetti, tipi e
alberi di espressione risolti; elimina la copia del sorgente e non contiene
blocchi, salti o dettagli di piattaforma. Il profilo di prodotto converte le
forme storiche `T0F1`, `T0S1` e la forma di migrazione funzionale `T0K1` senza
estendere il linguaggio TALE-Seed.

## 3. Motivazione

PNT-0363 definisce il confine semantico ma rinvia espressamente la sua codifica
binaria. Una forma binaria autonoma consente alla parte anteriore scritta in
Seed di produrre un risultato osservabile che non dipende più dagli scostamenti
nel testo sorgente e che un futuro abbassatore può consumare direttamente.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna; il primo profilo rappresenta procedure intere già esprimibili |
| Proprietà del compilatore | Il prodotto Seed emette una TALE-0 centrale, tipata e risolta, incluse alternative pure e sottrazioni letterali provate |
| Avvicinamento a `talec` in TALE | Stabilisce il confine che la futura parte anteriore TALE dovrà riprodurre |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Usare il testo canonico dell'oracolo | Semplice ma costoso da produrre e validare in Seed; respinta come formato di prodotto |
| Riutilizzare `T0F1` | Conserva provenienza e riferimenti al testo, quindi non è centrale; respinta |
| Riutilizzare RIM1 o seedbc | Confonde semantica, calcolo e macchina di fondazione; respinta |
| Codifica binaria ad albero con lunghezze esplicite | Deterministica, saltabile e validabile; proposta |

## 5. Specifica / soluzione

### 5.1 Interi e intestazione

Gli interi multibyte sono senza segno e in ordine di byte dal meno
significativo. Il documento inizia con:

| Campo | Dimensione |
| --- | ---: |
| firma `T0Z1` | 4 byte |
| numero dichiarazioni | 2 byte |
| dimensione totale | 4 byte |
| record di dichiarazione | restante parte |

La dimensione totale include l'intestazione. Non sono ammessi byte residui.

### 5.2 Dichiarazioni

Ogni record usa etichetta `1`, dimensione totale `u32` e carico:

1. categoria: `1` funzione, `2` procedura;
2. nome UTF-8 preceduto da dimensione `u16`;
3. arità `u8`;
4. per ogni parametro: nome con dimensione `u16`, poi tipo;
5. tipo del risultato;
6. numero di effetti `u8`, seguito dagli effetti;
7. corpo preceduto da dimensione `u32`.

Il tipo `Intero` usa etichetta `1`; `Logico` usa etichetta `2`. PNT-0372
assegna `3` a `Prodotto[Intero,Intero]`. Il profilo
iniziale ammette al massimo due parametri, risultato `Intero` e nessun effetto. L'ordine delle dichiarazioni è
l'ordine semantico del modulo e ne determina gli indici.

### 5.3 Espressioni

| Etichetta | Forma e campi |
| ---: | --- |
| 10 | letterale: tipo, valore `u16` |
| 11 | riferimento: tipo, categoria `1` parametro, indice `u8` |
| 12 | applicazione: tipo, indice dichiarazione `u16`, firma, argomenti dimensionati |
| 13 | operazione: tipo, operatore, quantità operandi, operandi dimensionati |
| 14 | uguaglianza: tipo `Logico`, quantità `2`, operandi dimensionati |
| 15 | alternativa: tipo, condizione e due rami dimensionati |
| 16 | prodotto PNT-0372: tipo `3`, arità `2`, componenti dimensionate |
| 17 | accesso totalizzato PNT-0372: tipo `1`, prodotto, indice e ripiego dimensionati |
| 18 | legame composto PNT-0374: tipo risultato `1`, tipo legato `3`, indice, inizializzatore e corpo dimensionati |
| 19 | riferimento locale PNT-0374: tipo `3`, categoria `2`, indice `u8` |

L'operatore `1` è la somma; l'operatore `2` è la sottrazione controllata, ammessa
nel profilo iniziale soltanto fra due letterali quando il sinistro non è minore
del destro; l'operatore `3` è il prodotto nel profilo compatibile PNT-0367.
Ogni applicazione ripete tipi dei parametri e del
risultato, quindi la firma può essere verificata senza consultare il sorgente.
I riferimenti locali generali per nome non sono ammessi nel profilo iniziale;
PNT-0374 assegna un indice risolto al solo legame composto ristretto.

### 5.4 Conversione iniziale

Il produttore Seed riceve una `T0F1`, `T0S1`, `T0D1`, `T0A1` o `T0K1` già convalidata, risolve chiamate
in indici di dichiarazione, trasforma parametri in riferimenti per indice e
scarta la tabella di provenienza. I tag di uguaglianza e selezione sono ammessi
soltanto sotto firma `T0S1` o `T0K1`. `T0K1` usa record di categoria funzione e accetta
soltanto dichiarazioni `funzione`; le forme d'ingresso restano ponti di
migrazione e non vengono rinominate.
PNT-0372 ammette da `T0D1` soltanto una coppia letterale indicizzata da zero o
uno con ripiego letterale e conserva prodotto, indice e ripiego prima della
specializzazione RIG1.
PNT-0373 ammette da `T0A1` un solo vettore binario letterale nominato e un
accesso statico monouso; risolve ed elimina il legame immutabile, producendo le
stesse forme 16 e 17 senza nuovi codici.
PNT-0374 ammette due accessi complementari allo stesso vettore: conserva una
sola forma 16 mediante il legame 18 e due riferimenti locali 19, poi abbassa
entrambi gli accessi senza duplicare la costruzione RIG1.

## 6. Proprietà

Determinismo byte per byte, assenza del sorgente incorporato, riferimenti
risolti, tipi espliciti, firme autonome e indipendenza dalla piattaforma. La
codifica non è una RI e non descrive ordine dei blocchi, registri o indirizzi.

## 7. Verifica

1. I sette vettori positivi PNT-0318, le loro sette varianti `funzione`, quattro
   vettori senza legami locali di PNT-0320, un'alternativa funzionale su parametro,
   una sottrazione letterale provata, una ricorsione diretta disciplinata, una
   componente mutuamente ricorsiva di tre funzioni, una riduzione ricorsiva
   ramificata, un corpo con due destinazioni ricorsive, una chiamata aciclica in
   avanti, due riduzioni ricorsive composte e il fattoriale moltiplicativo
   e i prodotti centrale diretto, nominato e riusato producono trentadue `T0Z1`
   equivalenti all'oracolo.
2. Due produzioni Seed dello stesso ingresso coincidono byte per byte.
3. Il canone costruito in seedbc sulla macchina Seed coincide con l'interprete.
4. Firma, profilo, troncamento, etichetta, tipo, indice parametro, chiamata,
   prodotto statico oltre `u16`, tre accessi T0D1, cinque T0A1 e dodici T0Z1 fuori profilo
   sono rifiutati.
5. Il documento decodificato non contiene il testo sorgente né scostamenti in esso.

## 8. Rischi e interazioni

Il profilo non copre ancora legami locali generali o corpi ricorsivi diversi dalla forma
protetta con al massimo due destinazioni e dalle sue
catene di somme o prodotti scalari. Non va
presentato come attuazione completa di PNT-0363. La
conversione da una forma storica è un passaggio di migrazione: il traguardo
resta la produzione diretta dalla parte anteriore completa. La ricorsione mutua
attuata richiede che ogni destinazione su archi `n meno 1` possa raggiungere di
nuovo il corpo d'origine; un corpo può usare al massimo due destinazioni. L'alternativa è
pura: entrambi i rami provengono da `T0S1` o `T0K1` e non introducono controllo di flusso.

## 9. Evoluzione e compatibilità

L'aggiunta di etichette può restare compatibile se i consumatori rifiutano le
forme sconosciute. Cambi a campi esistenti o alla loro interpretazione
richiedono una nuova firma. Il prossimo incremento generalizza la validazione
da componenti funzionali a corpi ricorsivi generali e a operatori ulteriori
prima dell'abbassamento in RI.

## 10. Profili

Profilo iniziale: procedure e funzioni pure, zero…due parametri `Intero`, letterali
`0…65.535`, riferimenti a parametro, somma, prodotto PNT-0367, sottrazione controllata fra letterali
o come decremento unitario dell'arco ricorsivo,
applicazioni, uguaglianza, alternativa pura e ricorsione unaria protetta diretta
o mutua in una componente ciclica funzionale, con una o più chiamate verso non
più di due destinazioni, anche composte con catene di somme o prodotti scalari;
sono esclusi i legami locali.

## 11. Domande aperte

1. Tabella separata e autenticata della provenienza diagnostica.
2. Identità di tipi nominali e moduli.
3. Codifica di effetti, tipi prodotto e tipi somma.

## 12. Riferimenti

PNT-0001 §50.5; PNT-0006; PNT-0318 e PNT-0363 (Bozze);
`docs/agentic/policy-evidenze.md`.
