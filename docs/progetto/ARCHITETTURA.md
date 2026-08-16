# Architettura del progetto

L’architettura di TALE comprende sia la catena di compilazione sia il modo in
cui il deposito rappresenta norma, codice e prove. Le due cose devono restare
allineate: una catena tecnicamente elegante ma priva di autorità normativa è
instabile; una norma senza attuazione o evidenza resta soltanto una decisione
da realizzare.

## La catena di compilazione

```text
                                  ┌──────────────┐
sorgente TALE ──→ TALE-0 ──→ RI ──→ AArch64     │
                                  └──────┬───────┘
                                         ↓
                                     taleas
                                         ↓
                                       TALO
                                         ↓
                                     taleld
                                         ↓
                                      Mach-O
```

`talec` governa il passaggio dal sorgente alle forme di più basso livello;
`taleas` codifica le istruzioni nel formato oggetto TALO; `taleld` valida e
collega l’oggetto in un eseguibile Mach-O. Nel profilo minimo attuale `talec`
può produrre direttamente il testo AArch64 o il TALO necessario alla
terminazione del processo. Tale percorso diretto è una proprietà del profilo,
non una ridefinizione dell’architettura completa.

## La catena di avvio

Un compilatore autonomo non può comparire dal nulla. TALE usa una catena di
avvio a strati:

1. piccoli nuclei macchina, descritti e verificabili, forniscono le operazioni
   indispensabili;
2. la macchina Seed esegue il formato `seedbc`;
3. il traduttore Seed porta i moduli TALE-Seed nel formato eseguibile dalla
   macchina;
4. `taleas`, `taleld` e `talec` sono espressi in TALE-Seed;
5. l’evoluzione successiva dovrà portare gli strumenti oltre Seed e infine
   all’autocompilazione.

Il passaggio 4 è dimostrato nel profilo del primo traguardo. Il passaggio 5 non
è ancora completo.

## Responsabilità delle cartelle

| Albero | Deve contenere | Non deve diventare |
| --- | --- | --- |
| `docs/normativa/` | decisioni formali, indice, proposte, vettori normativi | una raccolta di guide informali non distinguibili dal canone |
| `docs/progetto/` | spiegazioni stabili di identità, architettura e stato | una copia del documento fondativo |
| `docs/terminologia/` | repertorio, corrispondenze e regole redazionali | una fonte normativa concorrente o una rinomina cieca della storia |
| `docs/linguaggio/` | guide leggibili ai profili e ai concetti | una fonte normativa concorrente |
| `docs/agentic/` | metodo operativo, controlli e playbook | documentazione del linguaggio destinata agli utenti |
| `src/bootstrap/` | nuclei macchina e specifiche dell’avvio | una catena parallela affidata all’ambiente ospite |
| `src/seed/` | strumenti ufficiali in TALE-Seed e artefatti associati | una raccolta di riferimenti binari privi del sorgente autorevole |
| `strumenti/` | oracoli, controlli e generatori di sviluppo | il prodotto ufficiale mascherato da supporto |
| `prove/` | criteri e scenari di verifica | una seconda implementazione normativa |

Gli alberi `documentazione/` e `chatgpt/` alla radice sono conservati come
puntatori storici o aree ausiliarie. I nuovi contenuti stabili devono essere
collocati sotto `docs/`.

## Fonti di verità

| Informazione | Fonte autorevole |
| --- | --- |
| Stato di una PNT | `docs/normativa/INDICE.md` più metadati iniziali della proposta |
| Identità generale | PNT-0001 |
| Processo normativo | PNT-0000 e PNT di Processo Accettate |
| Contratto di un formato | PNT Accettata specifica e vettori da essa richiamati |
| Comportamento del prodotto | norma applicabile più sorgente e prova riproducibile |
| Stato di avanzamento | `docs/progetto/STATO.md`, aggiornato da evidenze eseguite |
| Obiettivo e priorità di autocompilazione | `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md` e `PIANO-DELLE-CAPACITA.md`, viste informative |
| Terminologia editoriale | `docs/terminologia/REPERTORIO.md`, subordinato alle PNT Accettate |

Le guide possono rendere più accessibile una fonte, ma devono sempre
permettere di risalire all’originale.

## Criteri di progettazione

La struttura privilegia, nell’ordine, correttezza, sicurezza, compatibilità
normativa, semplicità e verificabilità. Il determinismo viene prima delle
euristiche: artefatti pre-firma prodotti dallo stesso ingresso devono essere
confrontabili byte per byte quando la norma lo richiede.

La parametrizzazione è preferibile alla duplicazione. Un analizzatore capace
di percorrere una catena di operandi deve esprimere tale capacità con un ciclo
e un limite dichiarato; non con settantaquattro rami. Analogamente, una prova
parametrica deve mantenere i casi storici senza richiedere centinaia di copie
dello stesso algoritmo.
