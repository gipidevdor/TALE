---
pnt: 0413
titolo: "Estensione RIM1 per aggregati, memoria e prestiti"
stato: Bozza
tipo: Standard
creata: 2026-08-31
aggiornata: 2026-08-31
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0007
  - 0013
  - 0324
  - 0325
  - 0326
  - 0327
  - 0328
  - 0350
  - 0358
  - 0412
grado: G2
---

# PNT-0413 — Estensione RIM1 per aggregati, memoria e prestiti

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0413 |
| Titolo | Estensione RIM1 per aggregati, memoria e prestiti |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-31 / 2026-08-31 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0324…0328, PNT-0350…0358, PNT-0412 |
| Grado | G2 |
| Stato attuativo | Candidato: cinque profili aggiunti alla catena invocabile, con prodotti Seed separati e compatibilità binaria verificata sui profili RIM1 Accettati |

## 2. Abstract

La proposta estende in modo append-only il candidato RIM1 di PNT-0412 con i
profili già normati per aggregati, passaggio per valore, memoria posseduta e
prestiti immutabili. Un file `.tale` può così attraversare una sola catena
invocabile fino a un Mach-O nativo scegliendo uno di quindici profili.

I numeri `0…9`, il loro formato, i validatori Accettati e i relativi prodotti
seedbc non cambiano. I profili `10…14` appartengono esclusivamente
all'estensione candidata e sono implementati da ingressi Seed distinti.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | File esterni con vettori, parametri aggregati, memoria posseduta e uno o due prestiti immutabili diventano compilabili dalla stessa invocazione operativa |
| Nuova proprietà del compilatore | Traduzione e validazione RIM1 coprono le forme TALE-0 `T0A1`, `T0P1`, `T0M1`, `T0R1` e `T0B1` senza alterare il confine Accettato `0…9` |
| Avvicinamento a `talec` in TALE | Il percorso pubblico copre ora le capacità di dati e memoria necessarie a rappresentare strutture interne del compilatore, non soltanto dimostratori scalari o sequenze |

PNT-0324…0328 dimostrano queste capacità in prodotti separati con sorgenti
incorporati. PNT-0412 rende invocabili dieci profili tramite file esterni, ma
si arresta prima di aggregati e memoria. Questa proposta unifica le capacità
già attuate dietro lo stesso confine operativo, senza presentarle come canone.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Modificare direttamente RIM1 Accettata | Farebbe divergere codice e PNT-0350…0358 e cambierebbe i golden storici; respinta |
| Rinumerare i profili di sequenza per seguire l'ordine delle parti anteriori | Romperebbe la compatibilità osservabile; respinta |
| Conservare cinque comandi dimostrativi separati | Non dà corpo a un compilatore invocabile; respinta |
| Aggiungere `10…14` in prodotti candidati separati | Mantiene intatto il canone e consente una prova end-to-end reale; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profili append-only

PNT-0412 conserva integralmente i profili `0…9`. Questa proposta aggiunge:

| Numero esteso | Nome pubblico | Forma TALE-0 | Capacità principale |
| ---: | --- | --- | --- |
| 10 | `aggregati` | `T0A1` | vettore locale indicizzabile |
| 11 | `passaggio-aggregati` | `T0P1` | vettore passato per valore |
| 12 | `memoria` | `T0M1` | vettore posseduto nel frame |
| 13 | `prestito` | `T0R1` | prestito immutabile singolo |
| 14 | `doppio-prestito` | `T0B1` | due prestiti immutabili simultanei |

La testata resta `RIM1`, ma il byte di profilo `10…14` è valido soltanto per
il candidato di questa PNT. `ValidaRiMinima` continua a rifiutarlo; il nuovo
`ValidaRiEstesa` accetta `0…14`, delegando senza modifiche al validatore
Accettato per `0…9`.

### 5.2 Prodotti separati

Il primo stadio candidato invoca:

```text
TalecRiEstesaFrontendProfiloEsterno(
  testo: Elenco[Byte], dim: Naturale64, profilo: Naturale64
)
```

e produce RIM1 oppure TFD1. Il secondo invoca:

```text
TalecRiEstesaBackendE2E(ri: Elenco[Byte], dim: Naturale64)
```

e produce Mach-O oppure TRD1. Gli artefatti riproducibili sono
`talec-ri-estesa-frontend.seedbc` e
`talec-ri-estesa-backend-e2e.seedbc`. Gli ingressi espliciti restano
riproducibili come riferimenti di sviluppo; PNT-0414 li fonde nel comando
pubblico senza spostare sintassi o tipi nell'ambiente ospite.

### 5.3 Compatibilità e determinismo

Le procedure, i golden e le uscite dei prodotti `talec-ri-minima*` restano
byte-identici. La separazione è un requisito di conformità, non un dettaglio
attuativo. A parità di ingresso e profilo, parte anteriore, RIM1 estesa e
Mach-O pre-firma devono essere byte-identici. Restano vigenti i limiti
meccanici di 2048 byte per il sorgente, 4096 byte per RIM1 e 65.536 byte per
ogni prodotto seedbc.

## 6. Proprietà

### 6.1 Diagnostiche e ingressi ostili

- un profilo maggiore di 14 produce TFD1 con
  `TALE-E-TALEC-PROFILO-001`;
- un sorgente incompatibile col profilo produce la diagnostica TFD1 della
  parte anteriore selezionata;
- una RIM1 estesa troncata, eccedente, con magia o profilo illeciti produce
  TRD1 con `TALE-E-TALEC-RI-FORMA-001` e offset del primo errore;
