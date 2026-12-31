# Cuántos grupos son inevitables desde 177 hasta 198 casillas

Colorea una fila de casillas de rojo o azul. Cuenta cada grupo de cinco del mismo color a distancias iguales. Una progresión queda determinada por su casilla inicial y su distancia positiva. **Con 195 casillas el mínimo es 16, con 196 sube a 17, con 197 a 18 y con [198 a 19](../width198/RESUMEN.md).**

| Casillas | 177 | 178 | 179 | 180 | 181 | 182 | 183 | 184 | 185 | 186 | 187 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mínimo | 0 | 1 | 2 | 3 | 4 | 4 | 5 | 5 | 6 | 8 | 9 |

| Casillas | 188 | 189 | 190 | 191 | 192 | 193 | 194 | 195 | 196 | 197 | 198 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mínimo | 10 | 10 | 11 | 11 | 12 | 14 | 15 | 16 | 17 | 18 | 19 |

## Cómo comprobar los ejemplos

Bastan [cuatro filas de colores](examples.py) para dar ejemplos de todas las longitudes de la tabla. El programa usa una parte de cada fila y enumera los grupos por sus extremos. Las dos primeras filas de colores son de David Rosa, cuyos [resultados hasta 185](EARLY.md) hemos reproducido. Los casos de 186 a 194 se explican en la [nota sobre la distancia 44](../long/RESUMEN.md) y en la [segunda comprobación](../verify/RESUMEN.md). El primer comando cuenta los grupos de los 22 ejemplos. El segundo muestra los grupos del ejemplo de 198 casillas, numeradas desde 1.

~~~sh
python -I -B examples.py
python -I -B examples.py 198
~~~

Ver una fila con 18 grupos demuestra que se pueden conseguir 18. Para demostrar que son inevitables hay que descartar todas las filas que tengan menos. Esa segunda parte requiere las búsquedas. En 198 casillas el programa muestra una fila de 19.

## De 196 a 198

Denotamos por $T$ el número de grupos con distancias hasta 45. Si una fila tiene como máximo 17 grupos en total, también debe cumplir $T\le17$. El recíproco puede fallar. Contamos como una sola fila las dos formas de intercambiar rojo y azul y conservamos ambos sentidos de lectura.

- **196 casillas.** Al pedir $T\le16$ quedan [342 filas](SIXTEEN.md). Al contar todas las distancias cada una tiene 20 grupos. Se descarta así un total de 16 o menos. Hay ejemplos con 17.
- **197 casillas.** Al pedir $T\le17$ en 196 casillas quedan [42.290 filas](SEVENTEEN.md). Se añaden los dos posibles colores al final de cada una. Solo 228 extensiones conservan $T\le17$. Cada una tiene 21 grupos al contar todas las distancias. Hay otras coloraciones que alcanzan 18.
- **198 casillas.** Ninguna de las 228 se puede alargar conservando $T\le17$. Las 282 filas que alcanzan 17 en total en 196 casillas tampoco pueden formar parte de un ejemplo de 18 en 198. Se han probado las 3.384 maneras de añadirles dos colores por uno u otro extremo. Por tanto, en un ejemplo de 18 los 18 grupos tendrían que evitar las dos primeras y las dos últimas casillas. La [búsqueda por paridades](../width198/RESUMEN.md) descarta todos esos candidatos.

Hay otra restricción para 198. Desliza una ventana de 192 casillas desde la izquierda hasta la derecha. Hay siete posiciones posibles. Si alguna ventana tiene 15 grupos o menos al contar distancias hasta 45, y la fila completa tiene como máximo 18 en esa misma cuenta, quedan [114 filas](rows198.txt). Las siete cuentas son siempre **14, 13, 13, 12, 13, 13 y 14**. Al incluir las distancias largas, las 114 filas tienen 22 grupos. Por tanto, cualquier ejemplo con 18 en total necesita al menos 16 en cada ventana. La [comprobación](PROFILE.md) se puede repetir desde las filas publicadas.

Estas clasificaciones se utilizan en la [demostración para filas largas](../sharp/RESUMEN.md). La pregunta de Erdős para grupos de longitud variable sigue abierta.

## El paso a 195 casillas

**En 195 casillas siempre hay al menos 16 progresiones y se pueden conseguir exactamente 16.** Es un resultado finito del problema [#1186 de Erdős](https://erdosproblemaday.com/problem/1186), obtenido mediante enumeración exhaustiva por ordenador.

### Por qué basta buscar hasta quince

Primero se cuentan solo las progresiones de distancia 1 a 45. Denotamos este número por $T$. En una fila de 195 casillas las únicas distancias que se dejan fuera son 46, 47 y 48.

Cualquier coloración con 15 progresiones o menos en total tendría también $T\le15$. Al buscar todas las filas que cumplen esa condición quedan [456](rows195.txt), identificando dos filas si una resulta de intercambiar los colores de la otra. Las 456 tienen una peculiaridad en común.

| Distancia | Progresiones en cada fila |
|---|---:|
| De 1 a 45 en conjunto | 15 |
| 46 | 2 |
| 47 | 2 |
| 48 | 0 |
| **Total** | **19** |

Esto descarta 15 en el recuento completo. Para cerrar la otra mitad de la demostración, el [ejemplo de 16](cross195.py) tiene trece progresiones de distancia 44 y una de cada distancia 9, 27 y 37. Ese ejemplo ya tiene 16 en el recuento corto, por lo que queda fuera de las 456.

### Cómo se comprueba

Toda fila de 195 con $T\le15$ empieza por una de 192 con $T\le15$. Se han enumerado las filas de 192 en dos grupos de 4.096 lotes. Tras fijar una orientación y un color, y eliminar duplicados, se guardaron 10.113.129 registros. Después se recuperaron los dos sentidos y se probaron las dos opciones para cada casilla nueva. Una segunda comprobación colocó la fila de 192 en las cuatro posiciones posibles y obtuvo exactamente las mismas 456 filas.

- La [lectura rápida](README.md#3-what-the-checks-cover) comprueba las filas guardadas y sus extensiones con Python. También se puede comprobar solo la lista de 456 en unos segundos.
- La [reproducción completa](README.md#4-full-reproduction) vuelve a generar las filas de partida. Es la parte costosa y la que se necesita para descartar que falte alguna.
- Una [búsqueda anterior](../long/SHIELD.md) separa los casos según el coste de las cuatro ventanas de 192 y también excluye el total de 15.

La [pregunta general](../../EN_RESUMEN.md) sigue abierta. Los cálculos de 195 a 198 se han sometido a revisión adversarial interna por IA y carecen por ahora de dictamen externo.
