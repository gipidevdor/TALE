---
pnt: 0326
titolo: "Vettore immutabile posseduto nel frame"
stato: Accettata
tipo: Standard
creata: 2026-08-11
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/349"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0005
  - 0013
  - 0319
  - 0324
  - 0325
grado: G2
---

# PNT-0326 — Vettore immutabile posseduto nel frame

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0326 |
| Titolo | Vettore immutabile posseduto nel frame |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#349](https://github.com/gpicchiarelli/TALE/issues/349) |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0319, PNT-0324, PNT-0325 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0M1`, quattro membri nel frame, nessun alias) |

## 2. Abstract

La proposta introduce un vettore locale immutabile di quattro `Intero`,
posseduto esclusivamente dalla procedura che lo dichiara e materializzato nel
suo frame. La durata termina al ritorno; il valore non può essere passato,
restituito, copiato o nominato fuori dall'ambito. Non esistono alias.

## 3. Motivazione

Il descrittore `u64` di PNT-0324 contiene al massimo tre membri `u16` e la sua
copia per valore di PNT-0325 non esercita memoria indirizzabile. Un quarto
elemento attraversa quel confine e richiede che layout, durata e proprietà
siano dichiarati prima di introdurre riferimenti o una ABI aggregata generale.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Puntatore implicito passato in `X0` | Crea alias e durata interprocedurale nascosti |
| Allocazione dinamica | Richiede allocatore, fallimento e rilascio non ancora normati |
| Copia automatica alla chiamata | Introduce una ABI aggregata prima del modello di proprietà |
| Possesso esclusivo nel frame | Rende osservabile la memoria senza riferimenti cedibili |

## 5. Specifica / soluzione

### 5.1 Sintassi e perimetro

La forma di PNT-0324 ammette nel profilo candidato esattamente quattro membri:

```text
VettorePosseduto ::= 'vettore' '(' Letterale ',' Letterale ',' Letterale ',' Letterale ')'
```

Il valore può inizializzare soltanto un legame locale `Vettore`. Sono ammesse
`lunghezza` ed `elemento` sul nome. Cinque o più membri restano fuori profilo.

### 5.2 Proprietà, durata e alias

Il legame locale è l'unico proprietario. La durata inizia dopo
l'inizializzazione completa e termina con il ritorno dalla procedura. Non sono
ammesse assegnazione, copia, passaggio come argomento, restituzione, cattura o
conservazione di un indirizzo. Un tentativo di cessione produce
`TALE-E-TALEC-PROPRIETA-001`. Di conseguenza il profilo non crea alias.

### 5.3 Layout nel frame

I quattro membri `u16` occupano in ordine lessicale i bit 0…15, 16…31, 32…47 e
48…63 di una parola `u64`. La lunghezza quattro appartiene al tipo statico e
non richiede metadati nel valore. La parola è conservata in una cella da sedici
byte del frame candidato; gli otto byte di imbottitura non appartengono al
valore, non vengono letti e non sono osservabili dal programma.

### 5.4 TALE-0 osservabile

La forma JSON `TALE-0-memoria-posseduta-v1` marca l'inizializzatore con
`rappresentazione: frame-posseduto` e conserva i quattro membri tipati. La
forma binaria candidata ha magic `T0M1` e aggiunge tre tag al profilo comune:

- `26` seguito da un `u64` little-endian codifica, nei quattro mezzi-word in
  ordine lessicale, l'inizializzatore posseduto;
- `27` produce la lunghezza statica quattro;
- `28` consuma descrittore, indice e ripiego e produce l'accesso totalizzato.

Il validatore rifiuta questi tag fuori da `T0M1`, tag di descrittore compatto
nel profilo memoria e forme troncate o con magic sconosciuto.

### 5.5 Abbassamento AArch64 candidato

L'inizializzazione costruisce la parola con `MOVZ`/`MOVK` e la conserva nel frame.
`lunghezza` produce quattro. `elemento` valuta indice e ripiego, carica la
parola con `LDR` a scostamento verificato dal frame e usa confronti e
`CSEL`; un indice fuori intervallo conserva il ripiego. Nessun indirizzo viene
esposto al programma o passato fra procedure.

## 6. Proprietà

Sono garantiti determinismo, immutabilità, accesso totalizzato, possesso
esclusivo, durata lessicale nel frame e assenza di alias. Non sono introdotti
puntatori, prestiti, mutazione, allocazione dinamica o ABI di ritorno aggregata.

## 7. Verifica

Il corpus `vettori/memoria-posseduta/` copre quarto elemento, lunghezza,
rifiuto di cinque membri e tentativo di cessione a una procedura. Oracolo e
frontend Seed producono forme equivalenti; il backend valida `T0M1`, TALO e
ingressi ostili. La VM attraversa sorgente → `T0M1` → AArch64 → TALO → Mach-O,
confronta gli artefatti byte per byte ed esegue il risultato con uscita 42.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare possesso per prestito | Nessun indirizzo è esprimibile o cedibile |
| Confondere profilo e canone aritmetico | Forma `T0M1` e profilo `talec-funzioni*`, stato ripetuto nell'indice |
| Rendere osservabile l'imbottitura | Solo i sedici bit del membro appartengono al valore |
| Anticipare una ABI generale | Passaggio e restituzione sono vietati |

## 9. Evoluzione e compatibilità

PNT-0324 e PNT-0325 restano invariati per i descrittori da uno a tre membri.
Prestiti, trasferimenti, restituzione o vettori di dimensione diversa
richiederanno una PNT distinta.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per il possesso nel frame
nel profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

Futura relazione fra possesso, prestito immutabile e restituzione di aggregati.

## 12. Riferimenti

PNT-0001 §§16, 19, 24, 40–42; PNT-0013; PNT-0319; PNT-0324; PNT-0325.
