# NVTable

Entender bien las tablas, con voz **y** pantalla braille, en la web, en Word y en Excel.

## La idea en una frase

En la pantalla braille falta espacio y en la voz falta tiempo. Por eso se decide **por separado** para cada una si aparecen los encabezados y la posición: **desactivado**, **al cambiar** o **siempre**.

## Las teclas

| Tecla | Qué ocurre |
|---|---|
| NVDA+Alt+B | Cambiar la vista braille: **celda → fila → columna** |
| NVDA+Alt+Mayús+B | Encabezados en la pantalla braille: al cambiar → siempre → desactivado |
| NVDA+Alt+W | **¿Dónde estoy?** Todos los encabezados, la posición y el contenido (en Excel también la fórmula). Dos veces: leerlo en una ventana. |
| NVDA+Alt+F | Excel: anunciar la fórmula de la celda. Dos veces: leerla en una ventana. |

Todas las teclas se pueden cambiar en menú NVDA → Preferencias → Gestos de entrada → NVTable.

Para moverse se usan las teclas habituales de NVDA:

- Ctrl+Alt+flechas en la web y en Word
- Flechas en Excel

## Qué muestra la pantalla braille

Ejemplo: tabla de notas, celda «Ben» / «Mates» con el valor 4.

| Vista | Pantalla braille | Cómo se lee |
|---|---|---|
| Celda, encabezados siempre | `f3c2 Ben Mates: 4` | Fila 3, columna 2, encabezado de fila Ben, de columna Mates, contenido 4 |
| Celda, al cambiar, tras bajar | `Ben: 4` | Solo el nuevo encabezado de fila; la columna no ha cambiado |
| Fila | `Ben: 4 \| 2 \| 2` | Primero el encabezado de fila y luego todos los valores. El cursor (puntos 7 y 8) está al principio de la celda actual. |
| Columna | `Mates: 2 \| 4 \| 1` | Primero el encabezado de columna y luego todos los valores |
| Excel con fórmula | `E3 Ben Total: 8 =SUMA(B3:D3)` | La fórmula va detrás del resultado |

- Los dos puntos separan los encabezados del contenido.
- Las celdas se separan con una barra vertical con un espacio antes y otro después. Se puede cambiar.

**Teclas de routing:** en la vista de fila o de columna, la tecla situada sobre un valor salta directamente a esa celda.

## Perfiles

Menú NVDA → Preferencias → Opciones → categoría **NVTable**.

| Perfil | Voz | Pantalla braille |
|---|---|---|
| **Aprendizaje** (predeterminado) | Encabezados al cambiar, posición al cambiar | Encabezados **siempre**, posición siempre |
| **Fluido** | Encabezados al cambiar, posición solo sin encabezados | Encabezados **al cambiar**, posición solo sin encabezados |
| **Personalizado** | Encabezado de fila, de columna y coordenadas, cada uno por separado | igual |

Más opciones en esta página:

- Excel: mostrar la fórmula en la pantalla braille
- Separador entre celdas (barra vertical, puntos 4-5-6, espacios)
- Deducir los encabezados cuando no estén marcados

NVDA+Alt+Mayús+B pasa automáticamente a «Personalizado».

## De dónde saca NVTable los encabezados

| Dónde | Seguro | Deducido |
|---|---|---|
| Web | celdas de encabezado reales de la página | tablas sin ellas: primera fila o columna, si solo tiene texto y el resto tiene números |
| Word | fila de encabezado, encabezados fijados con NVDA+Mayús+C/R (en las pruebas no llegaron en documentos de Word recientes) | como en la web |
| Excel | encabezados fijados con NVDA+Mayús+C/R, una **tabla de Excel** (Insertar → Tabla), **fila o columna inmovilizada** | primera fila o columna del área de datos, si solo tiene texto y el resto tiene números |

En Excel los encabezados detectados también se **anuncian por voz**. En la web y en Word, los deducidos solo aparecen en braille y en «¿Dónde estoy?».

## Informar de un problema

Menú NVDA → Herramientas → **NVTable: informar de un problema**. Describa lo ocurrido y pulse **Enviar**. Puede indicar un correo para preguntas. Se envían las versiones del complemento, NVDA y Windows, el idioma, la línea braille y el sintetizador. Los errores del registro de NVDA solo se incluyen si marca la casilla. Puede asignar una tecla en Gestos de entrada → NVTable.

## Idiomas

NVTable está en español, alemán, inglés, francés e italiano y sigue el idioma configurado en NVDA. Con cualquier otro idioma se usa el inglés.

## Límites conocidos (versión 0.2)

- Excel solo con el soporte estándar de NVDA. La opción «Usar UIA para Excel» debe estar desactivada (así viene).
- Filas o columnas largas: como máximo 50 celdas en la vista.
- Las celdas combinadas y las tablas anidadas aún no se han probado a fondo.
- Justo después de un mensaje (por ejemplo «Vista de fila»), la primera tecla de routing solo cierra el mensaje. Es el comportamiento normal de NVDA.
