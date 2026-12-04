# Copyright (C) 2026 Johannes Weingartner
# SPDX-License-Identifier: GPL-2.0-or-later
# NVTable: Eingriffe in Sprache und Braille für Tabellen in Dokumenten (Lesemodus im Web, Word).
# Excel steht in excel.py, nutzt aber das Gedächtnis und die Regeln von hier.

import addonHandler
import api
import controlTypes
import speech
import speech.speech as sprachModul
import textInfos
from logHandler import log

try:
	from braille.regions import properties as brailleEigenschaften
	from braille.regions.base import Region
	from braille.regions.textInfo import TextInfoRegion
except ImportError:  # NVDA 2026.2: braille ist noch ein einziges Modul
	import braille as brailleEigenschaften
	from braille import Region, TextInfoRegion

from . import einstellungen as E
from .erkennung import DokumentRaten

addonHandler.initTranslation()

KOPF_ROLLEN = (controlTypes.Role.TABLEROWHEADER, controlTypes.Role.TABLECOLUMNHEADER)


class Gedaechtnis:
	"""Merkt sich die zuletzt gezeigte Zelle, damit "bei Wechsel" funktioniert.
	NVDA zeichnet dieselbe Zelle oft mehrmals neu; dann muss derselbe Text herauskommen."""

	def __init__(self):
		self.jetzt = None  # Schlüssel der zuletzt gezeigten Zelle
		self.ort = None  # (Tabelle, Zeile, Spalte) der zuletzt gezeigten Zelle
		self.text = None

	def vergessen(self):
		self.jetzt = self.ort = self.text = None

	def praefix(self, schluessel, tabelle, zeile, spalte, reihenTitel, spaltenTitel, koordinaten):
		"""Text vor dem Zellinhalt, z. B. 'Ben Mathe:' oder 'z3s2:'.
		koordinaten: Funktion(zeigeZeile, zeigeSpalte) -> Text."""
		if schluessel == self.jetzt:
			return self.text
		vorher = self.ort
		neueTabelle = vorher is None or vorher[0] != tabelle
		reiheNeu = neueTabelle or vorher[1] != zeile
		spalteNeu = neueTabelle or vorher[2] != spalte

		def zeigen(stufe, neu):
			return stufe == "immer" or (stufe == "wechsel" and neu)

		teile = []
		if reihenTitel and zeigen(E.wert("brailleReihentitel"), reiheNeu):
			teile.append(reihenTitel)
		if spaltenTitel and zeigen(E.wert("brailleSpaltentitel"), spalteNeu):
			teile.append(spaltenTitel)
		koord = E.wert("brailleKoordinate")
		zeigeZeile = zeigeSpalte = False
		if koord == "immer":
			zeigeZeile = zeigeSpalte = True
		elif koord == "wechsel":
			zeigeZeile, zeigeSpalte = reiheNeu, spalteNeu
		elif koord == "auto" and not (reihenTitel or spaltenTitel):
			zeigeZeile = zeigeSpalte = True
		if zeigeZeile or zeigeSpalte:
			teile.insert(0, koordinaten(zeigeZeile, zeigeSpalte))
		self.jetzt, self.ort = schluessel, (tabelle, zeile, spalte)
		self.text = (" ".join(teile) + ":") if teile else ""
		return self.text


GED = Gedaechtnis()
RATEN = DokumentRaten()


def zellFeld(info):
	"""Das Formatfeld der Tabellenzelle an der Stelle info (innerstes Feld mit Reihennummer)."""
	feld = None
	for teil in info.getTextWithFields():
		if isinstance(teil, textInfos.FieldCommand) and teil.command == "controlStart":
			if "table-rownumber" in teil.field:
				feld = teil.field
	return feld


def dokumentUndCaret():
	"""Das Dokument mit Tabellennavigation (Lesemodus oder Word) und eine TextInfo an der Einfügemarke."""
	dok = api.getCaretObject()
	if not hasattr(dok, "_getTableCellCoords"):
		return None, None
	try:
		info = dok.makeTextInfo(textInfos.POSITION_CARET)
	except (RuntimeError, NotImplementedError, LookupError):
		return None, None
	info.expand(textInfos.UNIT_CHARACTER)
	return dok, info


