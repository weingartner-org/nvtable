# NVTable

Understand tables well, with speech **and** a braille display, on the web, in Word and in Excel.

## The idea in one sentence

On a braille display space is short, in speech time is short. So you decide **separately** for both whether headers and position appear: **off**, **on change** or **always**.

## Keys

| Key | What happens |
|---|---|
| NVDA+Alt+B | Switch the braille view: **cell → row → column** |
| NVDA+Alt+Shift+B | Headers on the braille display: on change → always → off |
| NVDA+Alt+W | **Where am I?** All headers, position and content (in Excel also the formula). Press twice to read it in a window. |
| NVDA+Alt+F | Excel: report the formula of the cell. Twice: read it in a window. |

All keys can be changed under NVDA menu → Preferences → Input gestures → NVTable.

You move around with the usual NVDA keys:

- Ctrl+Alt+arrows on the web and in Word
- Arrow keys in Excel

## What the braille display shows

Example: a table of marks, cell "Ben" / "Maths" with the value 4.

| View | Braille display | How to read it |
|---|---|---|
| Cell, headers always | `r3c2 Ben Maths: 4` | Row 3, column 2, row header Ben, column header Maths, content 4 |
| Cell, on change, after moving down | `Ben: 4` | Only the new row header; the column is the same |
| Row | `Ben: 4 \| 2 \| 2` | The row header first, then all values of the row. The cursor (dots 7 and 8) is at the start of the current cell. |
| Column | `Maths: 2 \| 4 \| 1` | The column header first, then all values of the column |
| Excel with formula | `E3 Ben Total: 8 =SUM(B3:D3)` | The formula follows the result |

- The colon separates the headers from the content.
- Cells are separated by a vertical bar with a space before and after. You can change this.

**Routing keys:** in row or column view, the routing key above a value jumps straight to that cell.

## Profiles

NVDA menu → Preferences → Settings → category **NVTable**.

| Profile | Speech | Braille display |
|---|---|---|
| **Learning** (default) | Headers on change, position on change | Headers **always**, position always |
| **Fluent** | Headers on change, position only without headers | Headers **on change**, position only without headers |
| **Custom** | Row header, column header and coordinates each on their own | the same |

More options on this page:

- Excel: show the formula on the braille display
- Separator between cells (vertical bar, dots 4-5-6, spaces)
- Guess headers when none are marked

NVDA+Alt+Shift+B switches to "Custom" automatically.

## Where NVTable gets the headers from

| Where | Certain | Guessed |
|---|---|---|
| Web | real header cells of the page | tables without header cells: first row or column, if it holds only text and the rest holds numbers |
| Word | header row, headers set with NVDA+Shift+C/R (did not arrive in newer Word documents in testing) | as on the web |
| Excel | headers set with NVDA+Shift+C/R, a **real Excel table** (Insert → Table), **frozen row or column** | first row or column of the data area, if it holds only text and the rest holds numbers |

In Excel the detected headers are also **spoken**. On the web and in Word, guessed headers appear only on the braille display and in "Where am I?".

## Report a problem

NVDA menu → Tools → **NVTable: Report a problem**. Describe what happened and press **Send**. You may add an e-mail address for questions. Sent along: versions of the add-on, NVDA and Windows, language, braille display and synthesizer. Errors from the NVDA log are only included if you tick the box. You can assign your own key under Input gestures → NVTable.

## Languages

NVTable comes in English, German, Spanish, French and Italian and follows the language set in NVDA. Any other language gets English.

## Known limits (version 0.2)

- Excel only with NVDA's standard Excel support. The option "Use UIA for Excel" must be off (the default).
- Long rows or columns: at most 50 cells in the view.
- Merged cells and nested tables are not yet tested thoroughly.
- Right after a message (for example "Row view"), the first routing key only dismisses the message. This is normal NVDA behaviour.

## Build

Requires Python 3 and gettext (`msgfmt`): `python3 build.py`. The package is written to `dist/`.

## Licence

GNU General Public License, version 2 or later. See `LICENSE`.
