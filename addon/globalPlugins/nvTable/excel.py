# Copyright (C) 2026 Johannes Weingartner
# SPDX-License-Identifier: GPL-2.0-or-later
# NVTable: Excel. Excel-Zellen sind eigene NVDA-Objekte (keine Textdokumente).
# - Überschriften: NVDAs festgelegte Titel, sonst Excel-Tabelle, fixierte Bereiche oder Raten (erkennung.py).
#   Weil das über die Eigenschaften der Zelle läuft, kommen die Titel auch in der Sprache an.
# - Braille: Titel, Inhalt, Formel; Reihen- und Spaltenansicht mit Routing.

import controlTypes
import eventHandler
from logHandler import log
from NVDAObjects.window.excel import ExcelCell

try:
	from braille.regions import properties as brailleEigenschaften
	from braille.regions.base import Region
	from braille.regions.NVDAObject import NVDAObjectRegion
except ImportError:  # NVDA 2026.2: braille ist noch ein einziges Modul
	import braille as brailleEigenschaften
	from braille import NVDAObjectRegion, Region

from . import ausgabe
from . import einstellungen as E
from .erkennung import excelTitel


class NVTableExcelZelle(ExcelCell):
	"""Overlay für Excel-Zellen: liefert erkannte Überschriften, wenn NVDA keine kennt."""

	def _tbErkennung(self):
		if not hasattr(self, "_tbErgebnis"):
			try:
				self._tbErgebnis = excelTitel(self.excelCellObject, E.wert("raten"))
			except Exception:
				log.debugWarning("nvTable: Excel-Erkennung", exc_info=True)
				self._tbErgebnis = (None, None)
		return self._tbErgebnis

	def _get_rowHeaderText(self):
		eigen = super()._get_rowHeaderText()
		if eigen:
			return eigen
		return self._tbErkennung()[0]

	def _get_columnHeaderText(self):
		eigen = super()._get_columnHeaderText()
		if eigen:
			return eigen
		return self._tbErkennung()[1]

	def tbFormel(self):
		try:
			zelle = self.excelCellObject
			if zelle.HasFormula:
				return zelle.FormulaLocal
		except Exception:
			pass
		return None


def _zellText(blatt, z, s):
	try:
		return blatt.Cells(z, s).Text.strip()
	except Exception:
		return ""


def _excelZelle(region):
	obj = region.obj
	return obj if isinstance(obj, NVTableExcelZelle) else None


def baueExcelZelle(obj):
	"""Zellansicht: 'Ben Mathe: 4 =SUMME(B3:D3)' (Teile je nach Einstellung). Gibt (Text, Cursor) zurück."""
	zelle = obj.excelCellObject
	zeile, spalte = zelle.Row, zelle.Column
	blattName = zelle.Worksheet.Name
	adresse = obj.cellCoordsText or ""

	def koordinaten(zeigeZeile, zeigeSpalte):
		if zeigeZeile and zeigeSpalte:
			return adresse
		spaltenBuchstaben = "".join(ch for ch in adresse if ch.isalpha())
		return spaltenBuchstaben if zeigeSpalte else str(zeile)

	praefix = ausgabe.GED.praefix(
		("xl", blattName, zeile, spalte), ("xl", blattName), zeile, spalte,
		obj.rowHeaderText, obj.columnHeaderText, koordinaten,
	)
	inhalt = obj.name or ""
	formel = obj.tbFormel() if E._roh("formelBraille") else None
	zustaende = set(obj.states)
	if formel:
		zustaende.discard(controlTypes.State.HASFORMULA)
	rest = brailleEigenschaften.getPropertiesBraille(states=zustaende)
	text = (praefix + " ") if praefix else ""
	cursor = len(text)
	text += inhalt
	if formel:
		text += " " + formel
	if rest:
		text += " " + rest
	if cursor >= len(text):  # leere Zelle: der Cursor braucht ein Zeichen, sonst LookupError beim Zeichnen
		text += " "
	return text, cursor


def baueExcelAnsicht(obj):
	"""Reihen- oder Spaltenansicht im zusammenhängenden Datenbereich (höchstens 50 Zellen)."""
	zelle = obj.excelCellObject
	blatt = zelle.Worksheet
	zeile, spalte = zelle.Row, zelle.Column
	bereich = zelle.CurrentRegion
	r0, s0 = bereich.Row, bereich.Column
	r1 = r0 + min(bereich.Rows.Count, 50) - 1
	s1 = s0 + min(bereich.Columns.Count, 50) - 1
	reihe = E._roh("ansicht") == "reihe"
	titel = obj.rowHeaderText if reihe else obj.columnHeaderText
	orte = [(zeile, s) for s in range(s0, s1 + 1)] if reihe else [(z, spalte) for z in range(r0, r1 + 1)]
	stuecke = []
	for nr, (z, s) in enumerate(orte):
		inhalt = _zellText(blatt, z, s) or "-"
		if (z, s) != (zeile, spalte) and nr == 0 and titel and inhalt == titel:
			continue  # die Titelzelle steht schon vorne
		stuecke.append((z, s, inhalt))
	return ausgabe.zusammensetzen(titel, stuecke, (zeile, spalte))


_orig_update = NVDAObjectRegion.update
_orig_routeTo = NVDAObjectRegion.routeTo


def _neues_update(self):
	_orig_update(self)
	self._tbGrenzen = None
	obj = _excelZelle(self)
	if obj is None:
		return
	try:
		if E._roh("ansicht") == "zelle":
			text, cursor = baueExcelZelle(obj)
			self.rawText = text
			self.rawTextTypeforms = [0] * len(text)
			self.cursorPos = cursor
			self.selectionStart = self.selectionEnd = None
			Region.update(self)
		else:
			ausgabe.ansichtEinsetzen(self, baueExcelAnsicht(obj))
	except Exception:
		log.exception("nvTable: Excel-Braille")


def _neues_routeTo(self, braillePos):
	ziel = ausgabe.zelleZuBraillePos(self, braillePos)
	if ziel is None:
		return _orig_routeTo(self, braillePos)
	if not ziel:
		return
	try:
		zeile, spalte = ziel
		obj = self.obj
		obj.excelCellObject.Worksheet.Cells(zeile, spalte).Select()
		# NVDA bemerkt in Excel nur Wechsel durch Tasten; nach Select() selbst Bescheid geben.
		neu = obj._getSelection()
		if neu:
			eventHandler.queueEvent("gainFocus", neu)
	except Exception:
		log.exception("nvTable: Excel-Routing")


def anschalten():
	NVDAObjectRegion.update = _neues_update
	NVDAObjectRegion.routeTo = _neues_routeTo


def abschalten():
	NVDAObjectRegion.update = _orig_update
	NVDAObjectRegion.routeTo = _orig_routeTo


def overlay(obj, clsList):
	if any(isinstance(k, type) and issubclass(k, ExcelCell) for k in clsList):
		clsList.insert(0, NVTableExcelZelle)
