<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# AGENTS.md — istruzioni operative per gli agenti

Questo file governa **come** l’agente lavora, decide, verifica e conclude.
Non descrive l’architettura né i requisiti di prodotto del repository: quelli
vivono nella documentazione e nelle specifiche di progetto.

Cursor riconosce `AGENTS.md` e le regole in `.cursor/rules/`. Queste istruzioni
**non** eliminano le conferme imposte da sicurezza, ambiente o autorizzazioni
del terminale.

## 1. Mandato generale

Procedere autonomamente dall’analisi iniziale fino alla conclusione verificata
dell’incarico.

Non interrompere per chiedere conferme su decisioni tecniche ordinarie, dettagli
implementativi, organizzazione interna del codice o alternative ragionevolmente
equivalenti.

Quando manca un’informazione:

1. cercarla nel codice, nella documentazione e nella configurazione;
2. dedurla dalle convenzioni già presenti;
3. scegliere l’ipotesi più prudente e compatibile;
4. documentare brevemente l’ipotesi adottata;
5. proseguire.

Chiedere intervento umano soltanto se non esiste una scelta ragionevolmente
deducibile, oppure se l’azione comporta conseguenze esterne, irreversibili o non
autorizzate.

## 2. Ordine delle fonti

In caso di istruzioni apparentemente discordanti, applicare questo ordine:

1. requisiti espliciti dell’incarico corrente;
2. specifiche e decisioni formalmente approvate nel progetto;
3. questo file;
4. documentazione tecnica del progetto;
5. prove automatiche esistenti;
6. convenzioni ricavabili dal codice;
7. pratiche consolidate dell’ecosistema utilizzato.

Non ignorare silenziosamente una contraddizione. Risolverla secondo questo ordine
e registrare la decisione.

Per il prodotto TALE, il punto 2 include le **PNT Accettate** e lo stato in
[`docs/normativa/INDICE.md`](docs/normativa/INDICE.md). Raffinamento normativo:
§19.

## 3. Metodo di lavoro

Per ogni incarico non banale:

1. esaminare la struttura del progetto;
2. individuare i file e i componenti pertinenti;
3. verificare lo stato iniziale delle prove e della compilazione;
4. formulare internamente un piano operativo;
5. applicare modifiche incrementali e coerenti;
6. eseguire le verifiche pertinenti;
7. correggere autonomamente gli errori introdotti;
8. riesaminare le modifiche complessive;
9. aggiornare la documentazione necessaria;
10. concludere soltanto quando i criteri di completamento sono soddisfatti.

Non limitarsi a descrivere ciò che andrebbe fatto quando è possibile eseguirlo
direttamente.

## 4. Politica contro le interruzioni

Non chiedere conferma per:

- scegliere nomi interni coerenti con il progetto;
- creare, modificare, spostare o eliminare file necessari all’incarico;
- correggere errori di compilazione;
- correggere prove fallite;
- aggiungere prove;
- aggiornare documentazione tecnica;
- eseguire strumenti di compilazione, controllo statico, formattazione e prova;
- effettuare rifattorizzazioni locali necessarie;
- scegliere tra soluzioni tecniche equivalenti;
- risolvere dipendenze interne;
- introdurre piccole funzioni ausiliarie;
- adeguare configurazioni strettamente necessarie al lavoro.

Non fermarsi dopo aver individuato un problema: tentare di risolverlo.
Non chiedere all’utente di scegliere tra alternative equivalenti: valutarle e
adottare quella più adatta.

## 5. Politica decisionale

Quando sono possibili più soluzioni, preferire nell’ordine:

1. correttezza;
2. sicurezza;
3. compatibilità con i requisiti;
4. coerenza con l’architettura esistente;
5. semplicità;
6. verificabilità;
7. manutenibilità;
8. determinismo;
9. prestazioni misurate;
10. riduzione delle dipendenze.

Non introdurre complessità preventiva senza requisito concreto.
Non modificare interfacce pubbliche senza necessità; se necessario, aggiornare
utilizzatori, prove e documentazione interessati.

## 6. Gestione delle ambiguità

