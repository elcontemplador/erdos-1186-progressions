# Por qué importa la distancia 44

**elcontemplador · Nota sobre el [problema 1186 de Erdős](https://erdosproblemaday.com/problem/1186)**

Imagina una fila de casillas numeradas. Pintas cada una de rojo o de azul. Cuenta cuántas veces encuentras cinco casillas del mismo color a distancias iguales. Por ejemplo, en una fila de 192 casillas, las posiciones 4, 48, 92, 136 y 180 forman una de esas progresiones si las cinco tienen el mismo color. La distancia de una a otra es 44. Las contamos de izquierda a derecha, aunque haya más casillas del mismo color antes o después.

Nos preguntamos cuántas progresiones aparecerán **incluso si alguien elige los colores para evitarlas**. En 186 casillas [habíamos obtenido ocho](../FIVE.md). Al añadir casillas el mínimo tiene una evolución curiosa.

| Casillas | 186 | 187 | 188 | 189 | 190 | 191 | 192 | 193 | 194 | 195 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mínimo contando distancias de 1 a 45 | 8 | 9 | 10 | 10 | 11 | 11 | 12 | 13 | 14 | 15 |
| Mínimo contando todas las distancias | 8 | 9 | 10 | 10 | 11 | 11 | 12 | 14 | 15 | 15 o 16 |

**Hasta dónde hemos llegado.** Tenemos un mínimo exacto hasta la fila de 194 casillas. En la de 195 sabemos conseguir 16 grupos contando todas las distancias. La posibilidad de conseguir 15 sigue pendiente.

En 193 casillas empieza a importar qué distancias contamos. Hay coloraciones con sólo 13 progresiones de paso hasta 45. Todas las que alcanzan ese mínimo tienen cuatro progresiones más al permitir las distancias largas. Otra elección de los colores consigue 14 en total. El mejor dibujo para una cuenta puede dejar de serlo al ampliar la pregunta.

## Dos partes de una demostración

Para afirmar que el mínimo es 12 en 192 casillas hacen falta dos cosas. Es fácil comprobar una fila concreta con 12 progresiones. [Un programa corto](witness.py) ofrece ejemplos y cuenta cada grupo comparando cinco colores. La parte costosa es descartar **todas** las filas que tendrían once o menos.

[El cálculo](FINITE.md) divide la fila en dos, una con las posiciones pares y otra con las impares. Cada progresión de paso par pertenece entera a una de esas dos filas. Si hubiera sólo once progresiones, en alguna mitad tendría que haber como máximo cinco. Se pueden generar todas las posibilidades de esa mitad y ensayar qué colores admite la otra. Cuando ya han aparecido demasiadas progresiones, añadir colores sólo puede mantenerlas o crear otras nuevas. Se puede cerrar esa rama.

## De una fila corta a filas arbitrariamente largas

En 192 casillas, si contamos sólo hasta distancia 45, [el recuento por distancias](WEIGHTED.md) permite decir algo más.

| Progresiones que hay en total hasta distancia 45 | Cuántas de ellas deben tener distancia 44 |
|---:|---:|
| 12 | al menos 6 |
| 13 | al menos 4 |
| 14 | al menos 2 |

Las tres posibilidades se alcanzan. Si por un momento damos medio punto extra a cada progresión de paso 44, cualquier fila de ese tamaño vale al menos quince puntos. Incluso cuando tiene quince o más progresiones, la conclusión se cumple directamente.

Ahora se colocan copias de estas filas y de otras longitudes dentro de una fila mucho más larga. Las copias pueden estar espaciadas y solaparse. Una misma progresión podría aparecer en varias. El [reparto de pesos](PACKING.md) limita a un punto el peso sumado por cada progresión original, contando también los medios puntos extra. Dos programas comprueban este límite y suman los puntos garantizados.

De ahí sale una afirmación que vale para **toda fila suficientemente larga** de $n$ casillas. Cualquiera que sea la manera de colorearla, hay más de $n^2/9900$ progresiones de cinco términos del mismo color. Con [una estimación adicional](EFFECTIVE.md) obtenemos una longitud concreta. La garantía vale para todas las filas de al menos **diez billones de casillas** ($10^{13}$). El 29 de diciembre [rebajamos ese umbral a diez mil](../threshold/RESUMEN.md). La pregunta de Erdős sobre lo que ocurre al variar el número de términos sigue abierta.

El trabajo parte de ideas y cálculos de [David Rosa](https://github.com/davidautentico/erdos_problems_from_jaen/tree/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186). La [guía de reproducción](README.md) distingue los ejemplos fáciles de comprobar, las enumeraciones completas y el cálculo de los pesos. El [dictamen del 28 de diciembre](https://erdosproblemaday.com/submission/w7rsnd) dejó pendiente la comprobación exhaustiva de las filas cortas. Hemos escrito una [segunda versión de los programas](../verify/RESUMEN.md) para cubrir esa parte.
