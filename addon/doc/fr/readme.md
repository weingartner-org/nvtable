# NVTable

Bien comprendre les tableaux, avec la parole **et** l'afficheur braille, sur le Web, dans Word et dans Excel.

## L'idée en une phrase

Sur l'afficheur braille la place manque, en parole c'est le temps. On règle donc **séparément** pour chacun si les en-têtes et la position apparaissent : **désactivé**, **au changement** ou **toujours**.

## Les touches

| Touche | Ce qui se passe |
|---|---|
| NVDA+Alt+B | Changer la vue braille : **cellule → ligne → colonne** |
| NVDA+Alt+Maj+B | En-têtes sur l'afficheur braille : au changement → toujours → désactivé |
| NVDA+Alt+W | **Où suis-je ?** Tous les en-têtes, la position et le contenu (dans Excel aussi la formule). Deux fois : lire dans une fenêtre. |
| NVDA+Alt+F | Excel : annoncer la formule de la cellule. Deux fois : la lire dans une fenêtre. |

Toutes les touches se modifient dans menu NVDA → Préférences → Gestes de commandes → NVTable.

Pour se déplacer, les touches habituelles de NVDA :

- Ctrl+Alt+flèches sur le Web et dans Word
- Flèches dans Excel

## Ce qu'affiche le braille

Exemple : tableau de notes, cellule « Ben » / « Maths » avec la valeur 4.

| Vue | Afficheur braille | Comment le lire |
|---|---|---|
| Cellule, en-têtes toujours | `l3c2 Ben Maths: 4` | Ligne 3, colonne 2, en-tête de ligne Ben, de colonne Maths, contenu 4 |
| Cellule, au changement, après être descendu | `Ben: 4` | Seulement le nouvel en-tête de ligne ; la colonne est la même |
| Ligne | `Ben: 4 \| 2 \| 2` | D'abord l'en-tête de ligne, puis toutes les valeurs. Le curseur (points 7 et 8) est au début de la cellule active. |
| Colonne | `Maths: 2 \| 4 \| 1` | D'abord l'en-tête de colonne, puis toutes les valeurs |
| Excel avec formule | `E3 Ben Total: 8 =SOMME(B3:D3)` | La formule suit le résultat |

- Les deux-points séparent les en-têtes du contenu.
- Les cellules sont séparées par une barre verticale avec une espace avant et après. C'est modifiable.

**Curseurs éclairs :** dans la vue ligne ou colonne, le curseur éclair au-dessus d'une valeur mène directement à cette cellule.

## Profils

Menu NVDA → Préférences → Paramètres → catégorie **NVTable**.

| Profil | Parole | Afficheur braille |
|---|---|---|
| **Apprentissage** (par défaut) | En-têtes au changement, position au changement | En-têtes **toujours**, position toujours |
| **Fluide** | En-têtes au changement, position seulement sans en-têtes | En-têtes **au changement**, position seulement sans en-têtes |
| **Personnalisé** | En-tête de ligne, de colonne et coordonnées réglés un par un | de même |

Autres réglages sur cette page :

- Excel : afficher la formule sur l'afficheur braille
- Séparateur entre les cellules (barre verticale, points 4-5-6, espaces)
- Deviner les en-têtes quand aucun n'est défini

NVDA+Alt+Maj+B passe automatiquement au profil « Personnalisé ».

## D'où NVTable tire les en-têtes

| Où | Sûr | Deviné |
|---|---|---|
| Web | vraies cellules d'en-tête de la page | tableaux sans en-têtes : première ligne ou colonne, si elle ne contient que du texte et le reste des nombres |
| Word | ligne d'en-tête, en-têtes définis avec NVDA+Maj+C/R (non transmis dans les documents Word récents lors des essais) | comme sur le Web |
| Excel | en-têtes définis avec NVDA+Maj+C/R, **vrai tableau Excel** (Insertion → Tableau), **ligne ou colonne figée** | première ligne ou colonne de la zone de données, si elle ne contient que du texte et le reste des nombres |

Dans Excel, les en-têtes détectés sont aussi **annoncés**. Sur le Web et dans Word, les en-têtes devinés n'apparaissent qu'en braille et dans « Où suis-je ? ».

## Signaler un problème

Menu NVDA → Outils → **NVTable : signaler un problème**. Décrivez ce qui s'est passé et appuyez sur **Envoyer**. Vous pouvez indiquer un e-mail pour des questions. Sont joints : les versions du module, de NVDA et de Windows, la langue, la plage braille et le synthétiseur. Les erreurs du journal NVDA ne sont jointes que si vous cochez la case. Une touche peut être attribuée dans Gestes de commandes → NVTable.

## Langues

NVTable existe en français, allemand, anglais, espagnol et italien et suit la langue réglée dans NVDA. Pour toute autre langue, c'est l'anglais.

## Limites connues (version 1.1)

- Excel uniquement avec la prise en charge Excel standard de NVDA. L'option « Utiliser UIA pour Excel » doit être désactivée (réglage d'origine).
- Lignes ou colonnes longues : 50 cellules au maximum dans la vue.
- Les cellules fusionnées et les tableaux imbriqués ne sont pas encore testés à fond.
- Juste après un message (par exemple « Vue ligne »), le premier curseur éclair ne fait que fermer le message. C'est le comportement normal de NVDA.
