#!/usr/bin/env python3
"""Baut nvTable: Übersetzungen (.po -> .mo), Hilfe (.md -> .html) und das Paket nach dist/.
Braucht msgfmt (gettext). Bricht ab, wenn einer Sprache ein Text fehlt."""
import ast, html, pathlib, re, subprocess, sys, zipfile

HIER = pathlib.Path(__file__).resolve().parent
ADDON = HIER / "addon"
SPRACHEN = ("de", "es", "fr", "it")


def quelltexte():
	texte = set()
	for datei in ADDON.glob("globalPlugins/**/*.py"):
		for k in ast.walk(ast.parse(datei.read_text(encoding="utf-8"))):
			if isinstance(k, ast.Call) and getattr(k.func, "id", None) == "_":
				texte.add(k.args[0].value)
	return texte


def poTexte(po):
	paare = re.findall(r'^msgid (".+")\nmsgstr (".*")$', po.read_text(encoding="utf-8"), re.M)
	return {ast.literal_eval(a): ast.literal_eval(b) for a, b in paare}


def zeile(t):
	t = html.escape(t, quote=False)
	t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
	return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)


def htmlAus(md, sprache):
	aus = []
	for block in re.split(r"\n\s*\n", md.strip()):
		z = block.split("\n")
		if z[0].startswith("#"):
			n = len(z[0]) - len(z[0].lstrip("#"))
			aus.append(f"<h{n}>{zeile(z[0][n:].strip())}</h{n}>")
		elif z[0].startswith("|"):
			reihen = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in z if not re.fullmatch(r"[|\- :]+", r)]
			aus.append("<table>")
			for i, r in enumerate(reihen):
				art = "th" if i == 0 else "td"
				aus.append("<tr>" + "".join(f"<{art}>{zeile(c)}</{art}>" for c in r) + "</tr>")
			aus.append("</table>")
		elif z[0].startswith("- "):
			aus.append("<ul>\n" + "\n".join(f"<li>{zeile(p[2:])}</li>" for p in z) + "\n</ul>")
		else:
			aus.append(f"<p>{zeile(' '.join(z))}</p>")
	stil = "body{font-family:sans-serif;max-width:50em;margin:auto;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #888;padding:.3em .6em;text-align:left}code{font-size:1.1em;white-space:pre-wrap}"
	return (f'<!DOCTYPE html><html lang="{sprache}"><head><meta charset="utf-8"><title>NVTable</title>'
		f"<style>{stil}</style></head><body>" + "\n".join(aus) + "</body></html>\n")


def main():
	texte = quelltexte()
	for sprache in SPRACHEN:
		po = ADDON / "locale" / sprache / "LC_MESSAGES" / "nvda.po"
		da = poTexte(po)
		fehlt = [t for t in texte if not da.get(t)]
		zuviel = [t for t in da if t not in texte]
		falsch = [t for t in texte if t in da and sorted(re.findall(r"\{\w+\}", t)) != sorted(re.findall(r"\{\w+\}", da[t]))]
		if fehlt or zuviel or falsch:
			sys.exit(f"{sprache}: fehlt {fehlt}, zu viel {zuviel}, Platzhalter falsch {falsch}")
		subprocess.run(["msgfmt", "--check", "-o", str(po.with_suffix(".mo")), str(po)], check=True)
	for md in ADDON.glob("doc/*/readme.md"):
		md.with_suffix(".html").write_text(htmlAus(md.read_text(encoding="utf-8"), md.parent.name), encoding="utf-8")
	version = re.search(r'^version = "(.+)"', (ADDON / "manifest.ini").read_text(encoding="utf-8"), re.M)[1]
	ziel = HIER / "dist" / f"nvTable-{version}.nvda-addon"
	ziel.parent.mkdir(exist_ok=True)
	with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
		for datei in sorted(ADDON.rglob("*")):
			if datei.is_file() and "__pycache__" not in datei.parts and datei.suffix not in (".po", ".pyc") and datei.name != ".DS_Store":
				z.write(datei, datei.relative_to(ADDON).as_posix())
	print(f"{ziel} ({len(texte)} Texte, Sprachen en {' '.join(SPRACHEN)})")


main()