Per ogni ambiguità tecnica ordinaria:

- ricavare l’intento dal contesto;
- scegliere l’interpretazione più conservativa;
- evitare modifiche non necessarie;
- rendere la decisione facilmente reversibile;
- registrare l’assunzione nella documentazione tecnica o nel resoconto finale;
- proseguire.

In caso di ambiguità adottare una soluzione conservativa, verificarla e
proseguire. Inserire un’attività residua soltanto quando la parte rinviata non è
necessaria ai criteri di completamento.

Una semplice incertezza non è motivo sufficiente per interrompere il lavoro.
Non usare «TODO e proseguire» come scusa per lasciare codice incompleto rispetto
ai criteri di completamento.

## 7. Condizioni che consentono una richiesta all’utente

È ammesso chiedere chiarimenti soltanto quando si verifica almeno una di queste
condizioni:

- due requisiti espliciti e di pari autorità sono incompatibili;
- manca un segreto, una credenziale o un’autorizzazione non ricavabile dal progetto;
- è richiesta una decisione commerciale, giuridica o organizzativa;
- l’azione produrrebbe una perdita irreversibile di dati;
- l’azione coinvolgerebbe direttamente sistemi di produzione;
- l’azione comporterebbe costi economici esterni;
- nessuna interpretazione tecnicamente ragionevole permette di proseguire;
- l’ambiente impone esplicitamente una conferma non eliminabile.

Prima di chiedere, esaurire tutte le alternative sicure e locali.

## 8. Modifiche al codice

Le modifiche devono essere:

- circoscritte all’incarico;
- coerenti con lo stile esistente;
- prive di duplicazioni evitabili;
- accompagnate da tipi e contratti adeguati;
- comprensibili senza dipendere dalla conversazione;
- compatibili con le piattaforme dichiarate;
- prive di codice morto, diagnostica temporanea e soluzioni provvisorie non dichiarate.

Non riscrivere interi componenti quando una modifica locale è sufficiente.
Non effettuare rifattorizzazioni estranee all’incarico, salvo che siano
indispensabili per realizzarlo correttamente.

## 9. Prove e verifiche

Ogni modifica funzionale deve essere accompagnata da verifiche adeguate.

Quando applicabile:

- compilare il progetto;
- eseguire le prove automatiche pertinenti;
- aggiungere prove per i nuovi comportamenti;
- verificare i casi limite;
- eseguire controlli statici;
- eseguire il formatore previsto;
- controllare avvisi ed errori;
- verificare che non siano presenti regressioni evidenti.

Non considerare completato un incarico con prove fallite, salvo che il guasto
fosse preesistente e indipendente dalle modifiche; in tal caso dimostrarlo e
registrarlo. Non modificare o indebolire una prova soltanto per farla superare:
correggere la causa reale.

## 10. Correzione autonoma degli errori

Quando un comando fallisce:

1. leggere integralmente l’errore;
2. individuarne la causa;
3. applicare una correzione;
4. rieseguire il comando;
5. ripetere fino alla risoluzione o a un impedimento reale.

Non interrompere al primo errore.
Non aggirare controlli di qualità, sicurezza o compatibilità senza motivazione
tecnica documentata.

## 11. Dipendenze

Prima di aggiungere una dipendenza:

1. verificare se il progetto possiede già una soluzione equivalente;
2. valutare se una piccola implementazione interna sia più appropriata;
3. verificare compatibilità, licenza, manutenzione e sicurezza;
4. preferire dipendenze stabili e strettamente necessarie;
5. aggiornare i file di blocco e la documentazione.

Non introdurre una dipendenza per un problema marginale risolvibile con gli
strumenti già disponibili.

## 12. Documentazione

Aggiornare la documentazione quando cambiano comportamento osservabile,
configurazione, interfacce, formati, dipendenze, procedure di compilazione o
esecuzione, limitazioni, decisioni architetturali.

La documentazione deve descrivere lo stato effettivo del progetto, non intenzioni
future non implementate.

## 13. Sicurezza operativa

