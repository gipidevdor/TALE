---
pnt: 0465
titolo: "Esito diagnostico strutturato della coordinatrice"
stato: Bozza
tipo: Standard
creata: 2026-09-11
aggiornata: 2026-09-11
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
grado: G2
---

# PNT-0465 — Esito diagnostico strutturato della coordinatrice

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0465 |
| Titolo | Esito diagnostico strutturato della coordinatrice |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0464 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta consente alla coordinatrice di PNT-0464 di restituire il
`RisultatoIntero` scelto fra i due cammini di verifica, senza totalizzarlo
prematuramente. L'involucro `principale` recupera poi il valore con ripiego
zero. Selezione, firma composta, ritorno, chiamata e recupero attraversano
T0Z1, RIG1, TALO e l'uscita nativa. Non vengono aggiunti tipi, tag, operazioni,
ABI, formati o profili pubblici. La proposta è **Bozza** e non modifica il
canone Accettato.

## 3. Motivazione

PNT-0464 conserva i due esiti locali ma li riduce a `Intero` dentro la
coordinatrice. Una parte anteriore reale deve poter preservare lo stato di
successo o errore oltre il confine della fase, lasciando al chiamante la scelta
esplicita della politica di totalizzazione.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Catene in cui una coordinatrice restituisce uno fra due esiti strutturati prodotti da verifiche distinte |
| Nuova proprietà del compilatore | Un risultato somma selezionato attraversa il ritorno di procedura e l'ABI T0Z1/RIG1 prima del recupero nel chiamante |
| Avvicinamento a `talec` in TALE | Uno stadio può conservare lo stato diagnostico fino al confine successivo invece di collassarlo subito in uno scalare |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare a restituire `Intero` | Perde il lato successo/errore prima del confine di fase; respinta |
| Restituire sempre il secondo esito | Non esercita una selezione strutturata; respinta |
| Aggiungere un nuovo tipo diagnostico | Duplica `RisultatoIntero` e richiede codifica nuova; respinta |
| Selezionare un `RisultatoIntero` e recuperarlo nel chiamante | Riusa semantica e codifiche già candidate; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La coordinatrice di fase può avere la forma delimitata:

```text
funzione C(ingresso: Vettore) restituisce RisultatoIntero.
sia sintassi: Intero = elemento(ingresso, 0, 0).
sia tipi: Intero = elemento(ingresso, 1, 0).
sia primo: RisultatoIntero = V0(sintassi, O0(sintassi)).
sia secondo: RisultatoIntero = V1(tipi, O1(tipi)).
restituisce se sintassi uguale tipi allora primo altrimenti secondo.
```

L'involucro nullario deve applicare `recupera(C(F(...)), 0)`. Il confronto usa
nell'ordine i locali `sintassi` e `tipi`; i rami usano nell'ordine `primo` e
`secondo`; il ripiego è il letterale zero. Firma scalare, confronto invertito,
rami scambiati o ripiego diverso sono rifiutati dalla classe delimitata.

La dichiarazione storica del consumatore `combina` resta nel documento di otto
procedure, ma non è invocata dalla nuova coordinatrice. Ciò mantiene stabile
la raccolta dichiarativa mentre rende osservabile il nuovo attraversamento del
risultato.

### 5.2 T0Z1, RIG1 e risorse

T0Z1 conserva il risultato della coordinatrice come `RisultatoIntero`; il suo
corpo contiene due proiezioni `Intero`, due esiti locali e una selezione di tipo
somma. `principale` contiene una chiamata composta seguita dal recupero con
ripiego zero.

RIG1 abbassa la coordinatrice in quattro blocchi: `ingresso`, `esito_sintassi`,
`esito_tipi` e `unione`. Il blocco iniziale calcola le due verifiche e il
confronto; i due rami inoltrano un esito ciascuno; `unione` riceve un parametro
`Somma[Intero,Intero]` e lo restituisce. La procedura usa nove valori virtuali,
entro il limite normativo di sedici, e un parametro ABI.

La rappresentazione nativa riserva una seconda cella per ogni possibile valore
composto. Il profilo richiede diciannove celle di telaio; il limite interno
delle celle viene quindi elevato da 16 a 32. Restano invariati il limite di
sedici valori virtuali, quello di otto registri di argomento e la codifica del
telaio. Documenti che richiedono più di 32 celle sono ancora rifiutati.

