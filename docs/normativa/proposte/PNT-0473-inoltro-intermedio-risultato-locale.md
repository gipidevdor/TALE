---
pnt: 0473
titolo: "Inoltro intermedio del risultato locale"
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
grado: G2
---

# PNT-0473 — Inoltro intermedio del risultato locale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0473 |
| Titolo | Inoltro intermedio del risultato locale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0393, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0472 |
| Grado | G2 |
| Stato attuativo | Implementata come candidata; catena diretta e casi ostili verificati |

## 2. Abstract

La proposta inserisce fra il legame `r` di PNT-0472 e il consumatore
`combina` una procedura unaria `inoltraDiagnostica`, tipata
`RisultatoIntero → RisultatoIntero`. Lo stesso valore locale resta inoltre lo
scrutinio del `recupera` terminale. Produzione, inoltro e ispezione sono così
tre confini distinti, senza nuovi tipi, operazioni, ABI, formati o profili
pubblici. La proposta è **Bozza** e non modifica il canone Accettato.

## 3. Motivazione

Un compilatore scritto in TALE deve poter separare la produzione di una
diagnostica dal livello che la instrada e da quello che decide il ripiego.
PNT-0472 passa il valore direttamente al consumatore; una procedura intermedia
dimostra che il risultato composto attraversa una firma dichiarata, viene
restituito per valore e conserva la propria identità nel chiamante.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Chiamanti che inoltrano un risultato locale attraverso una procedura tipata prima del consumo |
| Nuova proprietà del compilatore | Un risultato composto locale attraversa chiamata e ritorno senza ricostruzione né perdita del successivo uso |
| Avvicinamento a `talec` in TALE | Le diagnostiche possono essere instradate da uno stadio intermedio prima della politica terminale |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il passaggio diretto di PNT-0472 | Non esercita ritorno e parametro strutturati nello stadio intermedio; respinta |
| Ricostruire il risultato dentro l'inoltratore | Perde identità e può alterare il carico diagnostico; respinta |
| Aggiungere un opcode di inoltro | Parametri, chiamate e ritorni RIG1 sono già sufficienti; respinta |
| Procedura identità tipata | Isola il confine richiesto e riusa formato e ABI correnti; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La forma positiva aggiunge alle otto procedure di PNT-0472, prima di
`principale`:

```text
funzione inoltraDiagnostica(esito: RisultatoIntero) restituisce RisultatoIntero.
restituisce esito.
```

Il corpo terminale diventa:

```text
funzione principale() restituisce Intero.
sia r: RisultatoIntero = controllaTipi(0, sondaTipi(1)).
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  inoltraDiagnostica(r),
  recupera(r, 1)
).
```

Il parametro stabile `esito` ha tipo `RisultatoIntero`, è il solo parametro
dell'inoltratore e ne costituisce l'unico valore restituito. `r` resta il
locale zero di `principale`, prodotto una volta e usato una volta come
argomento dell'inoltratore e una volta come scrutinio del recupero. Nomi,
tipi, ordine, arità, corpi o posizioni differenti restano fuori dalla classe
delimitata. L'uscita osservabile resta 42.

### 5.2 Confini binari e risorse

T0Z1 aggiunge un nono record di procedura dopo la coordinatrice e prima di
`principale`; il suo parametro e il ritorno hanno tipo `RisultatoIntero`. Il
corpo di `principale` conserva il legame `18`, due riferimenti locali `19` e
aggiunge una chiamata nominata all'indice sette. RIG1 abbassa l'inoltratore a
un parametro composto restituito direttamente e `principale` a una chiamata
unaria alimentata dal medesimo valore SSA già scrutinato dal recupero.

