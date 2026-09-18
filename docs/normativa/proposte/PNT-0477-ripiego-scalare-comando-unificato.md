---
pnt: 0477
titolo: "Ripiego scalare nel comando unificato"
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
  - 0408
  - 0411
  - 0443
  - 0476
grado: G2
---

# PNT-0477 — Ripiego scalare nel comando unificato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0477 |
| Titolo | Ripiego scalare nel comando unificato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-16 / 2026-09-16 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0371, PNT-0372, PNT-0393, PNT-0408, PNT-0411, PNT-0443, PNT-0476 |
| Grado | G2 |
| Stato attuativo | Implementata come candidata; catena diretta, comando pubblico, VM e casi ostili verificati |

## 2. Abstract

La proposta porta la forma PNT-0408 nel comando unificato. Due risultati
prodotti da procedure distinte e un ripiego `Intero` scelto dal chiamante
raggiungono insieme `gestisce`; la chiamata conserva le due coppie composte in
`X0`…`X3` e il ripiego nel quinto registro ABI `X4`. Il coordinatore ospite
esegue un candidato Seed separato e consegna il T0Z1 al dispatcher RIG1 comune,
senza interpretare sorgente, tipi o ABI. Non vengono introdotti nuovi tipi,
opcode, formati, profili o limiti. La proposta è **Bozza** e non modifica il
canone Accettato.

## 3. Motivazione

PNT-0476 rende pubblico l'inoltro dei due risultati PNT-0407, ma il ripiego
resta ancora incorporato nella politica. PNT-0408 separa già produzione degli
esiti e scelta del ripiego ed esercita il quinto registro dopo due argomenti
composti. Il passo utile è dimostrare che anche questa grammatica attraversa il
comando reale e il medesimo confine T0Z1 → RIG1.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Due procedure producono risultati composti e il chiamante inoltra entrambi insieme a un ripiego scalare scelto localmente |
| Nuova proprietà del compilatore | Il comando comune conserva una firma eterogenea ternaria e il quinto argomento ABI senza confonderlo con il contenuto del secondo risultato |
| Avvicinamento a `talec` in TALE | La politica di recupero può essere configurata dal chiamante attraverso il comando reale, senza analisi semantica ospitante |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Incorporare PNT-0408 nella parte anteriore componibile | Aumenta la raggiungibilità del prodotto già vicino a `FILE_CAP`; respinta |
| Scalarizzare i risultati prima del comando | Perde variante e contenuto e contraddice PNT-0408; respinta |
| Ricavare il ripiego in Python | Sposta semantica e ABI nella base fidata ospitante; respinta |
| Eseguire un candidato Seed PNT-0408 e consegnarne il T0Z1 al dispatcher comune | Mantiene formati e prodotti precedenti, resta entro soglia e non affida semantica all'ospite; adottata |

## 5. Specifica / soluzione

Il comando pubblico prova, dopo il candidato PNT-0476, un riconoscitore Seed
PNT-0408 con ingresso esterno. Il riconoscitore restituisce T0Z1 oppure TFD1.
Il T0Z1 riuscito attraversa `TalecRIG1ParteAnterioreDaT0Z`, che valida la forma
PNT-0408 e invoca il traduttore già verificato. Solo dopo il rifiuto viene
provato il percorso RIM1 storico.

Il vettore positivo è
[`ripiego-scalare-inoltro-due-risultati-composti.tale`](../vettori/nucleo-semantico/ripiego-scalare-inoltro-due-risultati-composti.tale).
Il candidato è prodotto su richiesta e non sostituisce artefatti persistenti.
Il prodotto componibile, il trasformatore canonico e il candidato PNT-0476
restano byte-identici. Il rifiuto sintattico generico dei candidati chiusi non
sposta la diagnostica pubblica preesistente; una diagnostica specifica resta
eleggibile secondo la priorità ordinaria.

## 6. Proprietà

### 6.1 Proprietà garantite

- T0Z1, RIG1 e TALO PNT-0408 restano byte-identici;
- variante, contenuto e ordine dei due risultati sono conservati;
- `gestisce` riceve `(Somma, Somma, Intero)` e cinque registri ABI distinti;
- il ripiego proveniente dal chiamante occupa `X4`;
- le uscite storiche 42, 30, 24 e 37 restano riproducibili;
- il comando pubblico termina con 42;
- la diagnostica sintattica atomica preesistente conserva codice e posizione;
- prodotti e involucri restano sotto `FILE_CAP` invariato.

### 6.2 Proprietà non garantite

