#!/usr/bin/env python3
"""Prüft melden.py ohne NVDA: python3 tests/test_melden.py"""
import io, json, pathlib, sys, unittest, urllib.error

WURZEL = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "addon/globalPlugins/nvTable"))
sys.dont_write_bytecode = True
import melden

PROTOKOLL = """INFO - core.main (10:00) - MainThread:
NVDA gestartet
IO - inputCore.InputManager.executeGesture (10:01) - winInputHook:
Input: kb(desktop):geheim
IO - speech.speak (10:01) - MainThread:
Speaking ['geheim nvTable']
ERROR - globalPlugins.nvTable.ausgabe (10:02) - MainThread:
Traceback (most recent call last):
ValueError: kaputt
INFO - globalPlugins.nvTable (10:03) - MainThread:
nvTable geladen
DEBUG - fremd (10:04) - MainThread:
privat
"""


class Pruefung(unittest.TestCase):
	def test_auszug(self):
		a = melden.protokollAuszug(PROTOKOLL, "nvTable", 5000)
		self.assertIn("ValueError: kaputt", a)
		self.assertIn("nvTable geladen", a)
		for nie in ("geheim", "privat", "gestartet"):
			self.assertNotIn(nie, a)
		self.assertEqual(melden.protokollAuszug(PROTOKOLL, "nvTable", 0), "")

	def test_technik_passt_und_bleibt_json(self):
		lang = "ERROR - x (1) - M:\n" + '"\\ ' * 20000
		t = melden.technikText({"version": "1"}, lang, "x")
		self.assertLessEqual(len(t), melden.MAX_TECHNIK)
		self.assertIn("protokoll", json.loads(t))
		self.assertNotIn("protokoll", json.loads(melden.technikText({"version": "1"})))

	def test_nachricht(self):
		n = melden.nachricht("nvTable", "NVTable", "  x" * 3000, "irgendwas", " a@b.at ", "{}")
		self.assertEqual((n["art"], n["seite"], n["herkunft"], n["adresse"]), ("fehler", "nvda-addon:nvTable", "NVTable", "a@b.at"))
		self.assertLessEqual(len(n["text"]), melden.MAX_TEXT)

	def test_senden(self):
		def ok(anfrage, timeout):
			self.assertEqual(anfrage.full_url, melden.ADRESSE)
			return io.BytesIO(b'{"ok":true}')

		def voll(anfrage, timeout):
			raise urllib.error.HTTPError(anfrage.full_url, 429, "", {}, None)

		def weg(anfrage, timeout):
			raise OSError

		self.assertEqual([melden.senden({}, f) for f in (ok, voll, weg)], ["danke", "zuviele", "misslungen"])

	def test_jeder_text_in_jeder_sprache(self):
		for k, v in melden.TEXTE.items():
			self.assertEqual(len(v), len(melden.SPRACHEN), k)
			self.assertEqual(len({("{name}" in x) for x in v}), 1, k)


unittest.main()