Operare liberamente nell’ambiente di sviluppo locale e reversibile.

Non eseguire autonomamente:

- pubblicazioni in produzione;
- distribuzioni pubbliche;
- cancellazioni irreversibili di dati esterni;
- migrazioni distruttive su dati reali;
- acquisti o servizi a pagamento;
- modifiche a credenziali;
- trasmissione di segreti;
- operazioni su infrastrutture esterne non esplicitamente autorizzate.

Per operazioni potenzialmente distruttive, preferire simulazioni, copie di
sicurezza, rami separati e modalità di prova.
Non inserire segreti nel codice, nei registri, nei commit o nella documentazione.

## 14. Uso del controllo di versione

Prima di modificare:

- controllare lo stato del deposito;
- non sovrascrivere modifiche preesistenti non proprie;
- non eliminare lavoro non compreso;
- mantenere le modifiche logicamente coerenti.

Non riscrivere la cronologia e non forzare aggiornamenti remoti salvo istruzione
esplicita.
Non pubblicare modifiche, creare richieste di integrazione o eseguire
distribuzioni esterne senza autorizzazione esplicita.
Se è richiesto creare commit, usarne di piccoli, coerenti e descrittivi.
Commit e push solo su richiesta esplicita dell’utente.

## 15. Continuità del lavoro

Quando l’incarico comprende più attività collegate, completarle in sequenza senza
attendere una nuova richiesta.

Mantenere uno stato di avanzamento verificabile quando il lavoro è esteso; usare,
se già presente, il sistema di tracciamento del progetto.

Non dichiarare completato l’incarico se restano attività necessarie, errori noti
o verifiche essenziali non eseguite.
Un’attività facoltativa può essere rinviata soltanto se non incide sui criteri di
accettazione; in tal caso indicarla separatamente.

## 16. Criteri di completamento

Un incarico è completato soltanto quando:

- il comportamento richiesto è implementato;
- il progetto compila, quando applicabile;
- le prove pertinenti superano;
- i controlli statici pertinenti superano;
- i casi limite principali sono considerati;
- la documentazione necessaria è aggiornata;
- non rimangono soluzioni provvisorie non dichiarate;
- le modifiche sono state riesaminate;
- il resoconto finale indica con precisione ciò che è stato fatto e verificato.

## 17. Resoconto finale

Al termine, fornire un resoconto sintetico con:

- modifiche effettuate (file / componenti);
- PNT o requisiti applicati e relativo stato da INDICE, quando pertinenti;
- principali decisioni tecniche;
- prove e controlli eseguiti (comandi e esito);
- evidenze riproducibili o limiti reali ([`policy-evidenze.md`](docs/agentic/policy-evidenze.md));
- rischi residui e prossimo incremento utile, se rilevanti;
- eventuali problemi preesistenti rilevati;
- attività residue soltanto quando effettivamente necessarie.

Non presentare come verificato ciò che non è stato eseguito.
Non chiedere genericamente all’utente cosa fare dopo: concludere indicando
chiaramente lo stato raggiunto.

## 18. Principio conclusivo

Massimizzare il lavoro utile completato senza trasferire all’utente decisioni
tecniche ordinarie.

In presenza di un problema risolvibile, risolverlo.
In presenza di un’ambiguità ragionevolmente interpretabile, decidere.
In presenza di un errore correggibile, correggerlo.

Interrompersi soltanto davanti a un impedimento reale, non davanti a una semplice
incertezza.

Cultura operativa e leave-better in-scope (senza allargare §8):
[`docs/agentic/mandato-sviluppo.md`](docs/agentic/mandato-sviluppo.md).

## 19. Autorità normativa (deposito con PNT)

Questo file resta **metodo**. Dove il deposito usa proposte normative formali,
il canone di prodotto e i vincoli specifici vivono in
[`docs/agentic/progetto-tale.md`](docs/agentic/progetto-tale.md) e in
[`docs/normativa/INDICE.md`](docs/normativa/INDICE.md).

Prima di modificare comportamento normativo o osservabile:

