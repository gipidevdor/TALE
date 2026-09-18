---
pnt: 0479
titolo: "Verifiche binarie nel comando unificato"
stato: Bozza
tipo: Standard
creata: 2026-09-16
aggiornata: 2026-09-18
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
  - 0410
  - 0411
  - 0443
  - 0478
grado: G2
---

# PNT-0479 — Verifiche binarie nel comando unificato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0479 |
| Titolo | Verifiche binarie nel comando unificato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-16 / 2026-09-18 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0371, PNT-0372, PNT-0393, PNT-0410, PNT-0411, PNT-0443, PNT-0478 |
| Grado | G2 |
| Stato attuativo | Implementata come candidata; catena diretta, comando pubblico, VM e casi ostili verificati |

## 2. Abstract

La proposta porta la forma PNT-0410 nel comando unificato. Due verificatori
binari distinti ricevono coppie `atteso`/`osservato`, confrontano i valori e
producono `RisultatoIntero`, conservando quello osservato nel contenuto
dell'errore. I due esiti raggiungono `gestisce` insieme al ripiego scalare. Il
coordinatore ospite esegue un candidato Seed separato e consegna la T0Z1 al
dispatcher RIG1 comune, senza interpretare sorgente, parametri, tipi o ABI. Non
vengono introdotti nuovi tipi, opcode, formati, profili o limiti. La proposta è
**Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0478 rende pubblici due verificatori unari PNT-0409, ma ogni fase riceve
ancora un solo codice. PNT-0410 separa già il riferimento dalla misura e
conserva la misura discordante nell'errore. Il passo utile è dimostrare che
questa grammatica attraversa il comando reale e il medesimo confine T0Z1 →
RIG1 senza trasferire la semantica all'ospite.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Due verificatori binari confrontano coppie atteso/osservato, producono risultati composti e li inoltrano con un ripiego scalare |
| Nuova proprietà del compilatore | Ordine dei parametri, confronto `%1`/`%0`, contenuto d'errore `%1`, due unioni e chiamate finali restano distinti nel dispatcher comune |
| Avvicinamento a `talec` in TALE | Fasi diagnostiche possono separare riferimento e misura attraverso il comando invocabile senza analisi semantica ospitante |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Incorporare PNT-0410 nella parte anteriore componibile | Aumenta la raggiungibilità del prodotto già vicino a `FILE_CAP`; respinta |
| Calcolare confronto ed errore in Python | Sposta semantica, tipi e ABI nella base fidata ospitante; respinta |
| Riutilizzare PNT-0478 duplicando un parametro | Non separa riferimento e misura né prova la chiamata binaria; respinta |
| Eseguire un candidato Seed PNT-0410 e consegnarne il T0Z1 al dispatcher comune | Mantiene formati e prodotti precedenti, resta entro soglia e non affida semantica all'ospite; adottata |

## 5. Specifica / soluzione

Il comando pubblico prova, dopo il candidato PNT-0478, un riconoscitore Seed
PNT-0410 con ingresso esterno. Il riconoscitore restituisce T0Z1 oppure TFD1.
Il T0Z1 riuscito attraversa `TalecRIG1ParteAnterioreDaT0Z`, che valida la forma
PNT-0410 e invoca il traduttore già verificato. Solo dopo il rifiuto viene
provato il percorso RIM1 storico.

Il vettore positivo è
[`verifiche-fase-atteso-osservato-risultati-inoltrati.tale`](../vettori/nucleo-semantico/verifiche-fase-atteso-osservato-risultati-inoltrati.tale).
Il candidato è prodotto su richiesta e non sostituisce artefatti persistenti.
La parte anteriore componibile, il trasformatore canonico e i candidati
PNT-0476…0478 restano byte-identici. Il rifiuto sintattico generico dei
candidati chiusi non sposta la diagnostica pubblica preesistente; una
diagnostica specifica resta eleggibile secondo la priorità ordinaria.

## 6. Proprietà

### 6.1 Proprietà garantite

- T0Z1, RIG1 e TALO PNT-0410 restano byte-identici;
- i due verificatori hanno firma `(Intero, Intero) → RisultatoIntero` e quattro
  blocchi;
- `%1` è confrontato con `%0` ed è il contenuto diretto del ramo d'errore;
- le due chiamate binarie precedono la chiamata ternaria a `gestisce`;
- variante, contenuto e ordine dei due risultati sono conservati;
- il ripiego proveniente dal chiamante occupa `X4` nella chiamata abbassata;
- le uscite storiche 42, 30, 24 e 37 restano riproducibili;
- il comando pubblico termina con 42;
- la diagnostica sintattica atomica preesistente conserva codice e posizione;
- prodotti e involucri restano sotto `FILE_CAP` invariato.

### 6.2 Proprietà non garantite

