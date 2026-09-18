---
pnt: 0447
titolo: "Tabella nominale riusabile per i risultati locali"
stato: Bozza
tipo: Standard
creata: 2026-09-10
aggiornata: 2026-09-10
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
  - 0406
  - 0411
  - 0414
  - 0416
  - 0443
  - 0444
  - 0445
  - 0446
grado: G2
---

# PNT-0447 — Tabella nominale riusabile per i risultati locali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0447 |
| Titolo | Tabella nominale riusabile per i risultati locali |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-10 / 2026-09-10 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0366, PNT-0405, PNT-0406, PNT-0411, PNT-0414, PNT-0416, PNT-0443…0446 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta estrae una rappresentazione nominale compatta, riusata dai
riconoscitori composti PNT-0405, PNT-0406 e PNT-0411 per rilevare dichiarazioni
duplicate e risolvere riferimenti. Come prima applicazione osservabile, i due
produttori nullari di PNT-0406 acquisiscono nomi alfabetici dal sorgente e li
conservano in T0Z1 e RIG1; `principale` resta il solo nome pubblico fisso. Non
cambiano codifica, ABI, profili o semantica dei risultati. La proposta è
**Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0444…0446 dimostrano la risoluzione nominale in due grammatiche composte,
ma ripetono confronti e accessi a coppie di intervalli sorgente. Inoltre
PNT-0406 continua a incorporare i nomi `iniziale` e `alternativo`, pur avendo
la stessa esigenza di associare dichiarazioni e chiamate prima dell'emissione.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | PNT-0406 con ridenominazioni alfabetiche indipendenti dei due produttori nullari |
| Nuova proprietà del compilatore | Una tabella di intervalli sorgente alimenta controlli di unicità e risoluzione in tre riconoscitori composti |
| Avvicinamento a `talec` in TALE | Un'altra coppia di simboli applicativi cessa di essere incorporata e l'analisi nominale diventa infrastruttura condivisa |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare confronti specifici in ogni riconoscitore | Mantiene duplicazione e rischio di divergenza diagnostica; respinta |
| Introdurre subito una tabella dinamica per l'intera lingua | Supera la minima estensione semanticamente verificabile; rinviata |
| Conservare i nomi storici di PNT-0406 | Non esercita il riuso su una seconda classe osservabile; respinta |
| Tabella compatta di intervalli per le grammatiche chiuse correnti | Riusa un contratto piccolo senza cambiare formati pubblici; adottata |

## 5. Specifica / soluzione

### 5.1 Tabella nominale interna

Ogni voce occupa quattro byte e contiene, in ordine, inizio e fine a 16 bit
nel sorgente già convalidato. La tabella è interna alla parte anteriore: non è
serializzata in T0Z1 o RIG1 e non costituisce un nuovo formato. Le grammatiche
chiuse correnti richiedono al massimo cinque voci.

I chiamanti verificano che ogni intervallo non sia vuoto;
`ConflittoTabellaNominaleF0` controlla che non coincida con `principale` e non
duplichi alcuna voce già inserita.
`RisolviTabellaNominaleF0` legge l'identificatore nella posizione corrente e
lo confronta con la voce richiesta. Un riferimento diverso produce
`TALE-E-TALEC-NOME-001`; una dichiarazione duplicata produce
`TALE-E-TALEC-NOME-002`.

PNT-0405 e PNT-0411 adottano gli stessi ausili senza ampliare il proprio
dominio. PNT-0406 li usa per i due produttori e per le due chiamate di
`principale`.

### 5.2 Dominio sorgente candidato PNT-0406

Ordine, firme, corpi, legami locali e recuperi restano quelli di PNT-0406. I
due nomi di funzione sono sequenze non vuote di lettere ASCII, devono essere
distinti e non possono essere `principale`. Ogni inizializzatore deve chiamare
il produttore corrispondente; riferimenti incrociati o assenti sono rifiutati.

I nomi dei legami `primo` e `secondo` restano parte della forma chiusa. La
proposta non autorizza il riordinamento delle dichiarazioni né corpi generali.

### 5.3 Costruzione T0Z1 e abbassamento RIG1

Siano `n0` e `n1` le lunghezze dei produttori. I primi due record T0Z1
misurano `26+n0` e `26+n1` byte; il record di `principale` resta di 95 byte.
Inclusa l'intestazione, il documento misura:

```text
157 + n0 + n1 byte
```

Il documento RIG1 misura:

```text
311 + n0 + n1 byte
```

