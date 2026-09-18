---
pnt: 0455
titolo: "Misura dipendente da un locale precedente nel chiamante"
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
  - 0449
  - 0450
  - 0451
  - 0452
  - 0453
  - 0454
grado: G2
---

# PNT-0455 — Misura dipendente da un locale precedente nel chiamante

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0455 |
| Titolo | Misura dipendente da un locale precedente nel chiamante |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0454 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta estende PNT-0454 con un locale `Intero` di base seguito da una
misura inizializzata come somma di due riferimenti a quel locale. T0Z1 conserva
entrambi i legami e i quattro indici locali del chiamante. RIG1 emette la base
una volta, la riusa come entrambi gli operandi della somma e inoltra il risultato
della somma ai due osservatori. La proposta è **Bozza**, non modifica formati,
ABI, effetti, profili pubblici o limiti di risorse e non cambia il canone
Accettato.

## 3. Motivazione

PNT-0454 rende osservabile una misura locale, ma i suoi operandi restano
letterali incorporati. Il passo minimo successivo verso una parte anteriore
autosufficiente è far dipendere un calcolo del chiamante da un valore già
prodotto nello stesso ambito, conservando dominanza e singola valutazione.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Un chiamante con un locale base, una misura dipendente e due risultati di fase |
| Nuova proprietà del compilatore | Risoluzione di un riferimento locale nell'inizializzatore successivo e riuso SSA dell'unica definizione dominatrice |
| Avvicinamento a `talec` in TALE | Una routine coordinatrice può derivare una misura da stato locale già calcolato e inoltrarla a più fasi |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Piegare la misura nel letterale 2 | Cancellerebbe la dipendenza che il confine deve rendere verificabile; respinta |
| Emettere due costanti uguali | Duplicherebbe la definizione della base e perderebbe il riuso; respinta |
| Ammettere subito espressioni locali arbitrarie | Allargherebbe grammatica e validazione senza un incremento minimo; rinviata |
| Riutilizzare il costruttore parametrico PNT-0454 | Mantiene invariata la forma precedente e riduce di una istruzione la nuova RIG1; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La funzione `principale` contiene esattamente quattro legami immutabili e una
restituzione:

```text
sia base: Intero = a.
sia misura: Intero = base più base.
sia primo: RisultatoIntero = verificaA(a, osservaA(misura)).
sia secondo: RisultatoIntero = verificaB(a più a, osservaB(misura)).
restituisce combina(primo, secondo, ripiego).
```

Nella sintassi concreta i valori attesi sono letterali: il primo coincide con
`a`, il secondo con `a + a`. `a` appartiene a `0…32767`; il ripiego appartiene a
`0…65535`. I nomi `base`, `misura`, `primo` e `secondo` sono non vuoti e distinti.
L'inizializzatore della misura contiene esattamente due riferimenti a `base` e
l'argomento di entrambi gli osservatori riferisce `misura`. Altro operatore,
letterale indipendente, riferimento libero o al locale errato, overflow e
valore atteso incoerente sono fuori profilo.

### 5.2 T0Z1

`principale` conserva questi indici locali densi:

| Indice | Tipo | Inizializzatore |
| ---: | --- | --- |
| 0 | `Intero` | letterale `a` |
| 1 | `Intero` | somma dei riferimenti locali `0` e `0` |
| 2 | `Risultato[Intero,Intero]` | prima verifica; osservatore con riferimento locale `1` |
| 3 | `Risultato[Intero,Intero]` | seconda verifica; osservatore con riferimento locale `1` |

La chiamata finale riferisce i locali 2 e 3. Il validatore ricostruisce il
documento completo e confronta byte per byte tipo, indici, segmenti e corpo.

### 5.3 RIG1 e risorse

Il blocco di `principale` emette una costante, una somma, quattro chiamate di
osservazione/verifica, il ripiego, il consumatore e il rientro: otto definizioni
SSA e nove istruzioni. La costante `d0` è entrambi gli operandi della somma `d1`;
`d1` è l'argomento dei due osservatori ed è riusato anche come secondo valore
atteso. Le componenti complessive sono quindici, sotto il limite vigente di
sedici; non servono spill, nuovi registri o nuove istruzioni.

### 5.4 Vettore, prodotti e impronte

Il vettore usa `base = 1` e `misura = base + base`. `sondaSintassi(2)` produce
9 e la prima verifica produce `errore(9)`; `sondaTipi(2)` produce 2 e la seconda
verifica produce `successo(42)`; `combina` termina con 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 727 byte | `8c3de43e3aa4b0e1efd5b0f934630295a0e978461c996d09bb78d9f00945bd51` |
| RIG1 | 832 byte | `a7197664efb851c08ecda4c4dc2e2c3a60e6afff446f15f663b0a37be7a5eb60` |
| TALO | 1.340 byte | `0b0a28856d9fa8b869f633fd8533977af8417615531207f97f4003ce3ef7ccf7` |