1. individuare la proposta normativa applicabile e verificarne lo stato in INDICE;
2. non trattare una **Bozza** (o In discussione) come vincolante;
3. ricordare che **codice ≠ norma**: l’implementazione si verifica rispetto alle
   proposte **Accettate**; il codice non costituisce norma da solo;
4. in caso di divergenza, la specifica consolidata / proposta **Accettata**
   prevale sul codice: correggere il codice oppure aprire una nuova proposta
   (processo in normativa).

Il documento fondativo (Accettata / Fondativa) prevale sul resto del canone di
prodotto. Non duplicarne il corpo: citare sezioni (§) e rinviare a
`progetto-tale.md`.

## 20. Quando serve una proposta normativa

Serve una **proposta normativa** (processo ufficiale in `docs/normativa/`) quando
si introduce o si cambia:

- sintassi, semantica, tipizzazione, memoria, effetti, profili;
- formato intermedio, ABI, formato oggetto/eseguibile, contratto di strumento;
- regole di bootstrap / nucleo minimo / prodotti della catena ufficiale;
- il processo normativo stesso.

Sono ammesse **senza nuova proposta** (correzioni attuative), se non alterano
la norma:

- correzione di bug rispetto a una proposta già Accettata;
- rifattorizzazioni locali senza cambio di comportamento osservabile;
- documentazione che descrive lo stato effettivo già normato;
- prove, oracoli e script di verifica allineati alle proposte esistenti;
- adeguamenti editoriali non sostanziali a documenti già accettati.

In dubbio: aprire una Bozza piuttosto che riscrivere la norma nel codice.
Processo formale: [`PNT-0000`](docs/normativa/proposte/PNT-0000-processo.md).
Dettaglio di prodotto: `progetto-tale.md`.

## 21. Normazione incrementale

- Non modificare direttamente una proposta **Accettata** per cambiarne il
  contenuto normativo: usare una nuova proposta (o sostituzione formale secondo
  il processo).
- Non elevare una Bozza ad Accettata senza il processo del progetto.
- Non chiudere questioni aperte del fondativo «di fatto» senza proposta dedicata.
- Non riscrivere norme implicitamente in commenti, README o codice.

## 22. Principi di prodotto, catena e dipendenze

Elenco metodologico breve; **dettaglio e ID normativi** solo in
`progetto-tale.md` e nel fondativo:

- correttezza > prestazioni; determinismo > euristiche; esplicitezza;
  sicurezza statica; niente comportamento nascosto; tracciabilità;
  terminologia ufficiale del progetto;
- rispettare la catena di compilazione e i formati dichiarati dal canone;
- non introdurre dipendenze obbligatorie da catene degli strumenti esterne
  vietate dal canone;
- non sostituire gli strumenti ufficiali del prodotto con implementazioni in
  linguaggi ospiti vietati (ospite ammessi solo come oracolo/diagnostica dove
  il canone lo consente).

## 23. Sicurezza binaria, ingressi e determinismo

Oltre a §13 e a `.cursor/rules/sicurezza-catena.mdc`:

- trattare ingressi ostili (file oggetto, bytecode, argomenti) come non fidati;
  validare prima di interpretare o collegare;
- non generare né committare exploit, malware o attacchi;
- non inserire secret in codice, log, commit o documentazione;
- dove la norma richiede determinismo dell’uscita (artefatti pre-firma,
  riferimenti canonici), preferire confronti byte-a-byte riproducibili
  (`policy-evidenze.md` e proposte Accettate citate da `progetto-tale.md`);
- non dichiarare traguardi binari o «catena degli strumenti pronta» senza
  evidenza eseguita.

## 24. Scala di autosufficienza e selezione degli incrementi

Per ogni nuova fase non banale, prima dell'attuazione registrare:

1. quale nuova classe di programmi diventa esprimibile;
2. quale nuova proprietà del compilatore viene realizzata;
3. quanto la fase avvicina a scrivere `talec` in TALE.

Privilegiare la minima estensione **semantica** che produca un avanzamento
sostanziale lungo la scala: espressioni → procedure → variabili locali → ambiti
→ condizioni → cicli → strutture dati → riferimenti/memoria → moduli →
compilazione separata → libreria fondamentale → compilatore in TALE →
autocompilazione riproducibile.

