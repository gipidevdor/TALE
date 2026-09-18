---
pnt: 0443
titolo: "Confine TALE-0 comune nella parte anteriore"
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
  - 0005
  - 0006
  - 0007
  - 0013
  - 0316
  - 0363
  - 0365
  - 0366
  - 0405
  - 0411
  - 0414
  - 0415
  - 0416
grado: G2
---

# PNT-0443 — Confine TALE-0 comune nella parte anteriore

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0443 |
| Titolo | Confine TALE-0 comune nella parte anteriore |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0366, PNT-0405, PNT-0411, PNT-0414…0416 |
| Grado | G2 |
| Stato attuativo | Candidata da attuare e verificare |

## 2. Abstract

La proposta rende `T0Z1` il risultato comune delle parti anteriori scalare e
componibile raggiunte dal comando `talec`. Il programma composto PNT-0411 e il
controllo con unione PNT-0405 non vengono più abbassati a RIG1 dentro il loro
riconoscitore: producono prima l'albero semantico tipato e risolto, poi usano lo
stesso ingresso Seed `TalecRIG1ParteAnterioreDaT0Z`, che riusa il traduttore
generale già impiegato dalla grammatica scalare.

Non vengono aggiunti profili, forme sorgente, firme binarie o artefatti
pubblici. La proposta rende esplicita una fase reale del compilatore e riduce
la divergenza fra i percorsi anteriori senza modificare RIG1, TALO o Mach-O.

## 3. Motivazione

PNT-0416 dichiara la catena `sorgente → T0Z1 → RIG1`, ma l'attuazione
operativa la realizza soltanto per la grammatica scalare. La parte componibile
costruisce T0Z1 in memoria e la consuma immediatamente nello stesso prodotto,
restituendo RIG1. Il comando pubblico possiede quindi due confini diversi per
la medesima fase semantica.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: restano i grafi scalari PNT-0416…0426 e le classi composte PNT-0405/PNT-0411 |
| Nuova proprietà del compilatore | Ogni parte anteriore RIG1 candidata produce prima una T0Z1 osservabile e usa un solo abbassatore Seed |
| Avvicinamento a `talec` in TALE | L'albero tipato e i riferimenti risolti diventano un prodotto di fase uniforme, separato dal calcolo eseguibile RIG1 |

La separazione è sostanziale: rende verificabile il significato sorgente prima
che blocchi, valori virtuali e salti della RI lo sostituiscano.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare l'abbassamento incorporato della parte componibile | Mantiene due architetture anteriori e nasconde la TALE-0 composta; respinta |
| Far restituire direttamente RIG1 anche alla parte scalare | Elimina il confine semantico proprio dove è già osservabile; respinta |
| Aggiungere un formato o un profilo per distinguere i percorsi | Duplica informazioni già presenti in T0Z1; respinta |
| Unire subito tutti i riconoscitori in un solo seedbc | Il grafo raggiungibile rischia `FILE_CAP`; non è necessario per uniformare il contratto di fase |
| Mantenere prodotti anteriori segmentati ma farli convergere su T0Z1 e su un solo abbassatore | Riduce la divergenza senza ampliare linguaggio o formati; adottata |

## 5. Specifica / soluzione

### 5.1 Parte anteriore componibile

Il prodotto riproducibile
`src/seed/talec-parte-anteriore-componibile.seedbc.bin` espone come ingresso:

```text
TalecTale0ParteAnterioreComponibileEsterna(
  testo: Elenco[Byte], dim: Naturale64
)
```

L'esito è:

- la T0Z1 da 538 byte della classe PNT-0411;
- la T0Z1 da 160 byte della classe PNT-0405;
- una TFD1 totalizzata per ogni rifiuto.

La funzione conserva il rifiuto che ha raggiunto l'offset maggiore e non
invoca alcun abbassatore RIG1. Il precedente ingresso combinato
`TalecRIG1ParteAnterioreComponibileEsterna` può restare come oracolo interno di
regressione, ma non è l'ingresso del prodotto né del comando pubblico.

### 5.2 Abbassamento comune

Il percorso a un sorgente diventa:

```text
sorgente → parte anteriore scalare o componibile → T0Z1
         → TalecRIG1ParteAnterioreDaT0Z → RIG1 → TALO → Mach-O
```

Il coordinatore riconosce soltanto la firma `T0Z1` per trasferire il prodotto
al secondo seedbc. Non interpreta dichiarazioni, tipi, nomi o nodi. Una RIG1
restituita direttamente dalla parte componibile non è più un successo valido
del percorso corrente.

