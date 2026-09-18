---
pnt: 0475
titolo: "Politica finale su tre risultati strutturati"
stato: Bozza
tipo: Standard
creata: 2026-09-15
aggiornata: 2026-09-15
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
  - 0323
  - 0324
  - 0351
  - 0363
  - 0365
  - 0366
  - 0369
  - 0371
  - 0372
  - 0393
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
  - 0461
  - 0462
  - 0463
  - 0464
  - 0465
  - 0466
  - 0467
  - 0468
  - 0469
  - 0470
  - 0471
  - 0472
  - 0473
  - 0474
grado: G2
---

# PNT-0475 — Politica finale su tre risultati strutturati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0475 |
| Titolo | Politica finale su tre risultati strutturati |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0393, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0474 |
| Grado | G2 |
| Stato attuativo | Implementata come candidata; catena diretta, VM e casi ostili verificati |

## 2. Abstract

La proposta sposta nella procedura finale `combina` lo scrutinio dei tre
`RisultatoIntero` prodotti dalla coordinatrice, dall'inoltro di `s` e dal
locale `r`. Il chiamante non scalarizza più `r`: consegna alla politica tre
valori strutturati, distinti e ordinati. La RIG1 rende esplicita la politica
con sette blocchi e tre parametri somma, senza nuovi tipi, tag, opcode, ABI,
formati o profili pubblici. La proposta è **Bozza** e non modifica il canone
Accettato.

## 3. Motivazione

Uno stadio del compilatore deve poter trasportare più esiti tipati fino al
confine che decide priorità e ripiego. PNT-0474 conserva due locali distinti,
ma scalarizza ancora `r` nel chiamante. Questo non dimostra che la politica
finale riceva simultaneamente l'esito della fase, l'esito inoltrato e l'esito
locale ancora strutturato.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Politiche finali che ricevono tre risultati strutturati provenienti da fase, inoltro e locale |
| Nuova proprietà del compilatore | Tipo, ordine e identità di tre somme sono conservati fino al consumatore che ne esegue i recuperi annidati |
| Avvicinamento a `talec` in TALE | Le diagnostiche restano strutturate fino alla politica conclusiva dello stadio, senza scalarizzazione anticipata |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Recuperare `r` nel chiamante come in PNT-0474 | Non esercita il trasporto del terzo risultato; respinta |
| Costruire una collezione di diagnostiche | Richiederebbe un nuovo contratto di rappresentazione; respinta |
| Fondere `s` e `r` prima della chiamata | Perde identità e ordine delle produzioni; respinta |
| Estendere la firma esistente e usare recuperi annidati | Usa tipi e operazioni già candidati e rende ogni arco verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La politica e il corpo terminale diventano:

```text
funzione combina(
  primo: RisultatoIntero,
  secondo: RisultatoIntero,
  terzo: RisultatoIntero
) restituisce Intero.
restituisce recupera(primo, recupera(secondo, recupera(terzo, 1))).

funzione principale() restituisce Intero.
sia r: RisultatoIntero = controllaTipi(0, sondaTipi(1)).
sia s: RisultatoIntero = controllaSintassi(0, sondaSintassi(1)).
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  inoltraDiagnostica(s),
  r
).
```

I tre argomenti devono essere `RisultatoIntero` e mantenere l'ordine indicato.
Il primo successo prevale; un errore passa il proprio contenuto come ripiego
al risultato successivo e soltanto il terzo errore materializza il letterale
uno. Il locale `r` attraversa direttamente la chiamata, senza recupero nel
chiamante. L'uscita osservabile resta 42.

### 5.2 Confini binari e risorse

T0Z1 conserva la firma ternaria, i tre recuperi annidati e il riferimento al
locale zero come terzo argomento. RIG1 rappresenta `combina` con tre parametri
`Somma[Intero,Intero]` e sette blocchi: ingresso, tre successi e tre errori.
`principale` contiene sedici valori virtuali e chiama la politica con i valori
SSA `%12`, `%13` e `%3`, senza ricostruzioni.

