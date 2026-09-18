---
pnt: 0460
titolo: "Ingresso della coordinatrice prodotto da una fase"
stato: Bozza
tipo: Standard
creata: 2026-09-11
aggiornata: 2026-09-11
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
  - 0319
  - 0324
  - 0351
  - 0363
  - 0365
  - 0366
  - 0411
  - 0414
  - 0416
  - 0422
  - 0443
  - 0445
  - 0446
  - 0447
  - 0449
  - 0450
  - 0451
  - 0452
  - 0453
  - 0454
  - 0455
  - 0456
  - 0457
  - 0458
  - 0459
grado: G2
---

# PNT-0460 — Ingresso della coordinatrice prodotto da una fase

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0460 |
| Titolo | Ingresso della coordinatrice prodotto da una fase |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0459 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta compone l'accesso strutturato PNT-0459 con una funzione di fase già
dichiarata prima di inoltrarne il risultato alla coordinatrice. La forma
`coordinaDiretta(sondaTipi(elemento(sequenza(1, 2), 0, 0)))` attraversa T0Z1
come due chiamate annidate e RIG1 come due archi di chiamata in sequenza. Sono
riusati tag, opcode, firme e indici vigenti; non cambiano formato, ABI, profilo
pubblico o limite di risorse. La proposta è **Bozza** e non modifica il canone
Accettato.

## 3. Motivazione

PNT-0459 deriva un valore da dati strutturati, ma lo inoltra direttamente alla
coordinatrice. Per avvicinare il dimostratore alla struttura di `talec`, il
valore deve poter essere prodotto da una fase dichiarata e poi consumato da una
fase coordinatrice, conservando ordine, singola valutazione e identità degli
archi nel confine intermedio.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie alimentate dal risultato di una funzione di fase applicata a dati compatti totalizzati |
| Nuova proprietà del compilatore | La parte anteriore conserva due chiamate annidate in T0Z1 e le abbassa in due definizioni RIG1 ordinate e validate |
| Avvicinamento a `talec` in TALE | L'ingresso della coordinatrice proviene da una fase dichiarata, non direttamente dal contenitore incorporato |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Inoltro diretto PNT-0459 | Non rende osservabile un confine produttore-consumatore fra fasi; superata |
| Aggiungere un'ottava procedura | Duplica un osservatore già tipato e risolto; respinta |
| Introdurre un tag T0Z1 o opcode RIG1 dedicato | Duplica la chiamata unaria vigente; respinta |
| Riutilizzare il secondo osservatore come produttore | Minima composizione tipata, deterministica e verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La coda PNT-0459 ammette la forma delimitata:

```text
funzione principale() restituisce Intero.
restituisce C(F(elemento(sequenza(a, b), indice, ripiego))).
```

`C` è la coordinatrice unaria e `F` è esattamente il secondo osservatore unario
già dichiarato. L'argomento di `F` è l'accesso strutturato PNT-0459; non sono
ammessi un produttore diverso, una seconda chiamata annidata o un argomento
scalare. `principale` rimane nullaria e le sette procedure conservano ordine e
firme.

### 5.2 T0Z1

L'argomento esterno è un nodo di chiamata `Intero` da 44 byte: testata di
chiamata unaria da 12 byte al secondo osservatore, seguita dal nodo di accesso
totalizzato PNT-0459 da 32 byte. La chiamata alla coordinatrice contiene tale
nodo come unico argomento. Il validatore controlla indice di procedura, arità,
dimensioni e accesso, quindi ricostruisce l'intero documento prima di
accettarlo.

### 5.3 RIG1 e risorse

Il blocco `principale` contiene sei istruzioni e cinque definizioni:

1. materializzazione del vettore compatto;
2. letterale indice;
3. accesso totalizzato;
4. chiamata unaria al secondo osservatore;
5. chiamata unaria alla coordinatrice;
6. rientro del risultato.

Le destinazioni sono dense `%0…%4`; la seconda chiamata usa `%3`, prodotto
dalla prima. Il contratto del blocco è sei componenti. Le quindici componenti
della coordinatrice rimangono il massimo della famiglia e non si sommano a
quelle del chiamante.

### 5.4 Vettore, prodotti e impronte