L'opzione `--conserva-ri` continua a conservare RIG1, cioè il prodotto
effettivamente consumato dalla parte posteriore. La T0Z1 resta osservabile
attraverso il prodotto Seed anteriore e le prove di confine; questa proposta
non aggiunge un'opzione pubblica.

### 5.3 Segmentazione attuativa

Le parti anteriori scalare, componibile e RIM1 storica restano programmi
seedbc distinti per rispettare `FILE_CAP`. La segmentazione è una proprietà di
risorsa, non una distinzione semantica: i primi due prodotti condividono firma
d'uscita, validatore implicito nell'abbassatore e destinazione RIG1.

### 5.4 Compatibilità

- gli stessi sorgenti positivi conservano RIG1, TALO, Mach-O e stato nativo;
- le stesse varianti negative conservano TFD1 e posizione;
- i prodotti RIM1 Accettati non cambiano;
- T0Z1, RIG1, TALO e Mach-O non cambiano codifica;
- nessun nome o numero di profilo entra nel comando pubblico.

## 6. Proprietà

- l'albero semantico composto esiste come uscita byte per byte della parte
  anteriore, prima dell'abbassamento;
- tipi, firme e riferimenti risolti sono verificabili separatamente da blocchi
  e valori virtuali RIG1;
- un solo prodotto Seed abbassa T0Z1 per i percorsi scalare e componibile;
- il coordinatore ospite trasferisce byte per firma e non ricostruisce
  semantica;
- la classe di programmi, la sintassi e il dominio modulare restano invariati.

La proposta non rende ancora generale il riconoscitore PNT-0405/PNT-0411, non
fonde fisicamente tutti i parser sotto `FILE_CAP` e non rende T0Z1 canone:
PNT-0363/PNT-0365 restano Bozze.

## 7. Verifica

1. Eseguire il prodotto componibile sulla macchina Seed e ottenere T0Z1 da
   538 byte per PNT-0411 e da 160 byte per PNT-0405.
2. Confrontare entrambe le T0Z1 con gli alberi prodotti direttamente dai
   riconoscitori Seed e con l'oracolo, byte per byte.
3. Passare le T0Z1 allo stesso `TalecRIG1ParteAnterioreDaT0Z` usato dal percorso scalare e
   ottenere RIG1 da 793 e 325 byte.
4. Conservare RIG1 dal comando pubblico e confrontarla con l'abbassamento
   separato.
5. Ottenere gli stessi TALO, Mach-O pre-firma e stati nativi 42/30.
6. Verificare una TFD1 componibile sulla macchina Seed e l'assenza di uscite
   parziali.
7. Verificare staticamente che l'ingresso attivo del prodotto componibile non
   raggiunga funzioni `TalecRIG1*DaT0Z`.
8. Rieseguire le regressioni della parte anteriore, T0Z1, RIG1, RIM1 e del
   comando pubblico.

Collegamenti: proposta ↔
`TalecTale0ParteAnterioreComponibileEsterna` ↔
`emit_talec_parte_anteriore_componibile` ↔
`TalecRIG1ParteAnterioreDaT0Z` ↔
`strumenti/talec.py` ↔ `strumenti/prova-talec-ri-minima-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare la segmentazione seedbc per profili semantici | Stessa firma T0Z1, stesso abbassatore e nessun selettore pubblico |
| Accettare una TFD1 come T0Z1 perché entrambe iniziano con `T` | Confronto completo della firma a quattro byte prima dell'abbassamento |
| Cambiare accidentalmente la RIG1 | Confronto byte per byte con il percorso incorporato di regressione |
| Presentare una classe chiusa come parser generale | Limite esplicito e prove soltanto per PNT-0405/PNT-0411 |
| Superare `FILE_CAP` | Prodotti anteriori ancora segmentati e dimensioni controllate in rigenerazione |

## 9. Evoluzione e compatibilità

Il passo successivo deve sostituire almeno un riconoscitore componibile chiuso
con costruzione parametrica di dichiarazioni ed espressioni nello stesso
albero T0Z1. La fusione fisica dei prodotti anteriori viene dopo la riduzione
del grafo raggiungibile; non deve essere simulata con profili o selettori.

## 10. Profili

Non viene definito alcun profilo. Le due famiglie candidate condividono il
medesimo confine semantico e il medesimo abbassatore; la precedenza dei
prodotti anteriori resta una strategia attuativa deterministica.

## 11. Riferimenti

- [PNT-0363](PNT-0363-tale-zero-semantica-v1.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0415](PNT-0415-prima-composizione-semantica-nell-ingresso.md)
- [PNT-0416](PNT-0416-ingresso-scalare-generale-controllo-composto-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