def _koordText(zeile, spalte):
	def k(zeigeZeile, zeigeSpalte):
		# Translators: short row number on the braille display
		z = _("r{row}").format(row=zeile) if zeigeZeile else ""
		# Translators: short column number on the braille display
		s = _("c{column}").format(column=spalte) if zeigeSpalte else ""
		return z + s
	return k


def titelFuerFeld(feld):
	"""(Reihentitel, Spaltentitel) für ein Zellfeld, notfalls geraten."""
	reihenTitel = feld.get("table-rowheadertext")
	spaltenTitel = feld.get("table-columnheadertext")
	if reihenTitel or spaltenTitel or not E.wert("raten") or feld.get("table-layout"):
		return reihenTitel, spaltenTitel
	if feld.get("role") in KOPF_ROLLEN:
		return None, None
	dok, info = dokumentUndCaret()
	if dok is None:
		return None, None
	try:
		zeilen, spalten = dok._getTableDimensions(info)
	except (LookupError, AttributeError):
		return None, None
	return RATEN.titel(
		dok, info, feld.get("table-id"), feld.get("table-rownumber"), feld.get("table-columnnumber"), zeilen, spalten,
	)


# --- Braille: Zellansicht in Dokumenten ---

_orig_zelle = brailleEigenschaften._getControlFieldForTableCell


def _neue_zelle(description, current, hasDetails, detailsRoles, field, formatConfig, states):
	try:
		zeile = field.get("table-rownumber")
		spalte = field.get("table-columnnumber")
		if zeile is None or spalte is None:
			praefix = None
		else:
			tabelle = field.get("table-id")
			schluessel = ("dok", tabelle, zeile, spalte)
			if schluessel == GED.jetzt:
				praefix = GED.text
			else:
				reihenTitel, spaltenTitel = titelFuerFeld(field)
				praefix = GED.praefix(
					schluessel, ("dok", tabelle), zeile, spalte, reihenTitel, spaltenTitel, _koordText(zeile, spalte),
				)
	except Exception:
		log.exception("nvTable: Zellpräfix")
		praefix = None
	if praefix is None:
		return _orig_zelle(description, current, hasDetails, detailsRoles, field, formatConfig, states)
	rest = brailleEigenschaften.getPropertiesBraille(
		states=states, current=current, description=description, hasDetails=hasDetails, detailsRoles=detailsRoles,
	)
	return " ".join(t for t in (praefix, rest) if t)


# --- Braille: Reihen- und Spaltenansicht in Dokumenten ---

def zusammensetzen(titel, stuecke, aktuell):
	"""stuecke: Liste (zeile, spalte, inhalt). Gibt (Text, Cursor, Grenzen) zurück."""
	trenner = E.trenner()
	text = (titel + ": ") if titel else ""
	grenzen = []
	cursor = 0
	for nr, (z, s, inhalt) in enumerate(stuecke):
		if nr:
			text += trenner
		anfang = len(text)
		text += inhalt
		grenzen.append((anfang, len(text), z, s))
		if (z, s) == aktuell:
			cursor = anfang
	return text, cursor, grenzen


def baueDokumentAnsicht(region):
	dok = region.obj
	if not hasattr(dok, "_getTableCellCoords"):
		return None
	info = region._getSelection().copy()
	try:
		ort = dok._getTableCellCoords(info)
		anzahlZeilen, anzahlSpalten = dok._getTableDimensions(info)
	except LookupError:
		return None
	tabelle, zeile, spalte = ort.tableID, ort.row, ort.col
	reihe = E._roh("ansicht") == "reihe"
	orte = [(zeile, s) for s in range(1, anzahlSpalten + 1)] if reihe else [(z, spalte) for z in range(1, anzahlZeilen + 1)]
	zellen = []
	titel = None
	for z, s in orte[:50]:
		try:
			zelle = dok._getTableCellAt(tabelle, info, z, s)
		except LookupError:
			continue
		feld = zellFeld(zelle) or {}
		if (z, s) == (zeile, spalte):
			reihenTitel, spaltenTitel = titelFuerFeld(feld)
			titel = reihenTitel if reihe else spaltenTitel
		zellen.append((z, s, zelle.text.strip() or "-", feld.get("role")))
	stuecke = []
	for nr, (z, s, inhalt, rolle) in enumerate(zellen):
		if (z, s) != (zeile, spalte):
			# Kopfzellen der Reihe bzw. Spalte stehen schon als Titel vorne. Word meldet sie nicht
			# als Kopfzelle, darum zählt auch die erste Zelle, wenn sie genau den Titel enthält.
			if rolle in KOPF_ROLLEN or (nr == 0 and titel and inhalt == titel):
				continue
		stuecke.append((z, s, inhalt))
	return zusammensetzen(titel, stuecke, (zeile, spalte))


