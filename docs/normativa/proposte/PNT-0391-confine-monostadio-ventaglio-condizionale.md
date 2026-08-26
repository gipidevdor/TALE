---
pnt: 0391
titolo: "Confine monostadio del ventaglio condizionale"
stato: Bozza
tipo: Standard
creata: 2026-08-26
aggiornata: 2026-08-26
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0365
  - 0366
  - 0375
  - 0390
grado: G2
---

# PNT-0391 — Confine monostadio del ventaglio condizionale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0391 |
| Titolo | Confine monostadio del ventaglio condizionale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0365, PNT-0366, PNT-0375, PNT-0390 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato; resta Bozza |

## 2. Abstract

La proposta rende monostadio il tratto anteriore del ventaglio condizionale di
PNT-0390: una procedura Seed riceve il sorgente TALE e restituisce direttamente
il documento centrale T0Z1. T0K1 non è più un ingresso, un'uscita o un
artefatto fra stadi della catena candidata; resta disponibile soltanto come
oracolo storico di equivalenza.

Il frontend può riusare internamente le primitive di analisi e normalizzazione
esistenti. Questa proposta elimina il contratto osservabile T0K1 dal percorso,
non impone una riscrittura preventiva delle rappresentazioni temporanee
interne al parser.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: cambia la realizzazione del profilo PNT-0390, non la sua semantica |
| Proprietà del compilatore | Il frontend Seed emette il grafo T0Z1 condizionale da un ingresso sorgente senza scambio intermedio T0K1 |
| Avvicinamento a `talec` in TALE | Il primo confine centrale del percorso condizionale coincide con l'uscita del frontend e richiede uno stadio Seed in meno |

L'incremento riduce superficie di bootstrap e numero di contratti osservabili
senza aumentare limiti o capacità del linguaggio Seed.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare T0K1 come stadio separato | Mantiene un confine storico privo di ruolo semantico candidato; respinta |
| Produrre direttamente RIG1 | Salta il confine centrale tipizzato T0Z1; respinta |
| Incorporare soltanto il vettore canonico | Non prova un frontend su ingresso variabile; respinta |
| Esporre sorgente → T0Z1 e conservare T0K1 come oracolo | Riduce la catena e mantiene il confronto di bootstrap; proposta |

## 5. Specifica / soluzione

### 5.1 Ingresso e uscita

L'ingresso è un `Elenco[Byte]` UTF-8 con dimensione esplicita e segue il
profilo sorgente di PNT-0390. Il risultato usa il contratto Seed
`posizione, errore, dimensione, dati`; in caso di successo `dati` è un
documento T0Z1 canonico.

La procedura deve accettare almeno il vettore canonico e la variante con
selettore zero e deve conservare le diagnostiche del frontend storico per gli
ingressi illeciti.

### 5.2 Confine osservabile

