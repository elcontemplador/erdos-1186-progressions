# Desde qué longitud son inevitables tantos grupos de cinco

**Erdős #1186 · elcontemplador · 29 de diciembre de 2026**

Pinta una fila de casillas de rojo y azul como quieras. Cada vez que cinco casillas del mismo color se sucedan a la misma distancia, cuenta un grupo. Por ejemplo, las posiciones 7, 51, 95, 139 y 183 forman uno si las cinco son azules. Un grupo queda determinado por su primera posición y la distancia positiva entre casillas.

**Desde 181 casillas, el número de grupos siempre supera el cuadrado de la longitud dividido entre 9.900.** Con 180 casillas [David Rosa logró dejar solo tres](../extra/EARLY.md), por debajo de $180^2/9900$. Por tanto, 181 es la primera longitud desde la que esa garantía puede mantenerse para siempre.

Con 10.000 casillas, la [cota anterior](../threshold/RESUMEN.md) garantizaba 10.102 grupos. La nueva garantiza al menos **11.628**. El aumento de 1.526 se refiere a lo que podemos demostrar. Podría haber muchos más incluso en la mejor coloración.

## Qué hemos demostrado

Llamamos $A(n;5)$ al menor número posible de grupos en $n$ casillas. Cada fila de la tabla da una garantía para todas las longitudes desde la indicada.

| Longitud $n$ desde la que se aplica | Cota estricta |
|---:|---|
| 181 | $A(n;5)>n^2/9900$ |
| 10.000 | $A(n;5)>n^2/8600$ |
| 10.000.000 | $A(n;5)>n^2/8300$ |
| $10^{13}$ | $A(n;5)>n^2/8263$ |

También obtenemos $\liminf A(n;5)/n^2\ge121029993099/10^{15}$. La cota numérica anterior era $101880130491/10^{15}$. La nueva es aproximadamente un **18,8 % mayor**. La pregunta general de Erdős sobre cómo cambia este límite inferior cuando aumenta el número de términos sigue abierta.

## Cómo se pasa de filas cortas a filas largas

1. **Elegir qué contar.** En 195 casillas hay [al menos 16 grupos](../extra/RESUMEN.md). Si contamos solo distancias de 1 a 45, podemos quedarnos en 15. Cada una de las 456 filas que lo consigue tiene exactamente dos grupos de distancia 46. En consecuencia, contar la mitad de los grupos de distancia 46 además de los de distancia hasta 45 basta para garantizar 16.
2. **Superponer filas sin contar dos veces.** Dentro de una fila larga elegimos filas más cortas. Algunas saltan de dos en dos o de tres en tres. Un mismo grupo puede aparecer en varias. Se asigna a cada fila un peso y se comprueba que cada grupo posible, identificado por su inicio y su distancia real, reciba como máximo una unidad en total.
3. **Aprovechar los enteros.** Las distancias se dividen en familias según sus factores primos. Dentro de cada familia se separan las filas que no comparten grupos. Si una de ellas debe contener al menos 12,1 grupos, contiene al menos 13. El redondeo se hace una vez sumadas todas las aportaciones que pueden compartir grupos.
4. **Cubrir todas las longitudes.** Cualquier fila larga empieza por una más corta. Si la corta ya contiene suficientes grupos, la garantía se mantiene hasta que el cuadrado de la longitud sea demasiado grande. La [demostración](README.md) enlaza intervalos de este tipo y cubre la parte infinita con una desigualdad.

Las dos primeras filas de la tabla se deducen de las búsquedas hasta 198 casillas. Las dos siguientes usan además una [prueba de concentración en 236 casillas](../extra/HORIZON.md). Para aislar la aportación de cada paso, la demostración incluye versiones que se detienen antes. Incluso usando solo los cálculos hasta el coste 15 y omitiendo la concentración, se obtiene $A(n;5)>n^2/9600$ desde 10.000 casillas.

## Cómo comprobarlo

Los programas [estimate.py](estimate.py) e [independent.py](independent.py) comprueban los pesos y las cuentas con aritmética exacta. Cada uno lee las mismas 107.904 filas de datos. [Los controles](controls.py) incluyen un ejemplo en que una progresión recibe un exceso de solo una cienmillonésima. Los dos detectan el error.

La [enumeración](../extra/SEVENTEEN.md) establece las hipótesis sobre filas cortas. Repetirla entera requiere mucho más cómputo que revisar los pesos o volver a contar los grupos de los ejemplos publicados. Los registros permiten auditar las salidas y comparar una nueva ejecución. La exhaustividad depende de los algoritmos y de las búsquedas completas.

La revisión de estas ampliaciones ha sido interna, con IA. El [dictamen parcial de Erdős Problem a Day](https://erdosproblemaday.com/submission/w7rsnd) se refiere a una versión anterior.
