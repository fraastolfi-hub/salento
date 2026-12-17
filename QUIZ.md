# Il quiz di Salento.it: domande, profili e regole

Specifica della logica "Quattro domande, un minuto" per chi sviluppa il portale. Il prototipo in `index.html` la implementa alla lettera: funzioni `valuta()` e `consiglio()` nello `<script>`. I profili delle 40 destinazioni stanno in `dati/marine.json` e finiscono nel prototipo con `python3 -I _generatore/quiz.py`, che aggiorna anche la tabella in fondo a questa pagina.

Principio che non si tocca: **il consiglio non si compra**. Il punteggio usa solo il profilo della destinazione e le risposte. Commissione, conversione e Strutture Top ordinano gli elenchi di strutture, mai le destinazioni.

## 1. Le quattro domande

| # | id | Domanda | Tipo | Opzioni (valore → etichetta) |
|---|---|---|---|---|
| 1 | `chi` | Con chi vieni? | una sola | `piccoli` Famiglia con bimbi piccoli (sotto i 6 anni) · `ragazzi` Famiglia con ragazzi · `coppia` In coppia · `amici` Con gli amici · `solo` Da solo, per staccare |
| | `cane` | interruttore "Viene anche il cane" | sì/no | |
| 2 | `quando` | Quando pensi di venire? | una sola | `apr` Aprile · `mag` Maggio · `giu` Giugno · `lug` Luglio · `ago` Agosto · `set` Settembre · `ott` Ottobre · `boh` Non lo so ancora · tendina "Altri periodi" con `nov` `dic` `gen` `feb` `mar` e le feste `natale` `capodanno` `pasqua` |
| 3 | `cosa` | Cosa non deve mancare? | fino a due | `bassa` Acqua bassa e sabbia · `tuffi` Scogli, tuffi e maschera · `quiete` Silenzio e poca gente · `sera` La sera si esce · `cucina` Mangiare bene · `risparmio` Spendere il giusto · `cultura` Paesi, barocco e cene fuori |
| 4 | `tratt` | E a tavola come ti organizzi? | una sola | `mp` Mezza pensione · `pc` Pensione completa · `bb` Solo colazione · `casa` Casa o appartamento · `any` Decido dopo |
| | `glutine`, `vegano` | interruttori | sì/no | non cambiano il punteggio: finiscono nella nota della richiesta |

La domanda 3 ha una settima opzione rispetto alla bozza precedente, `cultura`: serve a far emergere Lecce, Nardò, Galatina, la Grecia Salentina e i paesi dell'entroterra, che altrimenti non avrebbero mai un motivo per uscire.

## 2. Il profilo di una destinazione

