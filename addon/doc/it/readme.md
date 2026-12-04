# NVTable

Capire bene le tabelle, con la voce **e** il display Braille, nel Web, in Word e in Excel.

## L'idea in una frase

Sul display Braille manca lo spazio, nella voce manca il tempo. Per questo si decide **separatamente** per ciascuno se compaiono le intestazioni e la posizione: **disattivato**, **al cambio** o **sempre**.

## I tasti

| Tasto | Cosa succede |
|---|---|
| NVDA+Alt+B | Cambia la vista Braille: **cella → riga → colonna** |
| NVDA+Alt+Maiusc+B | Intestazioni sul display Braille: al cambio → sempre → disattivato |
| NVDA+Alt+W | **Dove sono?** Tutte le intestazioni, posizione e contenuto (in Excel anche la formula). Due volte: leggere in una finestra. |
| NVDA+Alt+F | Excel: leggi la formula della cella. Due volte: leggerla in una finestra. |

Tutti i tasti si possono cambiare in menu NVDA → Preferenze → Gesti e tasti di immissione → NVTable.

Per spostarsi si usano i soliti tasti di NVDA:

- Ctrl+Alt+frecce nel Web e in Word
- Frecce in Excel

## Cosa mostra il display Braille

Esempio: tabella dei voti, cella «Ben» / «Mate» con il valore 4.

| Vista | Display Braille | Come si legge |
|---|---|---|
| Cella, intestazioni sempre | `r3c2 Ben Mate: 4` | Riga 3, colonna 2, intestazione di riga Ben, di colonna Mate, contenuto 4 |
| Cella, al cambio, dopo essere scesi | `Ben: 4` | Solo la nuova intestazione di riga; la colonna è la stessa |
| Riga | `Ben: 4 \| 2 \| 2` | Prima l'intestazione di riga, poi tutti i valori. Il cursore (punti 7 e 8) è all'inizio della cella corrente. |
| Colonna | `Mate: 2 \| 4 \| 1` | Prima l'intestazione di colonna, poi tutti i valori |
| Excel con formula | `E3 Ben Totale: 8 =SOMMA(B3:D3)` | La formula segue il risultato |

- I due punti separano le intestazioni dal contenuto.
- Le celle sono separate da una barra verticale con uno spazio prima e dopo. Si può cambiare.

**Cursor routing:** nella vista riga o colonna, il tasto sopra un valore porta direttamente a quella cella.

## Profili

Menu NVDA → Preferenze → Impostazioni → categoria **NVTable**.

| Profilo | Voce | Display Braille |
|---|---|---|
| **Apprendimento** (predefinito) | Intestazioni al cambio, posizione al cambio | Intestazioni **sempre**, posizione sempre |
| **Scorrevole** | Intestazioni al cambio, posizione solo senza intestazioni | Intestazioni **al cambio**, posizione solo senza intestazioni |
| **Personalizzato** | Intestazione di riga, di colonna e coordinate una per una | lo stesso |

Altre opzioni in questa pagina:

- Excel: mostra la formula sul display Braille
- Separatore tra le celle (barra verticale, punti 4-5-6, spazi)
- Indovina le intestazioni quando non sono definite

NVDA+Alt+Maiusc+B passa automaticamente a «Personalizzato».

## Da dove NVTable prende le intestazioni

| Dove | Sicure | Presunte |
|---|---|---|
| Web | vere celle di intestazione della pagina | tabelle senza intestazioni: prima riga o colonna, se contiene solo testo e il resto numeri |
| Word | riga di intestazione, intestazioni fissate con NVDA+Maiusc+C/R (nelle prove non sono arrivate nei documenti Word recenti) | come nel Web |
| Excel | intestazioni fissate con NVDA+Maiusc+C/R, una **vera tabella di Excel** (Inserisci → Tabella), **riga o colonna bloccata** | prima riga o colonna dell'area dati, se contiene solo testo e il resto numeri |

In Excel le intestazioni riconosciute vengono anche **lette dalla voce**. Nel Web e in Word quelle presunte compaiono solo in Braille e in «Dove sono?».

## Segnala un problema

Menu NVDA → Strumenti → **NVTable: segnala un problema**. Descriva che cosa è successo e prema **Invia**. Può indicare un'e-mail per domande. Vengono inviati: versioni del componente, di NVDA e di Windows, lingua, display braille e sintetizzatore. Gli errori del registro di NVDA sono allegati solo se si spunta la casella. Si può assegnare un tasto in Gesti e tasti di immissione → NVTable.

## Lingue

NVTable è disponibile in italiano, tedesco, inglese, spagnolo e francese e segue la lingua impostata in NVDA. Con qualsiasi altra lingua si usa l'inglese.

## Limiti noti (versione 1.1)

- Excel solo con il supporto Excel standard di NVDA. L'opzione «Usa UIA per Excel» deve essere disattivata (impostazione predefinita).
- Righe o colonne lunghe: al massimo 50 celle nella vista.
- Celle unite e tabelle annidate non sono ancora state provate a fondo.
- Subito dopo un messaggio (per esempio «Vista riga»), il primo tasto di routing chiude solo il messaggio. È il normale comportamento di NVDA.