- nessun byte RIM1 non validato raggiunge la generazione TALO/Mach-O.

## 7. Verifica

La conformità richiede insieme:

1. quindici file esterni producono RIM1 identiche ai rispettivi percorsi
   diretti;
2. le quindici RIM1 producono Mach-O da 20.480 byte ed esecuzione nativa con
   stato 42;
3. il comando pubblico compila almeno il profilo `doppio-prestito` da file a
   eseguibile nativo;
4. profilo 15, RIM1 troncate, eccedenti e con profilo corrotto producono
   diagnostiche strutturate e posizionate;
5. i due nuovi seedbc restano sotto `FILE_CAP` e sono rigenerabili byte per
   byte;
6. i quattro prodotti RIM1 Accettati conservano dimensione e contenuto
   byte-identici;
7. tutte le prove PNT-0324…0328, PNT-0350…0358 e PNT-0412 restano verdi.

Collegamenti minimi: questa PNT ↔ `TalecRiEstesaFrontendProfiloEsterno` /
`TalecRiEstesaBackendE2E` ↔
`strumenti/verifica-ri-minima-tale.py` /
`strumenti/prova-talec-ri-minima-vm.py`.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-31 su Apple Silicon:

| Confine | Esito riproducibile |
| --- | --- |
| Quindici sorgenti esterni | 92…363 byte → RIM1 da 129…462 byte; ogni risultato coincide col percorso diretto del profilo |
| Parte anteriore estesa | 56.916 byte; SHA-256 `5cbea0bedb3b6c646bc117b7ad3d4370df09252ab7ea206a9a9b27c5fa538b29`; sotto `FILE_CAP` |
| Parte posteriore estesa | 31.877 byte; SHA-256 `439fb36d00f008c225efe3970472eb5251eaa47d6f86574a6ff7c6c1b2ffe00e`; sotto `FILE_CAP` |
| Confine massimo del sorgente | 2.048 byte accettati → seedbc da 63.872 byte; 2.049 byte rifiutati prima dell'emissione |
| Esecuzione multiprofilo | quindici Mach-O pre-firma da 20.480 byte → quindici esecuzioni native con stato 42 |
| Percorso pubblico più avanzato | `doppio-prestito` da file esterno → RIM1 profilo 14 → Mach-O → stato 42 |
| Diagnostiche | profilo 15 → TFD1; tre corruzioni specifiche della RIM1 estesa → TRD1 di 35 byte con offset 4, troncamento o byte residuo |
| Compatibilità | `talec-ri-minima*` restano 50.559 / 55.638 / 30.495 / 64.439 byte e non presentano differenze rispetto ai golden precedenti |

Comandi riproducibili:

```text
make verifica-ri-minima-tale
make verifica-talec-seedbc
make prova-talec-ri-minima-vm
make compila SORGENTE=docs/normativa/vettori/doppio-prestito/somma-estremi.tale USCITA=build/prestiti
```

## 8. Rischi e interazioni

La proposta porta dati strutturati e prestiti nel percorso invocabile, ma non
introduce da sola un riconoscimento automatico del profilo; PNT-0414 propone
quel livello senza cambiare questo formato. Restano fuori moduli multipli nello
stesso comando, capacità dinamica, allocazione su heap, scrittura attraverso
prestiti o autocompilazione. Le cinque forme restano profili finiti già
normati, non una grammatica generale implicita.

Il coordinatore ospitante continua a materializzare gli involucri seedbc, a
invocare la macchina Seed e a firmare ad hoc il Mach-O. Queste responsabilità
sono operative e ancora parte della base fidata; analisi, traduzione,
validazione e generazione restano nei prodotti Seed.

| Rischio | Mitigazione |
| --- | --- |
| Confondere i profili candidati col canone | Prodotti, validatori e documenti distinti; PNT-0413 resta Bozza |
| Alterare indirettamente i profili `0…9` | Golden e dimensioni storiche verificati byte per byte nella regressione |
| Trasferire semantica al coordinatore | Il coordinatore trasporta byte e selezione; analisi e generazione restano Seed |
| Accettare RIM1 estese ostili | Validazione integrale prima di ricostruzione e generazione, con TRD1 posizionata |

## 9. Evoluzione e compatibilità

L'eventuale accettazione richiederà una decisione esplicita sul formato
esteso: questa Bozza non modifica da sola PNT-0350. L'incremento successivo
PNT-0414 fonde il punto d'ingresso e rimuove la selezione dal comando pubblico.
Resta da sostituire le forme finite con capacità realmente componibili e da
portare moduli e interfacce nella stessa catena invocabile, mantenendo i confini
intermedi osservabili e senza aggiungere profili.

## 10. Profili

Profilo candidato Apple Silicon/AArch64/Mach-O. Il sottoinsieme Accettato resta
RIM1 `0…9`; l'estensione `10…14` è selezionabile soltanto nel percorso di
PNT-0413. Tutti i prodotti seedbc rispettano `FILE_CAP` e gli eseguibili nativi
richiedono firma ad hoc su macOS.

## 11. Domande aperte

1. Forma unificata che renda combinabili le capacità oggi divise per profilo.
2. Ingresso di più moduli e consumo di TALI/TALP nello stesso comando.
3. Riduzione dell'involucro ospitante senza ampliare la macchina Seed in modo
   non normato.

## 12. Riferimenti

PNT-0001 §§40, 50.5; PNT-0005; PNT-0007; PNT-0013; PNT-0324…0328;
PNT-0350…0358; PNT-0412; PNT-0414;
[`policy-evidenze.md`](../../agentic/policy-evidenze.md).
