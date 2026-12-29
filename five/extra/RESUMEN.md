# El mínimo exacto en 195 casillas

Colorea las casillas del 1 al 195 con dos colores. Cada vez que cinco casillas del mismo color están a la misma distancia unas de otras, cuenta una progresión. Por ejemplo, 7, 51, 95, 139 y 183 forman una si las cinco son azules. Se cuenta una vez por cada inicio y cada distancia positiva.

**Siempre hay al menos 16 progresiones y se pueden conseguir exactamente 16.** Es un resultado finito del problema [#1186 de Erdős](https://erdosproblemaday.com/problem/1186), obtenido mediante enumeración exhaustiva por ordenador.

## Por qué basta buscar hasta quince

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

## Cómo se comprueba

Toda fila de 195 con $T\le15$ empieza por una de 192 con $T\le15$. Se han enumerado las filas de 192 en dos grupos de 4.096 lotes. Tras fijar una orientación y un color, y eliminar duplicados, se guardaron 10.113.129 registros. Después se recuperaron los dos sentidos y se probaron las dos opciones para cada casilla nueva. Una segunda comprobación colocó la fila de 192 en las cuatro posiciones posibles y obtuvo exactamente las mismas 456 filas.

- La [lectura rápida](README.md#3-what-the-checks-cover) comprueba las filas guardadas y sus extensiones con Python. También se puede comprobar solo la lista de 456 en unos segundos.
- La [reproducción completa](README.md#4-full-reproduction) vuelve a generar las filas de partida. Es la parte costosa y la que se necesita para descartar que falte alguna.
- Una [búsqueda anterior](../long/SHIELD.md) separa los casos según el coste de las cuatro ventanas de 192 y también excluye el total de 15.

La [pregunta general](../../EN_RESUMEN.md) sigue abierta. Son comprobaciones del equipo autor con revisión adversarial interna por IA. Este cálculo adicional carece por ahora de dictamen externo.
