# Copyright (C) 2026 Johannes Weingartner
# SPDX-License-Identifier: GPL-2.0-or-later
# NVTable: Erkennen, ob eine Tabelle Überschriften hat, wenn keine markiert sind.
# Regel: Eine Reihe bzw. Spalte gilt als Überschrift, wenn sie nur Text enthält
# und im übrigen Bereich Zahlen stehen. Erratene Titel werden wie festgelegte angezeigt.

import re

from logHandler import log

_ZAHL = re.compile(r"[-+]?[\d.,' ]*\d[\d.,' ]*%?[€$]?")
GRENZE = 50  # mehr Zellen pro Reihe/Spalte werden zum Raten nicht gelesen


def istZahl(text):
	return bool(text) and bool(_ZAHL.fullmatch(text.strip()))


def bewerte(ersteReihe, ersteSpalte, rest):
	"""Gibt (hatSpaltentitel, hatReihentitel) zurück.
	ersteReihe/ersteSpalte: Texte ohne die Eckzelle; rest: Texte aller übrigen Zellen (Stichprobe)."""
	zahlenImRest = sum(1 for t in rest if istZahl(t))
	if not rest or zahlenImRest == 0:
		return False, False
	return _istKopf(ersteReihe), _istKopf(ersteSpalte)


def _istKopf(texte):
	# Leere Felder am Ende zählen nicht: Neben der Tabelle steht oft eine Summe ohne eigene Überschrift.
	ende = len(texte)
	while ende and not texte[ende - 1]:
		ende -= 1
	return ende >= 1 and all(t and not istZahl(t) for t in texte[:ende])


class DokumentRaten:
	"""Raten für Web und Word über NVDAs Tabellennavigation. Ergebnis wird je Tabelle gemerkt."""

	def __init__(self):
		self._merker = {}

	def vergessen(self):
		self._merker = {}

	def titel(self, dok, info, tabelle, zeile, spalte, zeilen, spalten):
		"""(Reihentitel, Spaltentitel) als erratene Texte oder (None, None)."""
		if not zeilen or not spalten or zeilen < 2 or spalten < 2:
			return None, None
		schluessel = (id(dok), tabelle)
		if schluessel not in self._merker:
			self._merker[schluessel] = self._untersuche(dok, info, tabelle, zeilen, spalten)
		ergebnis = self._merker[schluessel]
		if not ergebnis:
			return None, None
		hatSpaltentitel, hatReihentitel, kopfReihe, kopfSpalte = ergebnis
		# In der Kopfreihe gibt es keinen Reihentitel, in der Kopfspalte keinen Spaltentitel.
		reihenTitel = kopfSpalte.get(zeile) if hatReihentitel and spalte > 1 and not (hatSpaltentitel and zeile == 1) else None
		spaltenTitel = kopfReihe.get(spalte) if hatSpaltentitel and zeile > 1 and not (hatReihentitel and spalte == 1) else None
		return reihenTitel, spaltenTitel

	def _text(self, dok, tabelle, info, z, s):
		try:
			return dok._getTableCellAt(tabelle, info, z, s).text.strip()
		except LookupError:
			return ""

	def _untersuche(self, dok, info, tabelle, zeilen, spalten):
		try:
			zeilen = min(zeilen, GRENZE)
			spalten = min(spalten, GRENZE)
			kopfReihe = {s: self._text(dok, tabelle, info, 1, s) for s in range(1, spalten + 1)}
			kopfSpalte = {z: self._text(dok, tabelle, info, z, 1) for z in range(1, zeilen + 1)}
			rest = [self._text(dok, tabelle, info, z, s) for z in range(2, min(zeilen, 6) + 1) for s in range(2, min(spalten, 6) + 1)]
			hatSpaltentitel, hatReihentitel = bewerte(
				[kopfReihe[s] for s in range(2, spalten + 1)],
				[kopfSpalte[z] for z in range(2, zeilen + 1)],
				rest,
			)
			return hatSpaltentitel, hatReihentitel, kopfReihe, kopfSpalte
		except Exception:
			log.debugWarning("nvTable: Raten im Dokument fehlgeschlagen", exc_info=True)
			return None


def excelTitel(zelle, raten):
	"""Überschriften für eine Excel-Zelle (COM-Range), wenn NVDA keine kennt.
	Gibt (Reihentitel, Spaltentitel) zurück. Quellen: Excel-Tabelle, fixierte Bereiche, Raten."""
	blatt = zelle.Worksheet
	zeile, spalte = zelle.Row, zelle.Column
	# 1. Echte Excel-Tabelle (Einfügen > Tabelle): Kopfzeile ist sicher.
	try:
		liste = zelle.ListObject
	except Exception:
		liste = None
	if liste is not None:
		try:
			kopf = liste.HeaderRowRange
			if kopf is not None and zeile > kopf.Row:
				return None, blatt.Cells(kopf.Row, spalte).Text.strip() or None
		except Exception:
			pass
	# 2. Fixierte Reihen/Spalten (Ansicht > Fenster fixieren): starker Hinweis.
	try:
		fenster = zelle.Application.ActiveWindow
		if fenster.FreezePanes:
			kopfZeile = fenster.Panes(1).ScrollRow + fenster.SplitRow - 1 if fenster.SplitRow else 0
			kopfSpalte = fenster.Panes(1).ScrollColumn + fenster.SplitColumn - 1 if fenster.SplitColumn else 0
			reihenTitel = blatt.Cells(zeile, kopfSpalte).Text.strip() if kopfSpalte and spalte > kopfSpalte else None
			spaltenTitel = blatt.Cells(kopfZeile, spalte).Text.strip() if kopfZeile and zeile > kopfZeile else None
			if reihenTitel or spaltenTitel:
				return reihenTitel or None, spaltenTitel or None
	except Exception:
		pass
	if not raten:
		return None, None
	# 3. Raten im zusammenhängenden Datenbereich.
	try:
		bereich = zelle.CurrentRegion
		r0, s0 = bereich.Row, bereich.Column
		zeilen = min(bereich.Rows.Count, GRENZE)
		spalten = min(bereich.Columns.Count, GRENZE)
		if zeilen < 2 or spalten < 2:
			return None, None
		text = lambda z, s: blatt.Cells(z, s).Text.strip()
		kopfReihe = [text(r0, s) for s in range(s0 + 1, s0 + spalten)]
		kopfSpalte = [text(z, s0) for z in range(r0 + 1, r0 + zeilen)]
		rest = [text(z, s) for z in range(r0 + 1, r0 + min(zeilen, 6)) for s in range(s0 + 1, s0 + min(spalten, 6))]
		hatSpaltentitel, hatReihentitel = bewerte(kopfReihe, kopfSpalte, rest)
		# In der Kopfreihe gibt es keinen Reihentitel, in der Kopfspalte keinen Spaltentitel.
		reihenTitel = text(zeile, s0) if hatReihentitel and spalte > s0 and not (hatSpaltentitel and zeile == r0) else None
		spaltenTitel = text(r0, spalte) if hatSpaltentitel and zeile > r0 and not (hatReihentitel and spalte == s0) else None
		return reihenTitel or None, spaltenTitel or None
	except Exception:
		log.debugWarning("nvTable: Raten in Excel fehlgeschlagen", exc_info=True)
		return None, None