Il vettore
[`osservazioni-fase-coordinatrice-ingresso-prodotto.tale`](../vettori/nucleo-semantico/osservazioni-fase-coordinatrice-ingresso-prodotto.tale)
estrae `1`, `sondaTipi` conserva `1`, la prima verifica fallisce, la seconda
produce successo e `combina` restituisce 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 780 byte | `230c6bc92283c3d13f1470bad6554b80ad630afd13372fd184403019f0481a56` |
| RIG1 | 918 byte | `6f67e403f101705c3e1a610fcdf33cc07f8fbc1f542890ade8c8011b45d0b3e6` |
| TALO | 1.500 byte | `c510feac22342be40cdb5acf501a696655a00fc4dd1a76398ad90cb96a68de40` |

I prodotti SeedBC correnti misurano 55.637 byte per la parte anteriore
componibile (173 procedure, SHA-256
`68eed694405c01234c7a87f82f2e3757231c6f4b6ae73a6125dc39343cb58edf`),
60.076 byte per il validatore RIG1 (117 procedure, SHA-256
`4d2042216dd2163cc4ab70624eb6e2c1cd84737acabb062e5fb4ae2affb7f721`)
e 56.576 byte per il backend RIG1 (139 procedure, SHA-256
`6c80765aed8c39083d6f21d28566a66c2e4b8b09859d939c95491047e7feaebd`).
Il trasformatore RIG1 esterno composto con il vettore misura 47.527 byte, con
SHA-256
`a6139b2d1d9b34e376110589098c2c74713714c38d91609780978f563dbcf9a3`.
L'involucro componibile con 2.048 byte di sorgente misura 57.849 byte e lascia
7.687 byte sotto `FILE_CAP`.

### 5.5 Compatibilità

La forma PNT-0459 resta byte-identica a 768/909/1.484 byte, così come le forme
PNT-0457/PNT-0458. RIM1, TALI, TALO modulare, TALP, ABI, numero di procedure,
profili pubblici e limite di sedici componenti rimangono invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- il produttore è risolto nominalmente nella dichiarazione del secondo
  osservatore;
- l'accesso totalizzato è validato prima della prima chiamata;
- le due chiamate sono ordinate, dense e valutate una volta in SSA;
- T0Z1 e RIG1 sono ricostruiti integralmente prima dell'accettazione;
- le risorse restano conteggiate per procedura;
- PNT-0459 e tutti i prodotti precedenti restano byte-identici;
- nessun tag, opcode, formato, ABI, procedura o profilo viene aggiunto.

### 6.2 Proprietà non garantite

La proposta non rende reale la semantica dell'osservatore dimostrativo, non
ammette produttori arbitrari, più fasi concatenate, valori strutturati in uscita,
effetti, sequenze dinamiche o un parametro vettore della coordinatrice. Non
consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare il vettore del §5.4 sulla macchina Seed e confrontare T0Z1, RIG1 e
   TALO con dimensioni e impronte pubblicate.
2. Confrontare T0Z1 con l'oracolo ospite e ricodificare T0Z1/RIG1 byte per byte.
3. Ispezionare il nodo T0Z1 da 44 byte e le sei istruzioni RIG1 di `principale`.
4. Corrompere indice della fase, dimensione dell'argomento, accesso, opcode,
   produttore e usi SSA; verificare il rifiuto.
5. Rifiutare produttore diverso, doppia fase annidata e argomento scalare con
   TFD1.
6. Eseguire il comando pubblico fino al Mach-O, confrontare la RIG1 conservata
   e attendere uscita 42.
7. Rieseguire PNT-0449…0459, SeedBC, documentazione, terminologia e sorgente
   massima da 2.048 byte.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Chiamata a una procedura diversa dalla fase attesa | Indice T0Z1 e destinazione RIG1 canonici, ricostruzione integrale |
| Uso del valore pre-fase nella coordinatrice | Destinazioni dense e prova negativa sull'operando della seconda chiamata |
| Doppia valutazione dell'accesso o della fase | Una sola definizione SSA per accesso e risultato della fase |
| Regressione della forma PNT-0459 | Impronte 768/909/1.484 verificate byte per byte |
| Crescita oltre `FILE_CAP` | Prova al limite con margine misurato di 7.687 byte |

## 9. Evoluzione e compatibilità

Il passo successivo utile sostituisce il dimostratore `sondaTipi` con una fase
che produca un risultato semanticamente distinto oppure rende esplicito un
contratto di fase più generale, senza cambiare i formati vigenti. Ogni ulteriore
estensione osservabile richiede una proposta dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma è selezionata
dalla sintassi delimitata e usa soltanto firme e confini T0Z1/RIG1 già esistenti.