Una riga per ognuna delle 40 pagine in `salento/` (l'`id` è la cartella della pagina).

| Campo | Valori | Cosa misura |
|---|---|---|
| `tipo` | `marina`, `paese`, `citta` | se si dorme sul mare o no |
| `costa` | `ionica`, `adriatica`, `punta`, `entroterra` | per i venti e per i riquadri "Due mari" |
| `spiaggia` | `sabbia`, `mista`, `scogli`, `nessuna` | com'è la riva sotto casa |
| `fondale` | `basso`, `medio`, `profondo`, nullo | quanto a lungo si tocca |
| `mare` | minuti d'auto | 0 per le marine; per paesi e città la distanza dalla spiaggia più vicina |
| `folla` | per `giu`, `lug`, `ago`, `set`: 1 tranquilla, 2 si riempie, 3 piena | quanta gente c'è nel mese |
| `sera` | 0-3 | quanto succede la sera, a piedi |
| `quiete` | 0-3 | silenzio, poca gente, niente musica |
| `tuffi` | 0-3 | scogli, acqua profonda, snorkeling |
| `cultura` | 0-3 | centro storico, chiese, cose da vedere |
| `prezzo` | 1 basso, 2 medio, 3 alto | lidi, case e ristoranti rispetto alle marine vicine |
| `cane` | sì/no | spiagge dove il cane entra, a pochi minuti |
| `piedi` | sì/no | spiaggia, cena e passeggiata senza macchina |
| `base` | sì/no | va bene come base per girare |
| `plus`, `contro`, `consiglio` | testi | il punto di forza, il rovescio della medaglia, il consiglio di chi ci vive |
| `vicine` | elenco di id | dove cercare le strutture se qui ne abbiamo poche |
| `alloggi` | `{hotel, case}` | contati da `dati/alloggi.json` (hotel, B&B, masserie, agriturismi e campeggi da una parte; ville, case, trulli e residence dall'altra) |

I valori di oggi sono dedotti dai testi delle pagine (Perfetta per, Non troppo adatta a, consiglio) e vanno verificati da chi conosce i posti. La regola dei venti è in `dati/marine.json` ed è da validare: tramontana e levante per lo Ionio, scirocco e maestrale per l'Adriatico.

## 3. Il punteggio

Ogni destinazione parte da 50. Le regole sotto aggiungono o tolgono punti; alcune portano anche un "perché per te" (mostrato se la regola dà punti) o un "contro". Tutto in `valuta(m, a)`, dove `m` è il profilo e `a` le risposte.

### 3.1 Esclusioni

Una destinazione esclusa non entra nella terna, a meno che ne restino meno di tre.

| Condizione | Perché |
|---|---|
| `chi = piccoli` e `fondale = profondo` | con un bimbo piccolo l'acqua alta da subito non si propone |
| `bassa` tra le scelte e `spiaggia` in (`scogli`, `nessuna`) | vuole la sabbia e qui non c'è |
| `tuffi` tra le scelte, `tuffi = 0` e `tipo ≠ marina` | vuole gli scogli e qui non c'è nemmeno il mare |

### 3.2 Dove sta il mare (solo se `mare > 0`)

Penalità = min(`mare`, 30) / 5 × k, con k = 2 se ha scelto `cultura`, 10 se ha scelto `piccoli`, `bassa` o `tuffi`, 6 altrimenti. Esempio: Lecce (25 minuti) perde 10 punti con `cultura`, 30 negli altri casi, 50 con i bimbi piccoli.
Contro sempre presente: "In spiaggia non ci arrivi a piedi: sono N minuti di macchina" (da 20 minuti in su: "Il mare è a N minuti di macchina, e ci vai ogni giorno").

### 3.3 Con chi

| Risposta | Regola | Perché per te |
|---|---|---|
| `piccoli` | `fondale = basso` **+30** · `medio` +5 | Acqua bassa per un bel pezzo: il piccolo tocca e tu non stai col cuore in gola. |
| | `spiaggia = sabbia` **+10** · `scogli` −10 | Spiaggia di sabbia: secchiello e paletta, mattina e pomeriggio. |
| | `piedi` +4 | |
| `ragazzi` | `tuffi ≥ 2` +10 | Scogli e tuffi: i ragazzi qui non si annoiano. |
| | `sera ≥ 2` +6 | La sera c'è un po' di vita anche per loro, e li lasci andare a piedi. |
| | spiaggia non scogli e non nessuna +4 | |
| `coppia` | +7 × `quiete` (perché se ≥ 2) | Posto tranquillo: la sera si sente il mare, non la musica. |
| | +3 × `tuffi` (perché se ≥ 2) | Calette e acqua profonda. Portate la maschera. |
| | +3 × `cultura` (perché se ≥ 2) | Un centro storico dove la sera si passeggia e si cena bene. |
| `amici` | +10 × `sera` (perché se ≥ 2) · `sera = 0` −15 | La sera succede qualcosa. A dormire si torna a piedi. |
| | `piedi` +6 | |
| `solo` | +8 × `quiete` (perché se ≥ 2) | Abbastanza silenzio da sentire i tuoi pensieri. |
| | +3 × `cultura` (perché se ≥ 2) | Chiese, palazzi e cortili da girare con calma, da soli si gira meglio. |
| `cane` | `cane` sì **+12** · no −6 | Spiagge dove il cane entra, a pochi minuti. |

### 3.4 Quando

Tre fasce di periodo.

- **Giugno, luglio, agosto, settembre** (la folla è misurata in `marine.json`): `f` = folla di quel mese. Penalità = (f − 1) × peso, con peso 10 se ha scelto `quiete`, `piccoli` o `coppia`, 5 altrimenti. `f = 1`: +8 e "A [mese] si respira: stessa acqua, metà della gente." · `f = 3` ad agosto: contro "Ad agosto qui ci sono tutti, e si vede. Se puoi, vieni a giugno o a settembre."
- **Aprile, maggio, ottobre** (spalla): `f = 1` per tutte, quindi nessuna penalità. +8 e "A [mese] si respira: spiagge mezze vuote e prezzi di bassa stagione." Per le marine, ad aprile il contro "il mare si guarda più che farci il bagno: l'acqua è ancora fredda e i lidi chiusi", a ottobre "i lidi stanno chiudendo: spiaggia libera e asciugamano tuo". `cultura ≥ 2`: +6 silenzioso.
- **Novembre–marzo, Natale, Capodanno, Pasqua** (tendina "Altri periodi"): niente conto della folla. Le marine perdono 12 (6 a Pasqua) con il contro "la marina è mezza chiusa: lidi e molti ristoranti riaprono a primavera" (a Pasqua: "i lidi non sono ancora aperti: il mare si guarda dalla scogliera"). `cultura ≥ 2`: +12 e un perché sul periodo (luminarie e presepi a Natale e Capodanno, i riti della Settimana Santa a Pasqua, "D'inverno il Salento vive nei paesi" negli altri mesi); `cultura = 1`: +4. Con `quiete` +4.

Con `boh`: niente penalità; per le marine con un mese tranquillo compare "Il mese giusto è [giugno o settembre]: stessa acqua, metà della gente, prezzi più bassi."

La striscia della folla nella scheda del risultato mostra sempre i quattro mesi misurati; con un periodo fuori da quei quattro nessun mese è evidenziato.

### 3.5 Cosa non deve mancare

| Scelta | Regola | Perché per te / contro |
|---|---|---|
| `bassa` | `fondale = basso` **+20** · `medio` −5 · `sabbia` +8 | Il fondale scende piano: entri in acqua senza scogli e tocchi a lungo. |
| `tuffi` | +9 × `tuffi` (perché se ≥ 2) · `tuffi = 0` −5 e contro | Acqua profonda e trasparente: maschera, boccaglio, e passa la mattina. / Scogli e tuffi qui non ce ne sono: per quelli ti sposti. |
| `quiete` | +9 × `quiete` (perché se ≥ 2) · `sera = 3` −12 | Poca gente e niente musica fino a tardi. |
| `sera` | +9 × `sera` (perché se ≥ 2) · `sera = 0` contro | La sera si esce: locali e passeggiata senza prendere la macchina. / La sera qui non c'è niente. Per uscire devi prendere la macchina. |
| `risparmio` | +8 × (3 − `prezzo`) (perché se prezzo 1) · `prezzo = 3` contro | Prezzi da cristiani. Lo stesso mare delle marine famose è a pochi minuti. / Qui si spende: lidi e case costano più che nelle marine vicine. |
| `cucina` | almeno 2 hotel +8 · `cultura ≥ 2` +4 | Qui ci sono strutture dove cucinano ancora loro, e si sente. / In centro si cena bene, e la sera si sceglie tra più posti. |
| `cultura` | +10 × `cultura` (perché se ≥ 2) · `cultura = 0` −8 · paese o città con `base` +6 | Chiese, palazzi e centro storico: il giorno senza mare qui non pesa. / Base comoda: le coste le raggiungi in macchina, e torni in un posto vero. |

### 3.6 Trattamento

`n` = alloggi adatti: per `casa` le case, per `any` tutti, per gli altri gli hotel. Con un trattamento scelto: `n > 0` +4, altrimenti −6 e contro ("Case in affitto qui ne abbiamo poche" oppure "Hotel con questo trattamento qui ne abbiamo pochi: guarda le marine vicine"). In ogni caso + min(3, n): è un pareggio, non una spinta. Senza glutine e vegano non toccano il punteggio.

### 3.7 Chiusura del profilo

Il `contro` della destinazione entra sempre nell'elenco dei contro. I "perché per te" sono ordinati per peso, senza doppioni sullo stesso tema (`fondale`, `sabbia`, `sera`, `quiete`, `tuffi`, `cultura`, `cane`, `prezzo`, `cucina`, `mese`, `base`); il primo è sempre il `plus` della destinazione. Si mostrano i primi tre perché e i primi due contro.

## 4. La terna e l'affinità

1. Si valutano tutte le destinazioni; si tolgono le escluse (se ne restano almeno tre).
2. Si ordina per punteggio decrescente; le prime tre sono la terna.
3. Affinità: la prima vale 96%; le altre scendono in proporzione alla distanza dalla prima sul campo dei punteggi, mai sotto 55%, e ogni posizione sta almeno 2 punti sotto la precedente. È un numero di lettura, non una probabilità.

## 5. Cosa vede chi risponde

- Titolo: "Ti mandiamo a [nome]." con il riepilogo delle risposte.
- Scheda della prima: costa, tipo (per paesi e città: "paese, mare a N min"), comune, affinità, due "perché per te", il primo contro, il consiglio di chi ci vive, la folla dei quattro mesi con il mese scelto evidenziato, il vento (per l'entroterra: "scegli la costa in base al vento").
- Le altre due chiuse in una riga ("Oppure: ..."); cliccandole si apre la loro scheda. Evento `quiz_marina_select`.
- Sotto, "Dove dormire a [nome]": le strutture della destinazione filtrate per trattamento, bimbi e cane, ordinate per priorità commerciale (Top, poi conversione). Se ne restano meno di due, si aggiungono quelle delle `vicine` nell'ordine indicato, poi quelle della stessa costa, fino a quattro.
- Pulsante "Chiedi alle N strutture adatte a te" verso `salento/[id]/?richiesta=1`, dove N è il numero delle strutture dell'elenco filtrato (trattamento, bimbi piccoli, cane, con la riserva delle vicine); sotto, i primi quattro nomi. Con una sola: "Chiedi a [nome]". Con zero: "Chiedi alle strutture di [nome] e dintorni" e la richiesta va a tutte.
- Il click salva in `sessionStorage.richiesta` persone, nota, i filtri (`trattamento`, `chi`, `cane`, `periodo`) e l'elenco dei destinatari (id, nome, marina). La pagina destinazione apre il modulo di zona con i destinatari spuntabili uno per uno ("La richiesta va a N strutture"), il pulsante "Invia a N strutture", i filtri in campi nascosti `quiz_*` e, con il trattamento `casa`, la scelta "Case vacanza e ville" già fatta. Zero spunte: errore e il pulsante "Allarga a tutte le strutture di [nome] e dintorni", che toglie il filtro. Il backend deve inviare solo ai `destinatari` ricevuti; senza il campo, a tutte le partner della zona.

## 6. Eventi

`quiz_step` (a ogni domanda, con la risposta), `quiz_complete` (tutte le risposte e i tre id della terna), `quiz_marina_select`, `quiz_richiesta`, `struttura_click`. Tutti nel `dataLayer`, con il campo `headline` della visita.

## 7. Come si prova

`python3 -I _generatore/quiz.py` ricopia i profili nel prototipo. Una simulazione su tutte le 7.000 combinazioni di risposte serve a controllare che nessuna destinazione vinca troppo e che le destinazioni con una ragione d'essere escano almeno come alternativa; oggi vincono più spesso Gallipoli, Torre San Giovanni, Lido Marini, Nardò e Marina Serra, e non escono mai per prime Ugento, Alliste, Tuglie, Vernole, Cutrofiano, Porto Cesareo, Torre Lapillo, Punta Prosciutto, Torre Rinalda e Torre dell'Orso. Pescoluse esce di rado per prima perché le marine accanto hanno lo stesso mare e meno gente: è voluto, e il consiglio lo dice.

## 8. Da verificare prima del lancio

- Ogni valore numerico dei profili, con chi conosce i posti.
- La regola dei venti.
- I tre testi per destinazione (plus, contro, consiglio): oggi vengono dalle pagine riscritte, non da un sopralluogo.
- Il conteggio degli alloggi: viene dall'elenco di salento.it, con tipo e luogo dedotti dal testo delle schede.

## 9. I profili

<!-- profili:inizio (generato da _generatore/quiz.py) -->
| Destinazione | Tipo | Costa | Spiaggia | Fondale | Mare (min) | Folla giu·lug·ago·set | Sera | Quiete | Tuffi | Cultura | Prezzo | Cane | A piedi | Base | Hotel + case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Pescoluse](salento/maldive-del-salento/) | marina | ionica | sabbia | basso | 0 | 1 · 3 · 3 · 1 | 1 | 1 | 0 | 0 | 2 | no | no | sì | 6 + 16 |
| [Torre Vado](salento/torre-vado/) | marina | ionica | mista | basso | 0 | 2 · 2 · 3 · 1 | 2 | 1 | 1 | 0 | 2 | no | sì | sì | 2 + 16 |
| [Torre Pali](salento/torre-pali/) | marina | ionica | sabbia | basso | 0 | 1 · 2 · 3 · 1 | 1 | 2 | 1 | 0 | 2 | no | sì | no | 3 + 9 |
| [Lido Marini](salento/lido-marini/) | marina | ionica | sabbia | basso | 0 | 1 · 2 · 3 · 1 | 0 | 2 | 1 | 0 | 1 | sì | no | no | 7 + 13 |
| [Torre Mozza](salento/torre-mozza/) | marina | ionica | sabbia | basso | 0 | 1 · 2 · 3 · 1 | 1 | 2 | 0 | 0 | 2 | sì | no | no | 6 + 5 |
| [Torre San Giovanni](salento/torre-san-giovanni/) | marina | ionica | sabbia | basso | 0 | 2 · 3 · 3 · 1 | 2 | 0 | 1 | 0 | 1 | sì | sì | sì | 14 + 35 |
| [Ugento](salento/ugento/) | paese | ionica | nessuna | - | 10 | 1 · 2 · 2 · 1 | 1 | 2 | 0 | 2 | 1 | no | sì | sì | 7 + 2 |
| [Gallipoli](salento/gallipoli/) | marina | ionica | sabbia | basso | 0 | 2 · 3 · 3 · 2 | 3 | 0 | 1 | 2 | 2 | no | sì | sì | 59 + 68 |
| [Marina di Mancaversa](salento/marina-di-mancaversa/) | marina | ionica | mista | basso | 0 | 1 · 2 · 3 · 1 | 1 | 2 | 2 | 0 | 1 | no | no | no | 1 + 16 |
| [Torre Suda](salento/torre-suda/) | marina | ionica | scogli | basso | 0 | 1 · 2 · 2 · 1 | 1 | 2 | 2 | 0 | 1 | sì | sì | no | 2 + 20 |
| [Racale](salento/racale/) | paese | ionica | nessuna | - | 10 | 1 · 1 · 2 · 1 | 1 | 2 | 0 | 2 | 1 | no | sì | sì | 1 + 1 |
| [Marina di Alliste](salento/marina-di-alliste/) | marina | ionica | scogli | basso | 0 | 1 · 2 · 2 · 1 | 0 | 2 | 2 | 0 | 1 | no | no | no | 1 + 1 |
| [Alliste](salento/alliste/) | paese | ionica | nessuna | - | 5 | 1 · 1 · 2 · 1 | 0 | 2 | 0 | 1 | 1 | no | sì | sì | 1 + 1 |
| [Sannicola](salento/sannicola/) | paese | ionica | nessuna | - | 10 | 1 · 1 · 1 · 1 | 0 | 3 | 0 | 1 | 1 | sì | no | sì | 0 + 0 |
| [Tuglie](salento/tuglie/) | paese | entroterra | nessuna | - | 15 | 1 · 1 · 1 · 1 | 0 | 3 | 0 | 2 | 1 | no | sì | no | 0 + 0 |
| [Nardò](salento/nardo/) | citta | ionica | nessuna | - | 12 | 1 · 2 · 2 · 1 | 1 | 2 | 2 | 3 | 1 | sì | sì | sì | 11 + 14 |
| [Porto Cesareo](salento/porto-cesareo/) | marina | ionica | sabbia | basso | 0 | 2 · 3 · 3 · 2 | 2 | 0 | 1 | 0 | 3 | sì | sì | sì | 34 + 52 |
| [Torre Lapillo](salento/torre-lapillo/) | marina | ionica | sabbia | basso | 0 | 2 · 3 · 3 · 1 | 1 | 1 | 1 | 0 | 2 | no | sì | no | 10 + 23 |
| [Punta Prosciutto](salento/punta-prosciutto/) | marina | ionica | sabbia | basso | 0 | 2 · 3 · 3 · 1 | 0 | 2 | 1 | 0 | 2 | sì | no | no | 3 + 15 |
| [Lecce](salento/lecce/) | citta | entroterra | nessuna | - | 25 | 2 · 2 · 2 · 2 | 2 | 1 | 0 | 3 | 2 | sì | sì | sì | 37 + 24 |
| [Vernole](salento/vernole/) | paese | entroterra | nessuna | - | 15 | 1 · 1 · 1 · 1 | 0 | 3 | 0 | 2 | 1 | no | sì | sì | 1 + 0 |
| [Torre Rinalda](salento/torre-rinalda/) | marina | adriatica | sabbia | basso | 0 | 1 · 2 · 3 · 1 | 0 | 2 | 0 | 0 | 2 | sì | no | no | 0 + 1 |
| [Frigole](salento/frigole/) | marina | adriatica | sabbia | basso | 0 | 1 · 2 · 2 · 1 | 0 | 3 | 0 | 0 | 1 | no | no | no | 0 + 3 |
| [San Foca](salento/san-foca/) | marina | adriatica | mista | medio | 0 | 2 · 2 · 3 · 1 | 1 | 2 | 2 | 0 | 2 | no | sì | no | 5 + 26 |
| [Torre dell'Orso](salento/torre-dellorso/) | marina | adriatica | sabbia | basso | 0 | 2 · 3 · 3 · 1 | 2 | 0 | 1 | 0 | 2 | no | sì | no | 9 + 31 |
| [Torre Sant'Andrea](salento/santandrea/) | marina | adriatica | scogli | profondo | 0 | 2 · 3 · 3 · 1 | 2 | 1 | 3 | 0 | 2 | no | sì | no | 2 + 1 |
| [Otranto](salento/otranto/) | marina | adriatica | mista | medio | 5 | 2 · 3 · 3 · 2 | 2 | 1 | 2 | 3 | 3 | sì | sì | sì | 67 + 54 |
| [Santa Cesarea Terme](salento/santa-cesarea-terme/) | marina | adriatica | scogli | profondo | 0 | 1 · 2 · 3 · 1 | 1 | 2 | 2 | 2 | 2 | sì | sì | no | 9 + 13 |
| [Castro Marina](salento/castro-marina/) | marina | adriatica | scogli | profondo | 0 | 1 · 2 · 3 · 1 | 2 | 1 | 3 | 1 | 2 | no | sì | no | 6 + 4 |
| [Marina di Marittima](salento/marina-di-marittima/) | marina | adriatica | scogli | profondo | 0 | 1 · 2 · 2 · 1 | 0 | 3 | 3 | 0 | 2 | no | no | no | 0 + 2 |
| [Poggiardo](salento/poggiardo/) | paese | entroterra | nessuna | - | 15 | 1 · 1 · 1 · 1 | 0 | 3 | 0 | 2 | 1 | sì | sì | no | 0 + 0 |
| [Tricase](salento/tricase/) | paese | adriatica | scogli | profondo | 8 | 1 · 2 · 2 · 1 | 1 | 3 | 3 | 2 | 1 | no | no | sì | 0 + 7 |
| [Marina Serra](salento/marina-serra/) | marina | adriatica | scogli | profondo | 0 | 1 · 2 · 2 · 1 | 0 | 3 | 3 | 0 | 2 | sì | no | no | 1 + 1 |
| [Santa Maria di Leuca](salento/santa-maria-di-leuca/) | marina | punta | scogli | profondo | 0 | 1 · 2 · 3 · 1 | 2 | 1 | 3 | 2 | 2 | no | sì | sì | 16 + 42 |
| [Patù](salento/patu/) | paese | punta | nessuna | - | 8 | 1 · 1 · 1 · 1 | 0 | 3 | 1 | 2 | 1 | no | sì | sì | 1 + 11 |
| [Morciano di Leuca](salento/morciano-di-leuca/) | paese | ionica | nessuna | - | 5 | 1 · 1 · 2 · 1 | 0 | 3 | 0 | 1 | 1 | sì | sì | sì | 1 + 2 |
| [Salve](salento/salve/) | paese | ionica | nessuna | - | 8 | 1 · 1 · 2 · 1 | 0 | 3 | 0 | 2 | 1 | sì | sì | sì | 1 + 1 |
| [Galatina](salento/galatina/) | citta | entroterra | nessuna | - | 25 | 1 · 1 · 1 · 1 | 1 | 2 | 0 | 3 | 1 | sì | sì | sì | 3 + 2 |
| [Cutrofiano](salento/cutrofiano/) | paese | entroterra | nessuna | - | 25 | 1 · 1 · 1 · 1 | 0 | 3 | 0 | 2 | 1 | no | sì | no | 1 + 0 |
| [Grecia Salentina](salento/grecia-salentina/) | paese | entroterra | nessuna | - | 25 | 1 · 1 · 1 · 1 | 1 | 3 | 0 | 3 | 1 | no | no | sì | 2 + 0 |

Per ogni destinazione i tre testi (il punto di forza, il contro, il consiglio di chi ci vive) sono in `dati/marine.json`.
<!-- profili:fine -->