La proposta non generalizza l'arità, non ammette più di due risultati, non
introduce ripieghi calcolati nella stessa grammatica e non consolida T0Z1 o
RIG1 nel canone.

## 7. Verifica

1. Confrontare T0Z1 e RIG1 del comando con gli oracoli PNT-0408.
2. Verificare la firma `(Somma, Somma, Intero) → Intero` e la chiamata con tre
   argomenti ordinati.
3. Verificare il caricamento del ripiego soltanto nel secondo ramo d'errore.
4. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
5. Conservare le uscite discriminanti 42, 30, 24 e 37.
6. Rifiutare mutazioni sorgente, T0Z1 e RIG1 mirate.
7. Eseguire la regressione PNT-0476 e della diagnostica atomica.
8. Misurare candidato, dispatcher comune e ingressi massimi.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-09-16:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente | 483 byte; SHA-256 `5ecc0188ba7c122f9567bae6cbd547b5e5ddb3cacbebc637dd04164f0233bef6` |
| Involucro riconoscitore PNT-0477 | 20.404 byte; SHA-256 `1650eb129018360288dcb4b0403189a0b85fe1be4879e957796c90afb51aa491`; 45.132 byte sotto `FILE_CAP` |
| T0Z1 | 261 byte; SHA-256 `ff361f61ace5cb0d5adc8cb359e3df9c29b297d60564c3f059a6988aee90292d`; byte-identica al percorso PNT-0408 |
| Involucro T0Z1 → RIG1 comune | 57.221 byte; SHA-256 `0987ce08882e8921e57875414c9dc6fb6b5f69014f71fcaf0b532cde55f5a05e`; 8.315 byte sotto `FILE_CAP` |
| RIG1 | 402 byte; SHA-256 `8a37a5cf217df95e8e22188c76dbe204885c385bc08aad4f6947695d36101173`; firma ternaria, cinque blocchi e chiamata `[%0, %1, %2]` |
| Codice AArch64 | 444 byte; SHA-256 `9b52dc34e2982e28ad4482e5dcd5bb8b3a78c039b35b6a470a37004f24bc82ed` |
| TALO | 746 byte; SHA-256 `570e7072373a42bc190c5ac0036cb7d53729bdfa3b11418bcf5259d6d776a012` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `8bc4afd2c5728c62dbf0b5739c2ac0b2963d2b22e0b99b39ccac9b1c18360252` |
| Esecuzione | comando pubblico 42; varianti PNT-0408 storiche 30, 24 e 37 |
| Parte anteriore componibile | 65.121 byte; SHA-256 `93fd367d44bc0f0da2c3aaa3329313f44c9d380b6e0a689bafe4405e7c6ae3ab`; byte-identica a PNT-0476 |
| Trasformatore RIG1 canonico | 17.306 byte; SHA-256 `d03e2cfc57b236e594f41faff3921d856da3251fe1f2cb751c68940e6e820f94`; byte-identico a PNT-0476 |
| Candidato PNT-0476 | 20.138 byte; SHA-256 `e2fbc902eafa140602a41ec076c27bc8256456ae31c0ba3f509a1e061b42032e`; byte-identico |
| Ingresso sorgente massimo | 2.048 byte → involucro da 19.888 byte; SHA-256 `6e4adf47fef1a98dd7b334327a39e421929984b5fd2d219f676a1b0db32c57ed`; 2.049 byte rifiutati |
| Prove negative | Tre sorgenti nuove, cinque T0Z1 nel dispatcher comune e quattro RIG1 storiche; diagnostica atomica ancora a byte 0 / `1:1` |

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confusione di `X4` con `X3` | Firma, chiamata, TALO e uscite 24/37 confrontati byte per byte |
| Aumento eccessivo della raggiungibilità | Candidato separato da 20.404 byte; prodotto componibile invariato |
| Nuovo ramo nasconde diagnostiche storiche | Solo diagnostiche specifiche dei candidati chiusi partecipano alla priorità; regressione `1:1` |
| Dispatcher incompatibile | Validatore PNT-0408 prima del traduttore e cinque T0Z1 ostili nel percorso comune |

## 9. Evoluzione e compatibilità

Il passo successivo può integrare PNT-0409, dove i due risultati sono prodotti
da verificatori unari parametrici, oppure ridurre i riconoscitori chiusi. Ogni
passo deve conservare `FILE_CAP`, i prodotti canonici e l'assenza di semantica
nel coordinatore ospitante.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende la classe candidata
riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0408](PNT-0408-ripiego-scalare-inoltro-due-risultati.md)
- [PNT-0476](PNT-0476-inoltro-due-risultati-comando-unificato.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