### 5.3 Vettore ed evidenze

Il vettore
[`osservazioni-fase-esito-diagnostico.tale`](../vettori/nucleo-semantico/osservazioni-fase-esito-diagnostico.tale)
costruisce `(1, 7)`. I valori sono diversi, quindi la coordinatrice restituisce
il secondo esito, `successo(42)`; soltanto `principale` lo recupera e l'uscita
nativa è 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 953 byte | `e178a8d8e520c34ee11ce9c238e27e0a3f7c33ff472de4c1600978b90406bc38` |
| RIG1 | 1.136 byte | `03998f6d82d6463d7a91f074271b1d359e9449813b813c02b494800269711e52` |
| TALO | 1.748 byte | `2631fc602cb299b1e56fb7d4b3969723a58c4ef222e67af0ca9f66c42aa61785` |

I prodotti SeedBC correnti misurano 63.824 byte per la parte anteriore
componibile (195 procedure, SHA-256
`aa79273a87787694fd4debbb9ade82060ccb399fa26353c26a494b6e27d6b0ee`),
64.770 byte per il validatore RIG1 (125 procedure, SHA-256
`c04bd3bf36a0f3419d785fea3cd198bc786f9ac6c2bcd0a2ccf2ecf86a9c9f3c`)
e 61.256 byte per la parte posteriore RIG1 (147 procedure, SHA-256
`144d35f9365612125523221bc3a4b46c316569eaa8e67a7717324c7a498d5b86`). Le
forme PNT-0449…0464 restano byte-identiche; cambia soltanto la soglia interna
del telaio della parte posteriore.

L'involucro massimo materializza il sorgente a gruppi di quattro parole da
otto byte: con 2.048 byte di ingresso misura 65.370 byte e lascia 166 byte
sotto `FILE_CAP`, senza cambiare la lista osservata dalla procedura Seed.

## 6. Proprietà

### 6.1 Proprietà garantite

- i due esiti sono prodotti una volta e restano tipati come risultato;
- la condizione sceglie esattamente fra i due valori composti dominanti;
- l'unione conserva tag e carico senza totalizzazione implicita;
- il recupero avviene soltanto in `principale` con ripiego zero;
- T0Z1 e RIG1 sono ricodificabili byte per byte;
- TALO, Mach-O pre-firma e uscita 42 sono deterministici;
- la parte posteriore accetta le diciannove celle richieste e rifiuta oltre 32;
- gli artefatti dei vettori precedenti restano byte-identici.

### 6.2 Proprietà non garantite

La proposta non introduce diagnostiche testuali come valori, accumulo di più
errori, risultati parametrizzati, effetti, memoria, destrutturazione generale,
compilazione separata della fase o un profilo pubblico. Non consolida T0Z1 o
RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare firma composta, ordine del confronto, rami e ripiego zero.
3. Verificare i quattro blocchi RIG1, la dominanza e l'unione composta.
4. Ricodificare RIG1, eseguirla nell'oracolo e ottenere 42.
5. Rifiutare firme, confronti, rami, proiezioni e ripieghi corrotti.
6. Verificare il telaio positivo a diciannove celle e il rifiuto oltre 32.
7. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
8. Rieseguire regressioni SeedBC, terminologia e documentazione.

La verifica attuativa copre quattro sorgenti ostili, due mutazioni T0Z1, tre
mutazioni RIG1 e una violazione del limite interno di telaio; due sorgenti
ostili attraversano inoltre la macchina di Fondazione e producono TFD1.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Perdere il tag dell'esito in una chiamata | Firma composta e ritorno a due registri verificati in RIG1/TALO |
| Scambiare i cammini | Confronto e rami ricostruiti canonicamente e mutati in negativo |
| Totalizzare troppo presto | La coordinatrice restituisce la somma; recupero ammesso soltanto nel chiamante |
| Ampliare senza limite il telaio | Soglia esplicita di 32 celle e prova negativa oltre soglia |
| Ridurre il margine SeedBC | Dimensioni dei tre prodotti rigenerati e verificate sotto 65.536 byte |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile rende l'errore della fase informativo e
posizionato oppure separa la fase in un'unità compilabile. Ogni ampliamento
osservabile richiede una proposta dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma resta una
candidata selezionata dalla sintassi delimitata.
