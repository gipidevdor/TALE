---
pnt: 0478
titolo: "Verifiche parametriche nel comando unificato"
stato: Bozza
tipo: Standard
creata: 2026-09-16
aggiornata: 2026-09-16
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
  - 0371
  - 0372
  - 0393
  - 0409
  - 0411
  - 0443
  - 0477
grado: G2
---

# PNT-0478 — Verifiche parametriche nel comando unificato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0478 |
| Titolo | Verifiche parametriche nel comando unificato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-16 / 2026-09-16 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0371, PNT-0372, PNT-0393, PNT-0409, PNT-0411, PNT-0443, PNT-0477 |
| Grado | G2 |
| Stato attuativo | Implementata come candidata; catena diretta, comando pubblico, VM e casi ostili verificati |

## 2. Abstract

La proposta porta la forma PNT-0409 nel comando unificato. Due verificatori
unari distinti ricevono codici `Intero`, producono `RisultatoIntero` attraverso
alternative e unioni e consegnano gli esiti a `gestisce` insieme al ripiego
scalare. Il coordinatore ospite esegue un candidato Seed separato e consegna la
T0Z1 al dispatcher RIG1 comune, senza interpretare sorgente, parametri, tipi o
ABI. Non vengono introdotti nuovi tipi, opcode, formati, profili o limiti. La
proposta è **Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0477 rende pubblico il ripiego scalare PNT-0408, ma i due risultati sono
ancora prodotti da procedure nullarie. PNT-0409 collega ciascun esito a un
parametro dominante e separa due fasi unarie reali. Il passo utile è dimostrare
che questa grammatica attraversa il comando reale e il medesimo confine
T0Z1 → RIG1 senza trasferire la semantica all'ospite.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Due verificatori unari producono risultati composti dipendenti dall'ingresso e li inoltrano con un ripiego scalare |
| Nuova proprietà del compilatore | Parametri dominanti, due unioni tipate, ordine dei risultati e quinto argomento ABI restano distinti attraverso il dispatcher comune |
| Avvicinamento a `talec` in TALE | Fasi diagnostiche configurate da ingressi reali raggiungono il comando invocabile senza analisi semantica ospitante |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Incorporare PNT-0409 nella parte anteriore componibile | Aumenta la raggiungibilità del prodotto già vicino a `FILE_CAP`; respinta |
| Calcolare gli esiti in Python | Sposta alternative, tipi e ABI nella base fidata ospitante; respinta |
| Riutilizzare il candidato PNT-0477 con parametri sintetici | Non rappresenta i due verificatori unari né la dominanza del parametro; respinta |
| Eseguire un candidato Seed PNT-0409 e consegnarne il T0Z1 al dispatcher comune | Mantiene formati e prodotti precedenti, resta entro soglia e non affida semantica all'ospite; adottata |

## 5. Specifica / soluzione

Il comando pubblico prova, dopo il candidato PNT-0477, un riconoscitore Seed
PNT-0409 con ingresso esterno. Il riconoscitore restituisce T0Z1 oppure TFD1.
Il T0Z1 riuscito attraversa `TalecRIG1ParteAnterioreDaT0Z`, che valida la forma
PNT-0409 e invoca il traduttore già verificato. Solo dopo il rifiuto viene
provato il percorso RIM1 storico.

Il vettore positivo è
[`verifiche-parametriche-risultati-inoltrati.tale`](../vettori/nucleo-semantico/verifiche-parametriche-risultati-inoltrati.tale).
Il candidato è prodotto su richiesta e non sostituisce artefatti persistenti.
La parte anteriore componibile, il trasformatore canonico e i candidati
PNT-0476/PNT-0477 restano byte-identici. Il rifiuto sintattico generico dei
candidati chiusi non sposta la diagnostica pubblica preesistente; una
diagnostica specifica resta eleggibile secondo la priorità ordinaria.

## 6. Proprietà

### 6.1 Proprietà garantite

- T0Z1, RIG1 e TALO PNT-0409 restano byte-identici;
- i due verificatori hanno firma `Intero → RisultatoIntero` e quattro blocchi;
- ciascun parametro alimenta confronto ed errore senza duplicazione;
- le due chiamate unarie precedono la chiamata ternaria a `gestisce`;
- variante, contenuto e ordine dei due risultati sono conservati;
- il ripiego proveniente dal chiamante occupa `X4`;
- le uscite storiche 42, 30, 24 e 37 restano riproducibili;
- il comando pubblico termina con 42;
- la diagnostica sintattica atomica preesistente conserva codice e posizione;
- prodotti e involucri restano sotto `FILE_CAP` invariato.

### 6.2 Proprietà non garantite