La catena candidata è:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O
```

Nessun file, argomento di stadio o risultato esterno T0K1 appartiene al
percorso. Il formato storico può essere costruito separatamente nelle prove e
convertito in T0Z1 per dimostrare l'equivalenza byte per byte.

### 5.3 Compatibilità

La proposta non modifica T0K1, T0Z1, RIG1, TALO, ABI, diagnostiche o semantica
del programma. Il T0Z1 prodotto dal nuovo ingresso deve coincidere con quello
del percorso storico e con l'oracolo semantico.

## 6. Proprietà

### 6.1 Proprietà garantite

- sorgente variabile, non sostituito con il solo canone incorporato;
- uscita T0Z1 deterministica e byte-identica agli oracoli;
- nessun confine T0K1 nella catena candidata;
- conservazione delle prove di non strettezza, tipi, arità e risoluzione;
- un solo stadio Seed per il tratto TALE → T0Z1;
- rispetto invariato del limite di 65.536 byte.

### 6.2 Proprietà non garantite

La proposta non elimina tutte le strutture temporanee storiche interne, non
ritira il convertitore T0K1, non generalizza il frontend a ogni programma
funzionale e non introduce risultati d'errore come valori TALE.

## 7. Verifica

Il vettore
`vettori/nucleo-semantico/ventaglio-condizionale-due-consumatori.tale` deve
attraversare il percorso monostadio e terminare con 42.

La verifica deve dimostrare:

1. T0Z1 byte-identica al percorso storico T0K1 → T0Z1 e all'oracolo;
2. ingresso sorgente realmente fornito allo stadio Seed;
3. variante con selettore zero accettata e risultato 24;
4. rifiuto degli otto ingressi sorgente ostili PNT-0390;
5. assenza di T0K1 fra gli stadi eseguiti dalla macchina Seed;
6. RIG1, TALO e Mach-O invariati e uscita RI/nativa 42;
7. artefatto frontend entro 65.536 byte e riproducibile.

### 7.1 Evidenza attuativa

| Artefatto / proprietà | Evidenza riproducibile |
| --- | --- |
| Sorgente fornito allo stadio | 483 byte; SHA-256 `0e0b49403fd949812925dc52fe363bf6d6158a46cf3b3d0547851cc485fbc6cb` |
| Oracolo storico separato | T0K1 da 620 byte; SHA-256 `d72a39e007515f4811e4d6e9ebe2909d07f1577ed4400f9565e004c43ad86d10` |
| Primo confine candidato | T0Z1 diretta da 337 byte; SHA-256 `aa4df4da75649ba6d23eb15e70cf005309bdac5bd3d76c1e01ccf0e5a2b66f8a` |
| Catena successiva | RIG1 438 byte (`c7ba262181af595871d70966af78b6824e9615d9db2caec54470dbcc6974b841`); TALO 816 byte (`6579fb54ea4241a770c19e7775a2a29a36f107f85e42912f6d9c88c7288406f6`); Mach-O pre-firma 20.480 byte (`df68784b141d2ebc1c9b5d180975fe9074e293f6fca58e5f89bf231dec68c4dd`); valori fra parentesi SHA-256; uscita nativa 42 |
| Stadi Seed osservabili | TALE→T0Z1 52.936 byte; T0Z1→RIG1 14.546; RIG1→TALO 25.407; TALO→Mach-O 8.080 |
| Equivalenza | T0Z1 diretta byte-identica sia a T0K1→T0Z1 sia all'oracolo semantico |
| Varianti e negativi | selettore zero produce 24; otto sorgenti ostili rifiutati; conteggi condivisi invariati a 205 ingressi e 78 T0Z1 ostili |

`python3 strumenti/verifica-tale0-semantica-seed.py`,
`python3 strumenti/verifica-rig1-seed.py` e
`python3 strumenti/prova-talec-rig1-vm.py` superano. L'ultimo comando esegue
quattro seedbc separati fra i cinque confini della catena, confronta ogni
uscita con l'oracolo e firma ad hoc soltanto la copia destinata all'esecuzione.
T0K1 viene prodotto esclusivamente nel riferimento ospitante, non è scritto
in `VM_OUTPUT` e non alimenta alcuno stadio candidato.

## 8. Rischi e interazioni

PNT-0365, PNT-0366, PNT-0375, PNT-0390 e questa proposta restano Bozze. Il
rischio principale è chiamare «diretta» una catena che continui a esporre
T0K1: le prove devono eseguire un solo seedbc fra sorgente e T0Z1, non soltanto
confrontare il risultato finale.

## 9. Evoluzione e compatibilità

Un incremento successivo può eliminare anche le rappresentazioni temporanee
storiche dall'interno del parser oppure introdurre risultati d'errore
interprocedurali tipati. Nessuno dei due casi è implicato dalla proposta.

## 10. Profili

Il profilo sorgente, T0Z1 e RIG1 coincide con PNT-0390; cambia soltanto il
numero e il contratto osservabile degli stadi anteriori.

## 11. Domande aperte

1. Eliminazione delle strutture storiche interne al parser.
2. Risultati d'errore interprocedurali.
3. Provenienza autenticata delle diagnostiche.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0365, PNT-0366, PNT-0375, PNT-0390 e questa
proposta (Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.