def ansichtEinsetzen(region, neu):
	"""Ersetzt den Inhalt einer Braille-Region durch eine Reihen-/Spaltenansicht und übersetzt neu."""
	text, cursor, grenzen = neu
	region.rawText = text
	region.rawTextTypeforms = [0] * len(text)
	region.cursorPos = cursor
	# Nur der Cursor am Anfang der aktuellen Zelle, keine Auswahl: sonst wäre die ganze Zelle unterstrichen.
	region.selectionStart = region.selectionEnd = None
	region._tbGrenzen = grenzen
	Region.update(region)


_orig_update = TextInfoRegion.update
_orig_routeTo = TextInfoRegion.routeTo


def _neues_update(self):
	_orig_update(self)
	self._tbGrenzen = None
	if E._roh("ansicht") == "zelle":
		return
	try:
		neu = baueDokumentAnsicht(self)
	except Exception:
		log.exception("nvTable: Ansicht")
		neu = None
	if neu:
		ansichtEinsetzen(self, neu)


def zelleZuBraillePos(region, braillePos):
	grenzen = getattr(region, "_tbGrenzen", None)
	if not grenzen:
		return None
	try:
		roh = region.brailleToRawPos[braillePos]
	except IndexError:
		return False
	for anfang, ende, zeile, spalte in grenzen:
		if anfang <= roh <= ende:
			return zeile, spalte
	return False


def _neues_routeTo(self, braillePos):
	ziel = zelleZuBraillePos(self, braillePos)
	if ziel is None:
		return _orig_routeTo(self, braillePos)
	if not ziel:
		return
	zeile, spalte = ziel
	try:
		dok = self.obj
		info = self._getSelection().copy()
		zelle = dok._getTableCellAt(dok._getTableCellCoords(info).tableID, info, zeile, spalte)
		ansage = zelle.copy()
		zelle.collapse()
		dok.selection = zelle
		speech.speakTextInfo(ansage, reason=controlTypes.OutputReason.CARET)
	except Exception:
		log.exception("nvTable: Routing")


# --- Sprache: Titel und Koordinaten (gilt für Web, Word und Excel) ---

_orig_sprache = sprachModul.getPropertiesSpeech


def _neue_sprache(*args, **werte):
	try:
		if "rowNumber" in werte or "columnNumber" in werte:
			zustand = sprachModul._speechState
			hatTitel = bool(werte.get("rowHeaderText") or werte.get("columnHeaderText"))
			for stufeName, titelName, altName in (
				("spracheReihentitel", "rowHeaderText", "oldRowNumber"),
				("spracheSpaltentitel", "columnHeaderText", "oldColumnNumber"),
			):
				stufe = E.wert(stufeName)
				if stufe == "aus":
					werte.pop(titelName, None)
				elif stufe == "immer" and werte.get(titelName):
					setattr(zustand, altName, None)
			koord = E.wert("spracheKoordinate")
			if koord == "aus" or (koord == "auto" and hatTitel):
				werte["includeTableCellCoords"] = False
				werte.pop("cellCoordsText", None)
	except Exception:
		log.exception("nvTable: Sprache")
	return _orig_sprache(*args, **werte)


def anschalten():
	brailleEigenschaften._getControlFieldForTableCell = _neue_zelle
	TextInfoRegion.update = _neues_update
	TextInfoRegion.routeTo = _neues_routeTo
	sprachModul.getPropertiesSpeech = _neue_sprache
	speech.getPropertiesSpeech = _neue_sprache


def abschalten():
	brailleEigenschaften._getControlFieldForTableCell = _orig_zelle
	TextInfoRegion.update = _orig_update
	TextInfoRegion.routeTo = _orig_routeTo
	sprachModul.getPropertiesSpeech = _orig_sprache
	speech.getPropertiesSpeech = _orig_sprache