Il limite dei valori virtuali resta sedici e quello delle celle interne
indirizzabili resta 32. Nessun tag, opcode, tipo, formato o contratto di
chiamata viene esteso.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0472 restano byte-identiche;
- l'inizializzatore di `r` è valutato una sola volta;
- firma, parametro e ritorno dell'inoltratore sono `RisultatoIntero`;
- T0Z1 conserva entrambi i riferimenti al locale zero e la chiamata nominale;
- RIG1 riusa un solo valore SSA fra inoltro e scrutinio;
- l'inoltratore non ricostruisce né ispeziona il risultato;
- sorgenti e artefatti con nome, firma, corpo, indice o usi corrotti sono rifiutati;
- T0Z1, RIG1, TALO e Mach-O pre-firma sono deterministici;
- il comando pubblico termina con 42 e i prodotti restano sotto `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce alias generali, locali mutabili, trasformazioni del
risultato dentro l'inoltratore, più risultati locali, moduli della fase o un
profilo pubblico. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare nono record, firma composta, parametro e ritorno identità.
3. Verificare in RIG1 la singola produzione di `r`, la chiamata unaria e il
   riuso dello stesso valore SSA nel recupero.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare sorgenti e mutazioni T0Z1/RIG1 di nome, firma, corpo e riferimenti.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e i casi negativi nella macchina di Fondazione.
8. Misurare l'ingresso massimo e rigenerare i prodotti SeedBC dipendenti.

Il vettore
[`osservazioni-fase-inoltro-risultato-locale.tale`](../vettori/nucleo-semantico/osservazioni-fase-inoltro-risultato-locale.tale)
costituisce l'evidenza positiva. Le misure riproducibili sono:

| Evidenza | Misura / SHA-256 |
| --- | --- |
| Sorgente | 1.558 byte / `d784fa36ec32d0a33466c9e89258be27086dc3940632a5d708538d21821cb5e4` |
| T0Z1 | 1.089 byte / `5d1035569cff52d6d2f0e42755f650423d9fd2466a1d30690f9be3ed4c307a8b` |
| RIG1 | 1.264 byte / `be98422cc59b22492fb2484af6e76b207cdd53fa4aed986da37cd69f7a894677` |
| TALO | 1.943 byte / `5953fe59093cec844943948d3b28b6d18d6d2d0894f47f380ca10478fa8e9e61` |
| Parte anteriore componibile | 65.134 byte / `8116b637880c0b8f771e4e64c316a915a2e4590bfb239c963ad0ccbe02dcb1c6` |
| Trasformatore RIG1 | 19.607 byte / `560ed3f26400b83cd79eb7a4455ec71feb12f63c0de37a92295a674bb8abfbf9` |
| Validatore RIG1 | 57.286 byte / `e80725d4ac7eb48670aa76434ffb89210a0404e6a2dacd04bd3ea3d017ad78d9` |
| Parte posteriore RIG1 | 63.175 byte / `166b2cc5eedd66be94cca2b774c9a6b57307042b62eb13bd6d2b509e85d2068b` |

L'involucro del vettore positivo misura 65.444 byte. Il caso limite uniforme da
2.048 byte usa la materializzazione senza perdita delle code uniformi, misura
64.118 byte e lascia 1.418 byte sotto `FILE_CAP`. Quattro sorgenti e quattordici
mutazioni T0Z1/RIG1 mirate sono rifiutate; i 55 percorsi diretti, le 64 varianti
e tutti i profili PNT-0449…0472 restano positivi e byte-identici.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Ricostruire il risultato nell'inoltratore | Ritorno diretto del solo parametro, verificato in T0Z1 e RIG1 |
| Rivalutare l'inizializzatore | Conteggio della sola catena di produzione nel chiamante |
| Confondere il valore restituito con `r` | Identità SSA verificata sull'arco di chiamata e sullo scrutinio |
| Esaurire `FILE_CAP` | Misura del caso massimo e compattazione solo se semanticamente equivalente |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile può conservare due risultati strutturati distinti
nel chiamante oppure far applicare all'inoltratore una selezione tipata. Ogni
variazione osservabile richiede una proposta dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0393](PNT-0393-legame-locale-risultato-interprocedurale.md)
- [PNT-0472](PNT-0472-riuso-strutturato-risultato-locale.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
