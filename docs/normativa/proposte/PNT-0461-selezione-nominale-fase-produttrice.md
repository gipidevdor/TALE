---
pnt: 0461
titolo: "Selezione nominale della fase produttrice"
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
  - 0460
grado: G2
---

# PNT-0461 — Selezione nominale della fase produttrice

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0461 |
| Titolo | Selezione nominale della fase produttrice |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0460 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta generalizza il produttore PNT-0460: l'ingresso strutturato della
coordinatrice può attraversare uno qualunque dei due osservatori unari già
dichiarati. La parte anteriore risolve il nome del produttore, conserva il suo
indice nella chiamata T0Z1 e lo abbassa nello stesso arco RIG1. Il vettore
candidato seleziona `sondaSintassi`, che trasforma il valore estratto da `1` a
`7`, rendendo osservabile una fase non identità. Non cambiano formato, opcode,
ABI, profilo pubblico o limite di risorse. La proposta è **Bozza** e non
modifica il canone Accettato.

## 3. Motivazione

PNT-0460 conserva due chiamate in sequenza, ma fissa il produttore al secondo
osservatore. Un compilatore composto deve scegliere lo stadio dalla
dichiarazione risolta, non da una posizione incorporata nel riconoscitore.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie alimentate da uno dei due produttori unari dichiarati, applicato a un accesso compatto totalizzato |
| Nuova proprietà del compilatore | Il nome del produttore determina l'indice di procedura conservato in T0Z1 e RIG1 |
| Avvicinamento a `talec` in TALE | La successione di fasi è scelta per identità nominale e può trasformare il valore prima della coordinatrice |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il solo secondo osservatore | Mantiene un riconoscitore posizionale; superata |
| Aggiungere un tag o opcode di fase | Duplica la chiamata unaria vigente; respinta |
| Aggiungere una procedura speciale | Allarga tabella e formato senza necessità; rinviata |
| Risolvere uno dei due osservatori dichiarati | Minima estensione nominale, deterministica e verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La coda PNT-0460 ammette:

```text
restituisce C(F(elemento(sequenza(a, b), indice, ripiego))).
```

`C` è la coordinatrice unaria e `F` è il primo o il secondo osservatore unario
già dichiarato. Non sono ammessi verificatori, consumatore, coordinatrice,
nomi liberi, una seconda fase annidata o un argomento scalare. Le sette
procedure, le firme e l'ordine dichiarativo rimangono invariati.

### 5.2 T0Z1 e RIG1

La chiamata annidata T0Z1 resta lunga 44 byte. Il campo indice vale `0` per il
primo osservatore e `1` per il secondo. `principale` conserva sei istruzioni e
cinque definizioni RIG1: vettore, indice, accesso, chiamata alla fase, chiamata
alla coordinatrice e rientro. Il destinatario della prima chiamata RIG1 deriva
dallo stesso indice T0Z1; il suo risultato `%3` è l'unico argomento della
coordinatrice.

### 5.3 Vettore, prodotti e impronte

Il vettore
[`osservazioni-fase-coordinatrice-selezione-nominale.tale`](../vettori/nucleo-semantico/osservazioni-fase-coordinatrice-selezione-nominale.tale)
estrae `1`, applica `sondaSintassi` e produce `7`; la coordinatrice raggiunge
comunque l'uscita 42 tramite la seconda verifica.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 780 byte | `5eaf3d06df1e766336acf67959ffb071abf1a4504da8c116e23a0aa49f104bbe` |
| RIG1 | 918 byte | `06973a5b46ddaa071c3d1f29792951bda63eed56760d18323c3b83ba08297527` |
| TALO | 1.500 byte | `b9160598e553709a73c8336bd58986796a6c3f9a2fccdac467a93715040cb4f8` |

I prodotti SeedBC correnti misurano 55.832 byte per la parte anteriore
componibile (173 procedure, SHA-256
`600473a3220672bd76715a75a4bbfaa945e3e566576f45ecc5218d5029eaa022`),
60.175 byte per il validatore RIG1 (117 procedure, SHA-256
`3233ff56d9eaf33937f1b28e299d8397daa8cdf5b80191b41df2dc2a2a6a7f47`)
e 56.675 byte per la parte posteriore RIG1 (139 procedure, SHA-256
`88b497aed2d2c536b3a24ca71461bb246776eb9571aa9d5dfdf9c87c14e451e0`).
L'involucro componibile con 2.048 byte di sorgente misura 58.044 byte e lascia
7.492 byte sotto `FILE_CAP`.

### 5.4 Compatibilità

La forma PNT-0460 col secondo osservatore resta byte-identica a
780/918/1.500 byte e conserva le impronte pubblicate. Restano invariati anche
PNT-0459 e tutti i prodotti precedenti. RIM1, TALI, TALO modulare, TALP, ABI,
numero di procedure e profili pubblici non cambiano.

## 6. Proprietà

### 6.1 Proprietà garantite

- il produttore appartiene esattamente ai due osservatori unari dichiarati;
- il nome è risolto una volta e il suo indice coincide nei due confini;
- accesso, fase e coordinatrice sono valutati una volta e in ordine;
- validatori T0Z1 e RIG1 ricostruiscono il documento canonico;
- indici oltre `0…1`, produttori di arità errata e usi SSA incoerenti sono
  rifiutati;
- prodotti precedenti, risorse e profili restano invariati.

### 6.2 Proprietà non garantite

La proposta non introduce ancora una procedura di fase con ruolo distinto,
produttori arbitrari, catene di più fasi, dati strutturati in uscita, effetti o
diagnostiche di fase. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare entrambi i vettori PNT-0460/PNT-0461 sulla macchina Seed.
2. Confrontare T0Z1 con l'oracolo ospitante e ricodificare T0Z1/RIG1 byte per
   byte.
3. Verificare gli indici `1` e `0` nelle chiamate corrispondenti.
4. Corrompere l'indice con `2` in T0Z1 e RIG1 e verificare il rifiuto.
5. Rifiutare verificatore come produttore, fase annidata e argomento scalare.
6. Eseguire il comando pubblico fino al Mach-O e attendere uscita 42.
7. Rieseguire PNT-0449…0460, SeedBC, documentazione, terminologia e limite
   sorgente da 2.048 byte.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Nome risolto ma indice incorporato errato | Confronto esatto T0Z1/RIG1 e mutazione dell'indice |
| Accettazione di procedure non produttrici | Insieme nominale chiuso ai due osservatori unari |
| Perdita della forma PNT-0460 | Prova byte-identica sul secondo osservatore |
| Crescita oltre `FILE_CAP` | Prova al limite con margine misurato di 7.492 byte |

## 9. Evoluzione e compatibilità

Il passo successivo utile separa il ruolo di fase dagli osservatori del
dimostratore, introducendo una procedura dichiarata e verificata come stadio
produttore senza nuovi opcode. Ogni ulteriore estensione osservabile richiede
una proposta dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma è selezionata
dalla sintassi delimitata e usa soltanto chiamate e indici già rappresentabili.
