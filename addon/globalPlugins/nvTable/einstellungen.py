# Copyright (C) 2026 Johannes Weingartner
# SPDX-License-Identifier: GPL-2.0-or-later
# NVTable: Einstellungen, Profile und die Einstellungsseite in NVDA.
# Sprache und Braille haben getrennte Werte. Damit es einfach bleibt, gibt es zwei fertige Profile.

import addonHandler
import config
import gui
import wx
from gui import guiHelper
from gui.settingsDialogs import SettingsPanel

addonHandler.initTranslation()

ABSCHNITT = "nvTable"

STUFEN = ("aus", "wechsel", "immer")
STUFEN_NAMEN = {"aus": _("Off"), "wechsel": _("On change"), "immer": _("Always")}
KOORD = ("aus", "auto", "wechsel", "immer")
KOORD_NAMEN = {
	"aus": _("Off"),
	"auto": _("Only without headers"),
	"wechsel": _("On change"),
	"immer": _("Always"),
}
ANSICHTEN = ("zelle", "reihe", "spalte")
ANSICHT_NAMEN = {"zelle": _("Cell view"), "reihe": _("Row view"), "spalte": _("Column view")}
TRENNER = {"strich": " | ", "punkte456": " ⠸ ", "leer": "  "}
TRENNER_NAMEN = {"strich": _("Vertical bar"), "punkte456": _("Dots 4-5-6"), "leer": _("Spaces")}
PROFILE = ("lernen", "fluessig", "eigen")
PROFIL_NAMEN = {"lernen": _("Learning"), "fluessig": _("Fluent"), "eigen": _("Custom")}

# Die Werte, die ein Profil festlegt. Bei "eigen" gelten die gespeicherten Einzelwerte.
PROFIL_WERTE = {
	"lernen": {
		"brailleReihentitel": "immer", "brailleSpaltentitel": "immer", "brailleKoordinate": "immer",
		"spracheReihentitel": "wechsel", "spracheSpaltentitel": "wechsel", "spracheKoordinate": "wechsel",
	},
	"fluessig": {
		"brailleReihentitel": "wechsel", "brailleSpaltentitel": "wechsel", "brailleKoordinate": "auto",
		"spracheReihentitel": "wechsel", "spracheSpaltentitel": "wechsel", "spracheKoordinate": "auto",
	},
}

SPEZ = {
	"profil": 'option("lernen", "fluessig", "eigen", default="lernen")',
	"brailleReihentitel": 'option("aus", "wechsel", "immer", default="immer")',
	"brailleSpaltentitel": 'option("aus", "wechsel", "immer", default="immer")',
	"brailleKoordinate": 'option("aus", "auto", "wechsel", "immer", default="immer")',
	"spracheReihentitel": 'option("aus", "wechsel", "immer", default="wechsel")',
	"spracheSpaltentitel": 'option("aus", "wechsel", "immer", default="wechsel")',
	"spracheKoordinate": 'option("aus", "auto", "wechsel", "immer", default="wechsel")',
	"formelBraille": "boolean(default=True)",
	"ansicht": 'option("zelle", "reihe", "spalte", default="zelle")',
	# Neuer Name seit 0.2.0: so gilt " | " auch dort, wo die alte Vorgabe gespeichert ist.
	"trennzeichen": 'option("strich", "punkte456", "leer", default="strich")',
	"raten": "boolean(default=True)",
}


def einrichten():
	config.conf.spec[ABSCHNITT] = SPEZ


def _roh(name):
	return config.conf[ABSCHNITT][name]


def wert(name):
	"""Wirksamer Wert: aus dem Profil, sonst der gespeicherte Einzelwert."""
	profil = _roh("profil")
	if profil in PROFIL_WERTE and name in PROFIL_WERTE[profil]:
		return PROFIL_WERTE[profil][name]
	return _roh(name)


def setze(name, neu):
	config.conf[ABSCHNITT][name] = neu


def aufEigeneUmstellen():
	"""Beim Umschalten per Taste: das aktuelle Profil als eigene Werte übernehmen."""
	profil = _roh("profil")
	if profil in PROFIL_WERTE:
		for name, w in PROFIL_WERTE[profil].items():
			setze(name, w)
		setze("profil", "eigen")


def trenner():
	return TRENNER[_roh("trennzeichen")]


class NVTablePanel(SettingsPanel):
	title = "NVTable"

	_ZEILEN = (
		(_("Row header"), "spracheReihentitel", "brailleReihentitel", STUFEN, STUFEN_NAMEN),
		(_("Column header"), "spracheSpaltentitel", "brailleSpaltentitel", STUFEN, STUFEN_NAMEN),
		(_("Coordinates"), "spracheKoordinate", "brailleKoordinate", KOORD, KOORD_NAMEN),
	)

	def makeSettings(self, settingsSizer):
		helfer = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
		self.profil = helfer.addLabeledControl(
			_("&Profile:"), wx.Choice, choices=[PROFIL_NAMEN[p] for p in PROFILE],
		)
		self.profil.SetSelection(PROFILE.index(_roh("profil")))
		self.profil.Bind(wx.EVT_CHOICE, self._profilGewechselt)
		self.auswahl = {}
		for titel, sprachName, brailleName, werte, namen in self._ZEILEN:
			for kanal, name in ((_("Speech"), sprachName), (_("Braille"), brailleName)):
				feld = helfer.addLabeledControl(f"{titel} – {kanal}:", wx.Choice, choices=[namen[w] for w in werte])
				feld.SetSelection(werte.index(wert(name)))
				self.auswahl[name] = (feld, werte)
		self.formel = helfer.addItem(wx.CheckBox(self, label=_("Excel: show &formula on the braille display")))
		self.formel.SetValue(_roh("formelBraille"))
		self.trennerWahl = helfer.addLabeledControl(
			_("&Separator between cells:"), wx.Choice, choices=[TRENNER_NAMEN[t] for t in TRENNER],
		)
		self.trennerWahl.SetSelection(list(TRENNER).index(_roh("trennzeichen")))
		self.raten = helfer.addItem(wx.CheckBox(self, label=_("&Guess headers when none are marked")))
		self.raten.SetValue(_roh("raten"))
		self._sperren()

	def _profilGewechselt(self, evt):
		profil = PROFILE[self.profil.GetSelection()]
		if profil in PROFIL_WERTE:
			for name, (feld, werte) in self.auswahl.items():
				feld.SetSelection(werte.index(PROFIL_WERTE[profil][name]))
		self._sperren()

	def _sperren(self):
		eigen = PROFILE[self.profil.GetSelection()] == "eigen"
		for feld, _werte in self.auswahl.values():
			feld.Enable(eigen)

	def onSave(self):
		profil = PROFILE[self.profil.GetSelection()]
		setze("profil", profil)
		if profil == "eigen":
			for name, (feld, werte) in self.auswahl.items():
				setze(name, werte[feld.GetSelection()])
		setze("formelBraille", self.formel.GetValue())
		setze("trennzeichen", list(TRENNER)[self.trennerWahl.GetSelection()])
		setze("raten", self.raten.GetValue())


def panelAnmelden():
	gui.settingsDialogs.NVDASettingsDialog.categoryClasses.append(NVTablePanel)


def panelAbmelden():
	klassen = gui.settingsDialogs.NVDASettingsDialog.categoryClasses
	if NVTablePanel in klassen:
		klassen.remove(NVTablePanel)