La proposta non generalizza firme o arità, non accetta verificatori binari, non
introduce diagnostiche strutturate diverse da `RisultatoIntero` e non consolida
T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare T0Z1 e RIG1 del comando con gli oracoli PNT-0409.
2. Verificare firme unarie, quattro blocchi per verificatore e dominanza di `%0`.
3. Verificare le due chiamate unarie distinte e la chiamata ternaria ordinata.
4. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
5. Conservare le uscite discriminanti 42, 30, 24 e 37.
6. Rifiutare mutazioni sorgente, T0Z1 e RIG1 mirate.
7. Eseguire le regressioni PNT-0476/PNT-0477 e della diagnostica atomica.
8. Misurare candidato, dispatcher comune e ingresso massimo.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-09-16:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente | 638 byte; SHA-256 `49e7278381f83396c32e94628587587dabd3dae7f19b74e83795596b72e271cb` |
| Involucro riconoscitore PNT-0478 | 21.297 byte; SHA-256 `3f67764c69acadd114c448c1ad405a3f1e99c254a6acad7b7153dff3c4d76dd8`; 44.239 byte sotto `FILE_CAP` |
| T0Z1 | 394 byte; SHA-256 `e17529df629be58b7cb84cf9d136b61551a0681d0a463646cadf7f1a502f7585`; byte-identica al percorso PNT-0409 |
| Involucro T0Z1 → RIG1 comune | 60.000 byte; SHA-256 `10143958d5806c0d6b5ea42c7423c0490cca14b9b959c906745927c291808d87`; 5.536 byte sotto `FILE_CAP` |
| RIG1 | 643 byte; SHA-256 `a28982fe44a260f3d36aa73b1a45d6cdf50f3aa0f253878011377be218ba1f2d`; due firme unarie, quattro blocchi per verificatore e chiamate ordinate |
| Codice AArch64 | 692 byte; SHA-256 `56b6742865c6ca14ff45f3b8764c7def97789696e00cd08e092295319a95448f` |
| TALO | 1.003 byte; SHA-256 `5c8992719eb944878b294d7b5e96a9ce480bccd5658924d1f70865f418d923c2` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `409934c780aa8981546c219be12b7663ad65211962f3bc0f965f3a20afcfcf8a` |
| Esecuzione | comando pubblico 42; varianti PNT-0409 storiche 30, 24 e 37 |
| Parte anteriore componibile | 65.121 byte; SHA-256 `93fd367d44bc0f0da2c3aaa3329313f44c9d380b6e0a689bafe4405e7c6ae3ab`; byte-identica |
| Trasformatore RIG1 canonico | 17.306 byte; SHA-256 `d03e2cfc57b236e594f41faff3921d856da3251fe1f2cb751c68940e6e820f94`; byte-identico |
| Candidato PNT-0476 | 20.138 byte; SHA-256 `e2fbc902eafa140602a41ec076c27bc8256456ae31c0ba3f509a1e061b42032e`; byte-identico |
| Candidato PNT-0477 | 20.404 byte; SHA-256 `1650eb129018360288dcb4b0403189a0b85fe1be4879e957796c90afb51aa491`; byte-identico |
| Ingresso sorgente massimo | 2.048 byte → involucro da 20.568 byte; SHA-256 `8e80341111601d96125f7b9d23ec7c089f815bfba5ddffc87aa6d7ea4ba47eb1`; 2.049 byte rifiutati |
| Prove negative | Tre sorgenti nuove, otto T0Z1 nel dispatcher comune e cinque RIG1 storiche; diagnostica atomica ancora a byte 0 / `1:1` |

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Fusione dei due verificatori | Firme, destinazioni, parametri e chiamate confrontati nel documento RIG1 |
| Perdita della dominanza del parametro | Quattro blocchi per verificatore e varianti 30/24/37 già confrontate byte per byte |
| Nuovo ramo nasconde diagnostiche storiche | Solo diagnostiche specifiche dei candidati chiusi partecipano alla priorità; regressione `1:1` |
| Dispatcher incompatibile | Validatore PNT-0409 prima del traduttore e otto T0Z1 ostili nel percorso comune |
| Margine del dispatcher ridotto | Involucro misurato a 60.000 byte; `FILE_CAP` resta invariato e ogni incremento successivo deve rimisurarlo |

## 9. Evoluzione e compatibilità

Il passo successivo può integrare PNT-0410, dove i verificatori ricevono coppie
atteso/osservato, oppure ridurre i riconoscitori chiusi. Il margine di 5.536
byte del dispatcher comune deve essere trattato come vincolo esplicito. Ogni
passo deve conservare `FILE_CAP`, i prodotti canonici e l'assenza di semantica
nel coordinatore ospitante.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende la classe candidata
riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0409](PNT-0409-verifiche-parametriche-risultati-inoltrati.md)
- [PNT-0477](PNT-0477-ripiego-scalare-comando-unificato.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
