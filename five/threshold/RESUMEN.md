# Diez mil casillas bastan para la garantía de cinco términos

**elcontemplador · 29 de diciembre de 2026 · [Prueba y programas](README.md) · [El papel de la distancia 44](../long/RESUMEN.md) · [Comprobación de filas cortas](../verify/RESUMEN.md)**

Colorea una fila de $n$ casillas como quieras, con dos colores. Busca grupos de cinco casillas del mismo color a distancias iguales. Cuenta cada grupo una vez, de izquierda a derecha.

Si $n\ge10\,000$, la cuenta supera $n^2/9900$. En particular, en una fila de 10.000 casillas están garantizados **al menos 10.102 grupos**. Para cualquier fila de al menos 186 casillas obtenemos también la garantía de más de $n^2/12\,500$ grupos.

La primera prueba daba el mismo umbral de cantidad, $n^2/9900$, para filas de al menos diez billones de casillas. Ahora podemos empezar en diez mil. Lo que hemos dividido por mil millones es la longitud suficiente para aplicar la garantía. No sabemos cuál es la primera longitud a partir de la que se cumple siempre.

## Dos ideas para acortar la fila

La prueba anterior usaba filas cortas dentro de una larga. Como un grupo de cinco puede aparecer en muchas de ellas, hay que repartir el peso de sus apariciones para que nunca sume más de uno. Seguimos usando las mismas ocho propiedades de las filas cortas.

**Una cuenta buena se puede conservar.** Si ya hemos garantizado un número de grupos en las primeras 400 casillas de una fila, añadir otra casilla conserva esos grupos. También se puede elegir un reparto nuevo para la fila más larga. En cada longitud nos quedamos con la mejor garantía que hemos conseguido hasta ese momento. Añadimos además tres repartos para las filas muy largas.

**Podemos cubrir intervalos enteros de una vez.** En 10.000 casillas basta garantizar 10.102 grupos. Al sumar los pesos obtenemos algo más de 10.416,67. Esa misma cifra vale en una fila con casillas adicionales y basta para superar $n^2/9900$ hasta llegar a 10.155 casillas inclusive. El programa empieza la siguiente cuenta en 10.156 y repite el procedimiento.

Con 3.218 tramos comprobamos todos los tamaños desde diez mil hasta cuatro mil millones. Antes de que termine el último tramo entra en juego una estimación matemática que vale de ahí en adelante. Esta estimación se fija en la suma de las distancias que intervienen en el reparto. Dos programas distintos reconstruyeron las cuentas.

## Qué alcance tiene

Para filas que crecen sin límite también mejora un poco el coeficiente garantizado. Supera $1/9820$. En esta parte aprovechamos que el número de grupos que contamos en cada cadena es entero. Si en una cadena la prueba garantiza, por ejemplo, 25,2 grupos, podemos contar al menos 26. Antes de sumar hay que asegurarse de que un grupo real no pertenece a dos de esas cuentas.

El problema de Erdős pregunta qué ocurre cuando va aumentando el número de términos de los grupos. Esa pregunta sigue abierta. Los resultados de esta nota son para **cinco términos**. Usan cálculos exhaustivos sobre filas cortas. La [revisión externa anterior](https://erdosproblemaday.com/submission/w7rsnd) se refería a la versión que empezaba en diez billones de casillas. La nueva comprobación se hizo dentro del proyecto con programas y revisiones independientes de la misma familia de IA.
