---
pnt: 0442
titolo: "Pacchetto topologico ed emissione generale nell'invocazione comune"
stato: Bozza
tipo: Standard
creata: 2026-09-01
aggiornata: 2026-09-01
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0004
  - 0005
  - 0013
  - 0316
  - 0329
  - 0337
  - 0339
  - 0342
  - 0345
  - 0346
  - 0347
  - 0414
  - 0438
  - 0441
grado: G2
---

# PNT-0442 — Pacchetto topologico ed emissione generale nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0442 |
| Titolo | Pacchetto topologico ed emissione generale nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329, PNT-0337, PNT-0339, PNT-0342, PNT-0345, PNT-0346, PNT-0347, PNT-0414, PNT-0438, PNT-0441 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta porta nell'invocazione comune il prodotto Seed Accettato che
interpreta un TALP v2, delimita i TALO, ne calcola il piano topologico e passa
gli oggetti all'emettitore generale PNT-0347. Il percorso pubblico non estrae
più manualmente gli oggetti per scegliere uno dei tre collegatori storici:
`N=2`, `N=3` e `N=4` convergono su `TaleldPacchettoTopologico`.

La classe pubblica resta chiusa ai tre insiemi PNT-0342. L'autenticazione
integrale avviene dopo il piano topologico e prima che l'uscita del prodotto
generale diventi osservabile. TALP v2, TALI, TALO, Mach-O, comando e diagnostica
TFD1 restano invariati; `N=5` e nuovi profili non entrano nell'interfaccia.

## 3. Motivazione

PNT-0441 usa un solo pianificatore parametrico ma conserva nell'adattatore tre
estrattori e tre percorsi d'emissione distinti. PNT-0346 e PNT-0347 possiedono
già il confine più concreto: il contenitore viene validato e delimitato prima
dell'estrazione, il grafo determina il piano e un solo emettitore deriva layout
e rilocazioni `CALL26`.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: restano i tre insiemi chiusi PNT-0342 |
| Nuova proprietà del compilatore | Un solo prodotto Seed consuma il TALP v2 e produce il Mach-O per `N=2…4` |
| Avvicinamento a `talec` in TALE | Elimina dall'adattatore pubblico la scelta dell'emettitore e porta nel percorso reale il confine pacchetto/piano/layout già scritto in Seed |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare i tre estrattori e integrare soltanto PNT-0346 | L'uscita continuerebbe a dipendere dagli emettitori chiusi dell'adattatore; respinta |
| Integrare soltanto PNT-0347 dopo un piano ricostruito localmente | Manterrebbe due parser TALP nel percorso effettivo; respinta |
| Ammettere anche `N=5` perché il prodotto canonico lo attua | Estenderebbe il dominio pubblico oltre PNT-0342; respinta |
| Usare PNT-0346 per il piano, autenticare l'insieme pubblico e affidare l'emissione a PNT-0346/PNT-0347 | Conserva il contratto pubblico e fonde i due confini attuativi; adottata |

## 5. Specifica / soluzione

### 5.1 Confine osservabile

I tre percorsi modulari diventano:

```text
2…4 sorgenti → TALI + TALO autonomi → TALP v2 N=2…4
             → PNT-0346: validazione, delimitazione e piano
             → autenticazione integrale dell'insieme PNT-0342
             → PNT-0346/PNT-0347: piano, layout e CALL26 → Mach-O
```

La ripetizione del piano nell'ultima chiamata è una proprietà interna del
prodotto canonico combinato: non introduce una seconda implementazione. I due
risultati devono coincidere perché ricevono lo stesso pacchetto immutato.

### 5.2 Totalizzazione dell'esito

`PianoPacchettoTopologico` restituisce l'elenco vuoto per alcuni ingressi
strutturalmente invalidi, mentre l'interfaccia pubblica deve sempre produrre
TFD1. L'adattatore concatena una sentinella locale al piano prima di osservarne
il primo byte:

- piano strutturalmente invalido: `[] + [255]`, quindi stato diverso da `1`;
- piano valido o grafo invalido: il primo byte canonico resta rispettivamente
  `1` o `0`.

La sentinella non entra in TALP v2 e non modifica i prodotti Accettati. Dopo
il piano valido e l'autenticazione integrale, l'emissione riceve necessariamente
uno dei tre insiemi canonici già verificati e viene restituita direttamente.
Non viene concatenato né ricopiato il Mach-O da 20.480 byte: l'adattatore resta
entro il contratto di memoria della VM Seed.

### 5.3 Autenticazione e dominio

Un controllo preliminare totalizzato rifiuta `N>4` senza interpretare gli
oggetti; evita di attivare il dominio PNT-0349 non pubblico. Il piano PNT-0346
deve quindi essere valido prima dell'autenticazione completa. La successiva
autenticazione confronta i TALO con i tre insiemi PNT-0342 e rifiuta `N<2`,
oggetti alterati o estranei. Non ricostruisce il piano e non seleziona un
emettitore.

L'emissione pubblica invoca quindi `TaleldPacchettoTopologico` una sola volta.
Gli adattatori PNT-0441 per conteggio restano regressioni dirette, ma non sono
più raggiunti dal consumatore comune.

### 5.4 Compatibilità

