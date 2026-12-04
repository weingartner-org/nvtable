# NVTable

Tabellen gut verstehen, mit Sprache **und** Braillezeile, in Web, Word und Excel.

## Die Idee in einem Satz

Auf der Braillezeile ist der Platz knapp, in der Sprache die Zeit. Darum stellt man für beide **getrennt** ein, ob Überschriften und Position erscheinen sollen: **aus**, **bei Wechsel** oder **immer**.

## Die Tasten

| Taste | Was passiert |
|---|---|
| NVDA+Alt+B | Braille-Ansicht umschalten: **Zelle → Reihe → Spalte** |
| NVDA+Alt+Umschalt+B | Überschriften auf der Braillezeile: bei Wechsel → immer → aus |
| NVDA+Alt+W | **Wo bin ich?** Alle Überschriften, Position und Inhalt (Excel auch die Formel). Zweimal drücken: zum Nachlesen in einem Fenster. |
| NVDA+Alt+F | Excel: Formel der Zelle sagen. Zweimal: zum Nachlesen. |

Alle Tasten lassen sich unter NVDA-Menü → Einstellungen → Tastenbefehle → NVTable ändern.

Die Tasten zum Bewegen bleiben die gewohnten von NVDA:

- Strg+Alt+Pfeile im Web und in Word
- Pfeiltasten in Excel

## Was auf der Braillezeile steht

Beispiel: Notentabelle, Zelle „Ben“ / „Mathe“ mit dem Wert 4.

| Ansicht | Braillezeile | So liest man es |
|---|---|---|
| Zelle, Überschriften immer | `z3s2 Ben Mathe: 4` | Zeile 3, Spalte 2, Reihentitel Ben, Spaltentitel Mathe, Inhalt 4 |
| Zelle, bei Wechsel – nach unten gegangen | `Ben: 4` | Nur der neue Reihentitel; die Spalte ist gleich geblieben |
| Reihe | `Ben: 4 \| 2 \| 2` | Vorne der Reihentitel, dann alle Werte der Reihe. Der Cursor (Punkte 7 und 8) steht am Anfang der aktuellen Zelle. |
| Spalte | `Mathe: 2 \| 4 \| 1` | Vorne der Spaltentitel, dann alle Werte der Spalte |
| Excel mit Formel | `E3 Ben Summe: 8 =SUMME(B3:D3)` | Die Formel steht hinter dem Ergebnis |

- Der Doppelpunkt trennt die Titel vom Inhalt.
- Zwischen den Zellen steht ein senkrechter Strich mit Abstand davor und danach. Das lässt sich ändern.

**Routing-Tasten:** In der Reihen- oder Spaltenansicht springt die Routing-Taste über einem Wert direkt in diese Zelle.

## Profile – damit man nicht alles einzeln stellen muss

NVDA-Menü → Einstellungen → Einstellungen → Kategorie **NVTable**.

| Profil | Sprache | Braillezeile |
|---|---|---|
| **Lernen** (Vorgabe) | Titel bei Wechsel, Position bei Wechsel | Titel **immer**, Position immer |
| **Flüssig** | Titel bei Wechsel, Position nur ohne Titel | Titel **bei Wechsel**, Position nur ohne Titel |
| **Eigene Einstellung** | Reihentitel, Spaltentitel und Koordinate je einzeln | ebenso |

Weitere Punkte auf der Seite:

- Excel: Formel auf der Braillezeile zeigen
- Trennzeichen zwischen Zellen (senkrechter Strich, Punkte 4-5-6, Leerzeichen)
- Überschriften erraten, wenn keine markiert sind

Die Taste NVDA+Alt+Umschalt+B stellt automatisch auf „Eigene Einstellung“ um.

## Woher NVTable die Überschriften kennt

| Wo | Sicher | Erraten |
|---|---|---|
| Web | echte Kopfzellen der Seite | Tabellen ohne Kopfzellen: erste Reihe/Spalte, wenn dort nur Text steht und im Rest Zahlen |
| Word | Kopfzeile, mit NVDA+Umschalt+C/R festgelegte Titel (in neueren Word-Dokumenten im Test nicht angekommen) | wie Web |
| Excel | mit NVDA+Umschalt+C/R festgelegte Titel, **echte Excel-Tabelle** (Einfügen → Tabelle), **fixierte Reihe/Spalte** | erste Reihe/Spalte des Datenbereichs, wenn dort nur Text steht und im Rest Zahlen |

In Excel kommen auch die erkannten Überschriften in der **Sprache** an. Im Web und in Word gelten erratene Überschriften nur für die Braillezeile und „Wo bin ich?“.

## Problem melden

NVDA-Menü → Werkzeuge → **NVTable: Problem melden**. Beschreiben, was passiert ist, und auf **Senden** drücken. Wer möchte, gibt eine E-Mail für Rückfragen an. Mitgeschickt werden die Versionen von Add-on, NVDA und Windows, Sprache, Braillezeile und Sprachausgabe. Fehler aus dem NVDA-Protokoll gehen nur mit, wenn man es ankreuzt. Eine eigene Taste lässt sich unter Tastenbefehle → NVTable zuweisen.

## Sprachen

NVTable spricht Deutsch, Englisch, Spanisch, Französisch und Italienisch und richtet sich nach der Sprache, die in NVDA eingestellt ist. Bei allen anderen Sprachen ist es Englisch.

## Bekannte Grenzen (Version 1.1)

- Excel nur mit der normalen NVDA-Excel-Unterstützung. Die Option „UIA für Excel verwenden“ muss aus sein (so ist es ab Werk).
- Lange Reihen/Spalten: höchstens 50 Zellen in der Ansicht.
- Zusammengeführte Zellen und verschachtelte Tabellen sind noch nicht ausgiebig getestet.
- Direkt nach einer Meldung (z. B. „Reihenansicht“) löscht die erste Routing-Taste nur die Meldung. Das ist normales NVDA-Verhalten.