I validatori attraversano i record mediante le dimensioni incorporate,
estraggono i due nomi e ricostruiscono l'istanza attesa byte per byte. Gli
indici risolti restano `0`, `1` e `2`; TALO, Mach-O e convenzione di chiamata
non cambiano.

### 5.4 Compatibilità

I costruttori storici diventano involucri dei costruttori nominali usando
`iniziale` e `alternativo`. Il vettore PNT-0406 conserva T0Z1 da 176 byte,
SHA-256
`15386cd065973395cd4a976922c9df9e96bea63ebe3f9d9cf8c50c88119f6237`,
e RIG1 da 330 byte, SHA-256
`8d904497adc9db29b3a9dfa9a4b988905e90a5774c5cdbba14966993ae36261b`.

## 6. Proprietà

### 6.1 Proprietà garantite

- un unico contratto interno controlla duplicati e riferimenti nelle tre
  grammatiche composte interessate;
- i due nomi PNT-0406 sono conservati senza normalizzazione in T0Z1 e RIG1;
- dimensioni e offset dipendono soltanto dalle lunghezze nominali;
- diagnostiche nominali e mancata emissione parziale restano deterministiche;
- il vettore storico PNT-0406 e le classi PNT-0405/PNT-0411 restano compatibili;
- il coordinatore ospite non analizza la tabella o il programma.

### 6.2 Proprietà non garantite

La tabella non è ancora un ambiente nominale generale, non gestisce ambiti o
riordinamenti e non sostituisce le grammatiche chiuse. T0Z1 e RIG1 restano
formati candidati e non sostituiscono RIM1 Accettata.

## 7. Verifica

1. Compilare il vettore con `primaProva` e `secondaProva` sulla macchina Seed.
2. Confrontare T0Z1 da 179 byte, SHA-256
   `d140ffde8b285d0cc05799245db2d12c2b22b1a9e5386b7a9fa13a4fa5673847`.
3. Abbassare dal file T0Z1 e confrontare RIG1 da 333 byte, SHA-256
   `3e3be040033144b82458dedd301a21ba5e0f992beb9613f25fe6e4cc5da805c4`.
4. Convalidare RIG1, compilare con il comando pubblico e osservare lo stato
   nativo 42.
5. Provare un riferimento assente, una seconda dichiarazione duplicata e il
   riuso di `principale`; attendere `NOME-001`/`NOME-002` senza uscita parziale.
6. Rieseguire i vettori storici PNT-0405, PNT-0406 e PNT-0411, oltre alle
   prove Seed, RIG1 ostili, semantica, documentazione e terminologia.

Il vettore positivo è
[`due-risultati-locali-nomi-parametrici.tale`](../vettori/nucleo-semantico/due-risultati-locali-nomi-parametrici.tale).

## 8. Rischi e interazioni

La tabella contiene offset derivati da ingresso non fidato. Gli ausili operano
solo su intervalli prodotti dal lettore, con numero di voci esplicito e limite
chiuso; costruttori e validatori controllano inoltre dimensioni e contenuto del
documento. La proposta interagisce con PNT-0443 per il confine T0Z1 comune,
con PNT-0444/PNT-0446 per il riuso nominale e con PNT-0406 per la classe
estesa. Non modifica le PNT Accettate di RIM1, TALI, TALO o TALP.

## 9. Evoluzione e compatibilità

La modifica è additiva nel dominio candidato. Gli ingressi storici producono
gli stessi byte tramite involucri compatibili e non richiedono migrazione. Un
incremento successivo potrà applicare la tabella a un'ulteriore grammatica o
separare la raccolta delle dichiarazioni dalla lettura dei corpi.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La nuova istanza resta
nel percorso componibile candidato PNT-0406; non aggiunge discriminanti RIM1,
opzioni del comando o contratti modulari.

## 11. Sicurezza e determinismo

Identificatori, intervalli e dimensioni sono convalidati prima di interpretare
o abbassare i record. Ogni stadio ricostruisce l'istanza attesa; nessun nome
fornito dall'ingresso sceglie codice ospite. A parità di sorgente, T0Z1, RIG1,
TALO pre-firma e Mach-O pre-firma restano deterministici.

## 12. Stato attuativo

La candidata è attuata nella parte anteriore Seed componibile, nei costruttori
e validatori T0Z1/RIG1 e nelle prove d'interprete, VM e comando pubblico. Lo
stato **Bozza** rimane invariato: accettazione e consolidamento richiedono il
processo PNT-0000.