I prodotti SeedBC rigenerati misurano 59.613 byte per la parte anteriore
componibile (106 procedure, SHA-256
`1c751cbf6b21b3bdc5bda16c271dff110180b0c077acd161a7d14a57537f61ad`),
64.153 byte per il validatore RIG1 (109 procedure, SHA-256
`7e60f777fb99c34b2bf14f8dd55377f7c2d8d93613862b4f383b4c1d57b5f096`)
e 60.380 byte per il backend RIG1 (132 procedure, SHA-256
`5128d19ae745d1551d2d5687024bf9ad9aed5ef1b01dbe381e41866afa74bfa8`).
Il trasformatore RIG1 esterno composto con il vettore misura 41.979 byte, con
SHA-256
`d532c55cc71035293e34b981eb84c7e4e560a7a2cddf5a9ccb111f4204169459`.

### 5.5 Compatibilità

Il vettore PNT-0454 resta byte-identico: T0Z1 711 byte con SHA-256
`7e6c11f04a09b7e836df2c62258db168c866f17bb937f032477b3fea8dc64bd9`,
RIG1 838 byte con SHA-256
`3fdeb6a4d83583c6caf18beee42bf1b75b620bf6782ebcfc79afecb168991242`
e TALO 1.348 byte con SHA-256
`7a0e780badedbb585e8e752df84785a90b499e5230a78723961af29f6182edd3`.
RIM1, TALI, TALO modulare, TALP, ABI e profili pubblici restano invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- il locale base domina l'inizializzatore della misura e tutti gli usi
  successivi;
- T0Z1 conserva quattro indici locali densi e due riferimenti espliciti alla
  base;
- RIG1 definisce la base una volta, la usa due volte nella somma e definisce la
  misura una volta per entrambi gli osservatori;
- valori attesi, riferimenti, tipi e dominio `u16` sono convalidati prima
  dell'abbassamento;
- i validatori specializzati T0Z1 e RIG1 ricostruiscono la forma canonica;
- il limite di risorse e i prodotti PNT-0454 e precedenti restano invariati;
- il comando pubblico conserva la stessa RIG1 verificata e produce un Mach-O
  con uscita 42.

### 6.2 Proprietà non garantite

La proposta non ammette assegnazione, più di due locali `Intero` nel chiamante,
dipendenze da parametri o ingressi esterni, operatori diversi dalla somma,
catene locali arbitrarie, più di due consumatori, condizioni, cicli o strutture
dati. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-misura-dipendente.tale`](../vettori/nucleo-semantico/osservazioni-fase-misura-dipendente.tale)
   sulla macchina Seed e confrontare T0Z1, RIG1 e TALO con il §5.4.
2. Confrontare il T0Z1 con l'oracolo semantico ospite e ricodificarlo
   byte per byte con il decodificatore indipendente.
3. Ispezionare gli indici T0Z1 `0/1/2/3`, i due riferimenti della somma e i due
   riferimenti alla misura.
4. Ispezionare in RIG1 il doppio uso di `d0`, la definizione `d1` e i suoi usi
   nelle due chiamate; corromperli separatamente e verificarne il rifiuto.
5. Rifiutare operatore, letterale indipendente, nome duplicato, argomento,
   valore atteso e overflow incoerenti con diagnostica TFD1.
6. Eseguire il comando pubblico fino al Mach-O, confrontare la RIG1 conservata
   e attendere uscita 42.
7. Rieseguire regressioni PNT-0449…0454, verifiche SeedBC, documentazione,
   terminologia e riproducibilità dei prodotti.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Riferimento al locale successivo o libero | Ambiente incrementale; la misura vede soltanto la base precedente |
| Duplicazione della base o della misura in RIG1 | Confronto canonico delle destinazioni e mutazioni negative dei due usi |
| Slittamento degli indici dei risultati | Ricostruzione T0Z1 completa con indici `0/1/2/3` |
| Overflow della somma | Limite della base a 32767 e rifiuto prima di `Pack16` |
| Regressione PNT-0454 | Dimensioni e tre SHA-256 storici verificati |

## 9. Evoluzione e compatibilità

Il passo successivo utile potrà rendere la misura dipendente da un parametro
della procedura chiamante o generalizzare in modo misurato la sequenza di
legami scalari. Entrambe le estensioni restano osservabili e richiedono una
nuova proposta.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma è riconosciuta
dalla parte anteriore componibile e attraversa gli stessi confini T0Z1 e RIG1
delle proposte precedenti.