- nessun argomento, selettore o profilo pubblico nuovo;
- nessun formato o artefatto aggiuntivo;
- `N=5` viene ancora rifiutato con TFD1;
- TALI, TALO, TALP v2 e Mach-O restano byte-identici;
- i prodotti PNT-0346/PNT-0347 Accettati non vengono modificati;
- il coordinatore ospite continua soltanto a trasferire prodotti fra stadi
  Seed.

## 6. Proprietà

- il primo interprete completo del TALP nel collegamento pubblico è PNT-0346;
- una struttura invalida, un importo irrisolto o ambiguo e un ciclo producono
  la diagnostica TFD1 pubblica senza accessi fuori limite;
- l'autenticazione completa resta successiva al piano e precedente
  all'osservabilità del Mach-O;
- un solo emettitore generale calcola layout e `CALL26` per tutti i conteggi;
- la posizione fisica dei TALO non determina piano né uscita;
- non vengono aggiunti profili, formati, parole riservate o dipendenze ospiti.

## 7. Verifica

1. Confrontare i piani pubblici PNT-0441 con
   `PianoPacchettoTopologico` per `N=2…4`.
2. Confrontare l'uscita pubblica con `TaleldPacchettoTopologico`, con
   `TaleldEmissioneGenerale` e con gli emettitori storici, byte per byte.
3. Verificare le permutazioni fisiche dei tre insiemi e il medesimo Mach-O.
4. Rifiutare intestazioni e intervalli invalidi, definizioni duplicate,
   importi irrisolti o ambigui, cicli, oggetti alterati e `N=5` con TFD1.
5. Verificare che gli adattatori per conteggio non siano raggiunti dal
   consumatore comune.
6. Eseguire produttore e consumatore pubblici sulla macchina Seed per
   `N=2…4` e ottenere stato 42.
7. Rieseguire PNT-0342…0347 e PNT-0438…0441.

| Evidenza | Dimensione / impronta SHA-256 |
| --- | --- |
| Produttore pubblico TALP v2 | 14.580 byte / `caae68fd415944c76e22026359d37b8a50e49e9224126721ee673d51c88fb39a` |
| Consumatore pubblico con PNT-0346/PNT-0347 | 24.106 byte / `8a655e9926700d9d2159efffd6bdb053b33ffc4446cf863a5ff03db0cde43073` |
| TALP v2 `N=2` invariato | 450 byte / `07c047c1010069ac16e00bd580752e56bd30dc63b5bf53b29cb0c3b80f82d7e4` |
| TALP v2 `N=3` invariato | 677 byte / `618fdd05d2315ff18002b09d843c69076bd1cc01ad63c2028a847d8ba74606f4` |
| TALP v2 `N=4` invariato | 1.144 byte / `608c7bae8914a1ab281d1a9820d6e7eaad385da7bd4f1f38326eb28894561bef` |
| Mach-O pre-firma `N=2` invariato | 20.480 byte / `3987b2a97297c33b8bf1151059a33a7427db9d114c19ee5426408bdab39db443` |
| Mach-O pre-firma `N=3` invariato | 20.480 byte / `e7af9c5e71997dd8e9348cffa993623228c079150c4b8202d14ad384af3b1e3b` |
| Mach-O pre-firma `N=4` invariato | 20.480 byte / `a771c88d506dc309dc0d7ddf6c96d6100d3984b4a08ed44f1017b2f6ca02a7b6` |

Collegamenti: pacchetto topologico ↔
`src/seed/taleld-pacchetto-topologico.seed`; emettitore generale ↔
`src/seed/taleld-emissione-generale.seed`; adattatore ↔
`src/seed/talec-interfaccia-pubblica.seed`; prove ↔
`strumenti/verifica-interfaccia-pubblica-tale.py` e
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Rendere osservabile un Mach-O ottenuto da oggetti non appartenenti all'insieme pubblico | L'autenticazione chiusa precede la restituzione dell'emissione |
| Confondere l'elenco vuoto del piano con uno stato valido | Sentinella locale prima di osservare lo stato; emissione diretta soltanto dopo l'autenticazione canonica |
| Eseguire il piano dopo la classificazione integrale | Il primo stadio del consumatore è `PianoPacchettoTopologico` |
| Ammettere implicitamente `N=5` | Un controllo di dominio precedente al parser conserva il limite `N=2…4` e una prova negativa dedicata |
| Confondere la Bozza con il canone | Stato e prove distinguono PNT-0442 da PNT-0346/PNT-0347 Accettate |

## 9. Evoluzione e compatibilità

Il passo successivo deve ridurre la duplicazione residua dell'autenticazione
chiusa senza allargare il dominio pubblico: il prodotto generale non deve
diventare un nuovo profilo implicito. In alternativa, il prossimo incremento
può spostarsi verso una fase sostanziale della parte anteriore, se il confine
modulare risulta già completamente coperto dalle evidenze.

## 10. Profili

Non viene definito alcun nuovo profilo. I tre insiemi modulari PNT-0342
convergono sullo stesso parser, pianificatore ed emettitore Seed; il conteggio
resta un dato del pacchetto, non una scelta pubblica di profilo.

## 11. Riferimenti

- [PNT-0342](PNT-0342-pacchetto-talo-parametrico.md)
- [PNT-0345](PNT-0345-piano-topologico-parametrico.md)
- [PNT-0346](PNT-0346-pacchetto-talo-topologico.md)
- [PNT-0347](PNT-0347-emissione-generale-grafo-talo.md)
- [PNT-0441](PNT-0441-piano-topologico-parametrico-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