La proposta non generalizza firme o arità, non accetta osservazioni calcolate
PNT-0411, non introduce diagnostiche strutturate diverse da
`RisultatoIntero` e non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare T0Z1 e RIG1 del comando con gli oracoli PNT-0410.
2. Verificare firme binarie, quattro blocchi per verificatore e dominanza dei
   due parametri.
3. Verificare confronto `%1`/`%0` ed errore contenente `%1`.
4. Verificare le due chiamate binarie distinte e la chiamata ternaria ordinata.
5. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
6. Conservare le uscite discriminanti 42, 30, 24 e 37.
7. Rifiutare mutazioni sorgente, T0Z1 e RIG1 mirate.
8. Eseguire le regressioni PNT-0476…0478 e della diagnostica atomica.
9. Misurare candidato, dispatcher comune e ingresso massimo.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-09-16:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente | 704 byte; SHA-256 `db79c5ae5e4779e72778118e3b261857e2b747e81b5fe22a098e93a22da59c74` |
| Involucro riconoscitore PNT-0479 | 21.813 byte; SHA-256 `dd563e19ea4dad8d6a985d57f4f48d8bb136f163c027067e5f97ed70f3b5091b`; 43.723 byte sotto `FILE_CAP` |
| T0Z1 | 436 byte; SHA-256 `2ff6c7b5cc72a88e4011f18ce712c3ab8436ed1c219081feae02eef6a31400d6`; byte-identica al percorso PNT-0410 |
| Involucro T0Z1 → RIG1 comune | 62.735 byte; SHA-256 `b38d55ddb749ff53c9e1d6b2e32ed72af050b3cc5dc96810e85df20a8a723800`; 2.801 byte sotto `FILE_CAP` |
| RIG1 | 659 byte; SHA-256 `06a719d5b0b2a3feda27b4b412656463c267b24ff5f1b5918097fff050135513`; due firme binarie, quattro blocchi per verificatore e chiamate ordinate |
| Codice AArch64 | 724 byte; SHA-256 `77036cf80d68aa83d883e08af7e927112fb5613e593c505bc8c4bf17fec56061` |
| TALO | 1.035 byte; SHA-256 `668d806adcce78ddfeeb3a92763b316c7192b0884adec33d85912e156e1ebfd3` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `2ff1103d066eef9f426a3ec53cb8453b7b9e9e2a2f5bea1a963b30c9d9a1acd3` |
| Esecuzione | comando pubblico 42; varianti PNT-0410 storiche 30, 24 e 37 |
| Parte anteriore componibile | 65.121 byte; SHA-256 `93fd367d44bc0f0da2c3aaa3329313f44c9d380b6e0a689bafe4405e7c6ae3ab`; byte-identica |
| Trasformatore RIG1 canonico | 17.306 byte; SHA-256 `d03e2cfc57b236e594f41faff3921d856da3251fe1f2cb751c68940e6e820f94`; byte-identico |
| Candidati PNT-0476/0477/0478 | 20.138 / 20.404 / 21.297 byte; byte-identici alle evidenze originarie |
| Ingresso sorgente massimo | 2.048 byte → involucro da 21.039 byte; SHA-256 `0719672a0fce33e2c593c80209902807968531ef4f5fa611278da5e316085c12`; 2.049 byte rifiutati |
| Prove negative | Tre sorgenti nuove, dieci T0Z1 nel dispatcher comune e sei RIG1 storiche; diagnostica atomica ancora a byte 0 / `1:1` |

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Inversione di atteso e osservato | Confronto `[%1, %0]` e contenuto d'errore `%1` verificati nel RIG1 |
| Fusione dei due verificatori | Firme, destinazioni e chiamate confrontate nel documento RIG1 |
| Nuovo ramo nasconde diagnostiche storiche | Solo diagnostiche specifiche dei candidati chiusi partecipano alla priorità; regressione `1:1` |
| Dispatcher incompatibile | Validatore PNT-0410 prima del traduttore e dieci T0Z1 ostili nel percorso comune |
| Margine del dispatcher ridotto | Involucro misurato a 62.735 byte; `FILE_CAP` resta invariato e il prossimo incremento deve ridurre la base fidata o dimostrare nuovamente la soglia |

## 9. Evoluzione e compatibilità

La grammatica PNT-0411, dove osservazioni calcolate alimentano i verificatori
binari, è già raggiunta dal comando attraverso la parte anteriore componibile
PNT-0443 e non richiede un candidato dedicato; la prova pubblica ne verifica le
uscite 42, 30, 24 e 37. Il passo successivo può ridurre i riconoscitori chiusi. Il
margine di 2.801 byte del dispatcher comune è un vincolo esplicito. Ogni passo
deve conservare `FILE_CAP`, i prodotti canonici e l'assenza di semantica nel
coordinatore ospitante.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende la classe candidata
riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0410](PNT-0410-verifiche-fase-atteso-osservato.md)
- [PNT-0478](PNT-0478-verifiche-parametriche-comando-unificato.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