Il limite dei valori virtuali resta sedici e quello delle celle interne
indirizzabili resta 32. `FILE_CAP` resta 65.536 byte; nessuna soglia pubblica
o codifica esistente viene ampliata.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0474 restano accettate e deterministiche;
- ciascuno dei tre risultati è prodotto una sola volta;
- la firma della politica conserva arità, tipi e ordine;
- `s` attraversa `inoltraDiagnostica` e `r` resta un valore distinto;
- il terzo argomento è `r`, non il suo recupero anticipato;
- T0Z1, RIG1, TALO e Mach-O pre-firma sono deterministici;
- sorgenti e artefatti che alterano firma, recuperi o ordine sono rifiutati;
- il comando pubblico termina con 42;
- tutti i prodotti restano sotto `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce collezioni generali di diagnostiche, arità
variabile, locali mutabili, politiche selezionabili dinamicamente, moduli di
fase o un profilo pubblico. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare firma ternaria, recuperi annidati e riferimento diretto a `r`.
3. Verificare i sette blocchi della politica RIG1 e gli argomenti SSA ordinati.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare sorgenti e mutazioni T0Z1/RIG1 che alterano tipo, recupero o ordine.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e i casi negativi nella macchina di Fondazione.
8. Verificare riproducibilità e limiti degli involucri esterni.

Il vettore
[`osservazioni-fase-politica-risultati.tale`](../vettori/nucleo-semantico/osservazioni-fase-politica-risultati.tale)
costituisce l'evidenza positiva. Le misure riproducibili sono:

| Evidenza | Misura / SHA-256 |
| --- | --- |
| Sorgente | 1.628 byte / `48405c419e508dd2c2115c6ca01a886a54b81928996c7b5f51170b68e8f7dbaf` |
| T0Z1 | 1.136 byte / `f011ccc0ef4180988bfd2e3a3fae64492b31cd817203532699f66bb87468e4e5` |
| RIG1 | 1.297 byte / `b5a0ba87cf1b99bac537154496565b2c02110e57919979aba4b21e19e4800d92` |
| TALO | 2.023 byte / `2029cdc8965db03002c34da2e29df00c77c908c6ead473b523403b59d9a89b18` |
| Involucro del vettore | 65.397 byte / `8ce2be60c553c8e01af351a1bccf9ab69aee5bd38fc70a97375decc1de9e6472` |
| Parte anteriore componibile | 65.121 byte / `93fd367d44bc0f0da2c3aaa3329313f44c9d380b6e0a689bafe4405e7c6ae3ab` |
| Trasformatore RIG1 | 17.306 byte / `d03e2cfc57b236e594f41faff3921d856da3251fe1f2cb751c68940e6e820f94` |
| Validatore RIG1 | 58.367 byte / `3f5cc6e085dda1f89eb0b0f6b662fb82aa9d2a9933c8dfc1328d443dd2885602` |
| Parte posteriore RIG1 | 55.915 byte / `94dc8bd1b680527cc3ff8dbf9327fb8b2765a299bee8dc4d3acdc578112fe4b9` |

L'involucro positivo lascia 139 byte sotto `FILE_CAP`. I due casi limite da
2.048 byte misurano 64.160 e 64.148 byte e lasciano almeno 1.376 byte. Fra i
trenta vettori delle osservazioni di fase, il maggiore misura 65.471 byte e
lascia 65 byte. Quattro sorgenti, tre mutazioni T0Z1 e tre mutazioni RIG1
mirate sono rifiutate. I percorsi precedenti restano positivi.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare il secondo e il terzo risultato | Firma, riferimenti T0Z1 e registri della chiamata verificati |
| Scalarizzare `r` prima della politica | Terzo argomento diretto e assenza del recupero nel chiamante |
| Perdere un ramo della politica | Numero, nomi e contenuto dei sette blocchi confrontati con l'oracolo |
| Esaurire `FILE_CAP` | Misure del vettore, dei prodotti e dei due ingressi massimi |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile può rendere parametrica la politica rispetto al
numero di risultati o trasferire il trasporto strutturato a un'altra grammatica
candidata. Ogni variazione osservabile richiede una proposta dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0393](PNT-0393-legame-locale-risultato-interprocedurale.md)
- [PNT-0474](PNT-0474-due-risultati-locali-distinti.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