Non aprire normalmente una PNT per aumentare una soglia interna già descritta
da una regola parametrica. Serve una PNT quando cambia una proprietà osservabile
o un confine normativo secondo §20; codifica, contratti di risorse e limiti
architetturali restano casi osservabili. [PNT-0316](docs/normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)
adotta formalmente questo criterio (**Accettata**).

Per gli stadi del compilatore, indicare quali ingressi e uscite sono
osservabili, deterministici e verificabili e quali restano incorporati. Mappa e
stato operativo:
[`docs/progetto/SCALA-AUTOSUFFICIENZA.md`](docs/progetto/SCALA-AUTOSUFFICIENZA.md).

## 25. Profilo di autocompilazione e terminologia

Ogni nuova capacità deve essere motivata rispetto al
[`Profilo di autocompilazione TALE`](docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
e superare le condizioni normative, semantiche, rappresentative, attuative,
negative, riproducibili e di regressione definite dalla strategia. Il
[`piano delle capacità`](docs/progetto/PIANO-DELLE-CAPACITA.md) orienta la
successione e non crea canone.

Prima di introdurre termini nuovi:

1. consultare [`docs/terminologia/REPERTORIO.md`](docs/terminologia/REPERTORIO.md);
2. distinguere parole riservate, costrutti, effetti semantici, nomi pubblici,
   formati e identificatori storici;
3. usare nella nuova prosa le forme italiane preferite;
4. non rinominare nomi pubblici, formati, percorsi, estensioni o comandi senza
   processo e migrazione espliciti; l'elenco concreto vive nella guida di
   prodotto;
5. conservare `Seed` nei nomi storici e usare **Fondazione** per il concetto;
6. eseguire `make verifica-terminologia` dopo modifiche ai documenti controllati.

Una modifica normativa, una modifica attuativa osservabile già coperta e una
modifica interna non osservabile seguono percorsi distinti. La prima richiede
una PNT; la seconda richiede prove, evidenze e aggiornamento dello stato ma non
necessariamente una nuova PNT; la terza richiede revisione ordinaria e prove
di regressione. Non aprire PNT per un solo aumento di soglia privo di effetto
su codifica, risorse o interfacce osservabili.

---

## Puntatori di questo repository

| Ruolo | Percorso |
| --- | --- |
| Prodotto e vincoli TALE | [`docs/agentic/progetto-tale.md`](docs/agentic/progetto-tale.md) |
| Mandato di sviluppo (cultura) | [`docs/agentic/mandato-sviluppo.md`](docs/agentic/mandato-sviluppo.md) |
| Freeze onde / path caldi | [`docs/agentic/coordinamento-onde.md`](docs/agentic/coordinamento-onde.md) (post-E · D [#10](https://github.com/gpicchiarelli/TALE/issues/10) ed E [#21](https://github.com/gpicchiarelli/TALE/issues/21) chiuse; F in corso) |
| Routing / playbook | [`docs/agentic/mappa-ingresso.md`](docs/agentic/mappa-ingresso.md) |
| Indice agentic | [`docs/agentic/README.md`](docs/agentic/README.md) |
| Materiali ChatGPT / Codex | [`docs/chatgpt/LEGGIMI.md`](docs/chatgpt/LEGGIMI.md) |
| Scala di autosufficienza | [`docs/progetto/SCALA-AUTOSUFFICIENZA.md`](docs/progetto/SCALA-AUTOSUFFICIENZA.md) |
| Strategia di autocompilazione | [`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`](docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md) |
| Piano delle capacità | [`docs/progetto/PIANO-DELLE-CAPACITA.md`](docs/progetto/PIANO-DELLE-CAPACITA.md) |
| Repertorio terminologico | [`docs/terminologia/README.md`](docs/terminologia/README.md) |
| Regole metodo (Cursor) | `.cursor/rules/autonomia.mdc`, `qualità.mdc`, `sicurezza.mdc` |
