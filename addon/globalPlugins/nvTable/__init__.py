# Copyright (C) 2026 Johannes Weingartner
# SPDX-License-Identifier: GPL-2.0-or-later
# NVTable: Tabellen auf der Braillezeile und in der Sprache – getrennt einstellbar.
# Web (Lesemodus), Word und Excel.

import addonHandler
import api
import braille
import globalPluginHandler
import textInfos
import ui
from logHandler import log
from scriptHandler import getLastScriptRepeatCount, script

from . import ausgabe
from . import einstellungen as E
from . import excel
from . import melden

addonHandler.initTranslation()


def _aktualisieren():
	ausgabe.GED.vergessen()
	ausgabe.RATEN.vergessen()
	obj = api.getFocusObject()
	ti = obj.treeInterceptor
	ziel = ti if ti and not getattr(ti, "passThrough", True) else obj
	try:
		braille.handler.handleCaretMove(ziel)
	except Exception:
		braille.handler.handleGainFocus(obj)


def _melden(text, zweimal):
	if zweimal:
		ui.browseableMessage(text, "NVTable")
	else:
		ui.message(text)


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	scriptCategory = "NVTable"

	def __init__(self):
		super().__init__()
		E.einrichten()
		E.panelAnmelden()
		ausgabe.anschalten()
		excel.anschalten()
		self._meldeEintrag = melden.menueAnlegen("nvTable", "NVTable")

	def terminate(self):
		melden.menueEntfernen(self._meldeEintrag)
		excel.abschalten()
		ausgabe.abschalten()
		E.panelAbmelden()
		super().terminate()

	@script(description=melden.t("befehl", name="NVTable"))
	def script_problemMelden(self, gesture):
		melden.oeffnen("nvTable", "NVTable")

	def chooseNVDAObjectOverlayClasses(self, obj, clsList):
		excel.overlay(obj, clsList)

	@script(description=_("Switch the braille table view: cell, row, column"), gesture="kb:NVDA+alt+b")
	def script_ansicht(self, gesture):
		jetzt = E._roh("ansicht")
		neu = E.ANSICHTEN[(E.ANSICHTEN.index(jetzt) + 1) % len(E.ANSICHTEN)]
		E.setze("ansicht", neu)
		ui.message(E.ANSICHT_NAMEN[neu])
		_aktualisieren()

	@script(
		description=_("Headers on the braille display: on change, always, off (switches to custom settings)"),
		gesture="kb:NVDA+alt+shift+b",
	)
	def script_brailleTitel(self, gesture):
		E.aufEigeneUmstellen()
		folge = ("wechsel", "immer", "aus")
		jetzt = E.wert("brailleSpaltentitel")
		neu = folge[(folge.index(jetzt) + 1) % len(folge)] if jetzt in folge else "wechsel"
		E.setze("brailleReihentitel", neu)
		E.setze("brailleSpaltentitel", neu)
		ui.message(_("Braille headers: {level}").format(level=E.STUFEN_NAMEN[neu]))
		_aktualisieren()

	@script(
		description=_("Where am I: all headers, position, content and formula. Twice: show in a window"),
		gesture="kb:NVDA+alt+w",
	)
	def script_woBinIch(self, gesture):
		zweimal = getLastScriptRepeatCount() > 0
		obj = api.getFocusObject()
		if isinstance(obj, excel.NVTableExcelZelle):
			teile = [obj.rowHeaderText, obj.columnHeaderText, obj.cellCoordsText, obj.name or _("blank")]
			formel = obj.tbFormel()
			if formel:
				teile.append(_("Formula {formula}").format(formula=formel))
			_melden(", ".join(t for t in teile if t), zweimal)
			return
		dok, info = ausgabe.dokumentUndCaret()
		feld = ausgabe.zellFeld(info) if info else None
		if not feld:
			ui.message(_("Not in a table"))
			return
		reihenTitel, spaltenTitel = ausgabe.titelFuerFeld(feld)
		inhalt = ""
		try:
			ort = dok._getTableCellCoords(info)
			inhalt = dok._getTableCellAt(ort.tableID, info, ort.row, ort.col).text.strip()
		except (AttributeError, LookupError):
			pass
		teile = [
			reihenTitel,
			spaltenTitel,
			_("Row {row}, column {column}").format(
				row=feld.get("table-rownumber"), column=feld.get("table-columnnumber"),
			),
			inhalt or _("blank"),
		]
		_melden(", ".join(t for t in teile if t), zweimal)

	@script(description=_("Excel: report the formula of the current cell. Twice: show in a window"), gesture="kb:NVDA+alt+f")
	def script_formel(self, gesture):
		obj = api.getFocusObject()
		if not isinstance(obj, excel.NVTableExcelZelle):
			ui.message(_("Not an Excel cell"))
			return
		formel = obj.tbFormel()
		_melden(formel or _("No formula"), getLastScriptRepeatCount() > 0 and bool(formel))
