# Cuántas progresiones de un mismo color son inevitables

**Problema 1186 de Erdős · elcontemplador**

Imagina que pintas de rojo o azul los números del 1 al 9. Buscas tres
números del mismo color a igual distancia, como 2, 5 y 8. Puedes intentar
evitarlos, pero cualquiera de las 512 formas de pintar la lista deja al
menos un trío. Con ocho números todavía hay formas de evitar todos.

¿Qué ocurre si la lista es muy larga y queremos grupos de cuatro,
cinco o más números? Para una longitud fija $k$, llamamos $A(n;k)$
al mínimo de grupos de $k$ términos en una lista de longitud $n$.
La proporción que nos interesa se mide dividiendo esa cuenta entre $n^2$
y tomando el límite inferior. Se suele llamar $\delta_k$.

## Cómo aprovechar una lista pequeña

Si sabemos que al pintar una lista de longitud $m$ aparecen al menos
ciertos grupos, podemos buscar muchas copias de esa lista dentro
de una mucho mayor. La copia puede avanzar de dos en dos, de tres
en tres o con cualquier otro paso. Una misma progresión podría quedar
dentro de varias copias. Contarla varias veces daría una garantía falsa.

David Rosa ya había explicado en [su nota sobre los extremos](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/endpoints.md)
cómo mejorar la [primera fórmula](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md) agrupando las listas en
bloques. Aprovechamos esa mejora. Cuando dos pasos
distintos podrían contar la misma progresión, repartimos entre ellos
un presupuesto de una unidad. Usamos el orden de unos relojes aleatorios
para demostrar que la suma de las partes nunca excede la unidad.

Algunos órdenes de los relojes dejaban presupuesto sin utilizar. Al
intercambiar dos vecinos, podemos recuperar una parte. El punto delicado
es que un orden fallido puede venir de dos intercambios diferentes.
La demostración asigna a cada uno su parte.

## Qué se gana y qué queda pendiente

En el régimen en que $m$ es cada vez mayor en proporción a $k$, el
coeficiente que obtuvo Rosa con los bloques pasa de aproximadamente
**2,013 a más de 2,45** gracias al reparto con relojes. Es una mejora
de alrededor del **22 %** en la garantía matemática. Las progresiones
que hay en una lista concreta siguen siendo las mismas.

El [dictamen público de Erdős Problem a Day](https://erdosproblemaday.com/submission/h1m1fz)
del 26 de diciembre de 2026 confirma esta desigualdad general. Dos
revisores de IA comprobaron la prueba por separado y nos señalaron
que habíamos comparado con la primera versión de Rosa, que daba
1,2238. Corregimos la atribución y la comparación. El caso de cuatro
términos quedó fuera de esa revisión.

Seguimos sin determinar cómo disminuye $\delta_k$ al aumentar $k$.
El [argumento completo](PACKING.md) indica cuáles son los pasos
teóricos, y el [código](packing_check.py) permite comprobar el factor.
Los [controles](controls.py) incluyen las 512 coloraciones del ejemplo.

## Otra manera de repartir la cuenta

En la [prueba con cuatro primos](labels/FOUR_LABELS.md) nos fijamos en los factores
primos del paso de cada copia. Seleccionamos las copias con hasta
cuatro factores de cierto tamaño y usamos sus logaritmos como pesos.
La pregunta clave es cuánto podemos asignarles en total si varias
copias cuentan la misma progresión.

Imagina que hay un reparto que se pasa del presupuesto. Elegimos el
que más se pasa y, si hay empate, el que usa menos participantes. En ese
caso cualquier pareja de participantes tiene que aparecer junta en algún
grupo. De lo contrario podríamos reunir el peso de los dos en uno solo.
El argumento algebraico descarta los repartos con doce participantes
o más. Cuando hay entre cinco y once, dos programas han explorado todas las
opciones necesarias siguiendo rutas distintas y tampoco queda ningún
caso posible.

Con ese control la constante supera **2,72779**, una mejora de alrededor
del **35 %** frente al valor de 2,013 de Rosa. Una [prueba más corta](labels/PAIRS.md)
llega a **2,5627** sin la búsqueda de familias pequeñas. Las dos pruebas
han pasado controles internos. El dictamen enlazado arriba se refiere
a la prueba anterior de 2,45.

## Cómo quitar el límite de cuatro primos

Con la [nueva demostración](rank/README.md) podemos empezar con
cualquier límite fijo de primos y luego ir aumentándolo. El coeficiente
supera **2,866035**. Es una mejora aproximada del **42 %** respecto a los
2,013 de Rosa. Este porcentaje compara dos garantías teóricas.

El paso decisivo consiste en estudiar qué pasa cuando movemos un poco
el peso de unos participantes a otros en un reparto óptimo. Si un
cambio pequeño en cualquier dirección lo empeora o lo mantiene,
las relaciones entre los grupos quedan muy restringidas. Concluimos
que, entre los repartos óptimos, siempre hay uno que concentra todo el
peso en un único grupo, a partes iguales. Así podemos demostrar el
límite del presupuesto sin enumerar las familias pequeñas.

La [prueba de ese paso](rank/RANK.md) es algebraica. El [programa](rank/rank_check.py)
solo se usa para comprobar la cifra decimal. Esta ampliación ha pasado
la revisión interna. El dictamen externo enlazado arriba sigue
correspondiendo a la primera prueba, la de 2,45.

## Cuándo podemos redondear hacia arriba

Imagina que hay una unidad de espacio libre. En una lista hay tres
piezas que ocupan 0,49, 0,60 y 0,71. Quitar dos piezas y sustituirlas
por otras del mismo tamaño total exigiría más de una unidad libre.
Así que una lista que compita con ella solo puede cambiar una pieza.
Puede sustituirla por varias pequeñas que, juntas, ocupen lo mismo.

Esa observación nos permite [aumentar algunos pesos](weights/ROUND.md)
sin contar dos veces una progresión. Además, podemos [ajustar el peso
de cada primo](weights/POWERS.md) según el grupo en el que aparece.

La [nueva garantía](weights/README.md) supera **2,961879**, alrededor
de un **47 %** por encima de los 2,013 de Rosa. Hemos contrastado
el [cálculo exacto](weights/check.py) con un [segundo programa](weights/audit.py).
El dictamen público de 2,45 sigue cubriendo solo la primera prueba.
La pregunta de Erdős continúa abierta.

## Cuando se pueden cambiar dos piezas

Ahora imagina piezas de 0,30, 0,45 y 0,80. Con una unidad libre
podemos sustituir las dos primeras a la vez. Si cambiamos la tercera,
las otras dos tienen que quedarse. Es la única pareja que cabe junta.
La [nueva prueba](pairs/README.md) estudia por separado todas las
sustituciones que pueden competir por esa unidad.

Dividimos los tamaños de las dos primeras piezas en intervalos de una
milésima. En cada rectángulo calculamos un reparto que sirve para
**todos** los tamaños de ese rectángulo, incluidos los menos favorables.
De los 162.050 rectángulos estudiados, 154.206 mejoran la estimación.
La suma sube el coeficiente por encima de **3,00139**, alrededor de
un **49 %** sobre la referencia de 2,013. Seguimos teniendo el mismo
factor logarítmico en el denominador.

Un [segundo programa](pairs/audit.py) vuelve a comprobar los pesos
propuestos por el [primero](pairs/check.py) por otro camino.
El 27 de diciembre [Erdős Problem a Day](https://erdosproblemaday.com/submission/vq86mr)
cambió el dictamen de **PARTIAL** a **VERIFIED** para la cota de 3,00139.
Su revisor de IA leyó la demostración, ejecutó ambos programas y calculó
por otro camino los 89 valores de la [tabla de partida](weights/TABLE.md).
En los 89 coincidieron las 13 cifras significativas que publicamos.
La [guía](pairs/MAP.md) enlaza cada desigualdad con su comprobación.

## Cuándo podemos ajustar más los pesos

El margen para dar más peso a un primo depende de los otros primos
que lo acompañan. Hemos encontrado una [regla](weights/RANGE.md) para
ampliar ese margen sin que la suma de las partes supere una unidad.
Incluso podemos [quitar el límite al exponente](weights/TWO.md) cuando
los grupos solo tienen dos tamaños distintos.

Al usar la regla en [la fórmula general](weights/FLEXIBLE.md), la
garantía pasa de más de 3,00139 a más de **3,0022**. Dos cálculos con
fracciones han coincidido en el incremento. La mejora es pequeña.
El dictamen público de 3,00139 es anterior a esta ampliación.
El problema general sigue abierto. Las pruebas para cuatro y cinco términos
quedan fuera de este dictamen.

## Una segunda cuenta, para cuatro números

Ahora buscamos grupos como 2, 5, 8 y 11. Para una lista muy larga, la
[segunda prueba](four/FOUR.md) garantiza más de $n^2/174$ grupos si
la lista tiene $n$ números. La cota anterior que usamos de referencia
era $n^2/300$. Ambas garantías se entienden para listas suficientemente
largas. No sabemos a partir de qué tamaño se cumple la nueva garantía.

La idea es anotar los costes en varias listas y pasar una parte del
coste de una lista a otra cuando comparten posiciones. Al sumar todo,
cada traspaso se cancela. Es una manera de aprovechar que los mismos
números tienen que conservar su color en todas las listas.

Dos programas comprobaron el resultado con recuentos distintos. Un
tercero revisó ejemplos pequeños de uno en uno y detectó 38 errores
introducidos de forma deliberada. Son controles internos con IA.

## Cinco números del mismo color en una lista de 186

Si pintas del 1 al 186 con dos colores, **siempre hay al menos ocho**
grupos de cinco números del mismo color e igualmente espaciados.
Se cuentan también los grupos que comparten números. David Rosa ya
había encontrado una forma de pintar la lista con exactamente ocho.
La parte que faltaba era descartar cualquier forma de conseguir siete.

Hicimos dos búsquedas. Una iba poniendo colores desde un extremo de la
lista y la otra empezaba en el centro. Al comparar ambas, coincidieron
una por una en más de 14 millones de configuraciones de una de las dos
mitades, la de los índices pares. Las dos descartaron el siete.

Al usar muchas listas de 186 dentro de una lista más larga, el mismo
grupo puede aparecer varias veces. [La prueba](five/FIVE.md) explica
cómo repartir el peso de cada copia sin contar de más. Para todo
tamaño suficientemente grande, el número de grupos supera 0,000055680
veces el cuadrado de la longitud. El apartado siguiente recoge los umbrales
que se han obtenido después. Esta parte es posterior al dictamen
externo sobre la desigualdad general.

## Qué aporta la distancia 44

Al ampliar la lista encontramos una regularidad. En 192 posiciones son inevitables doce grupos si sólo miramos los pasos hasta 45. Cuando hay exactamente doce, al menos seis de ellos tienen paso 44. El [resumen con ejemplos](five/long/RESUMEN.md) explica cómo usar esta información al contar grupos en filas mucho más largas.

La [primera prueba](five/long/EFFECTIVE.md) garantizaba más de $n^2/9900$ grupos a partir de diez billones de casillas. Una [mejora posterior](five/threshold/RESUMEN.md) redujo la longitud necesaria a 10.000. La [nueva demostración](five/sharp/RESUMEN.md) llega hasta **181**, la primera longitud posible. En 180 casillas existe una fila con sólo tres grupos. Desde 10.000 casillas la cuenta ya supera $n^2/8600$.

En [195, 196 y 197 casillas](five/extra/RESUMEN.md) los mínimos son exactamente 16, 17 y 18. La [búsqueda en 198 casillas](five/width198/RESUMEN.md) da un mínimo de **19**. Se pueden contar los grupos de los [ejemplos](five/extra/examples.py) en un instante. La parte costosa de la prueba es descartar todas las filas que los mejorarían. Para cinco términos, la nueva cota del límite inferior supera $1/8263$. Sigue pendiente la cuestión de Erdős al aumentar el número de términos.

El [dictamen sobre cinco términos](https://erdosproblemaday.com/submission/w7rsnd) fue **parcial**. El revisor comprobó el reparto de pesos, el umbral y los ejemplos. Quedaba por comprobar la cobertura de las búsquedas. El [segundo cálculo](five/verify/RESUMEN.md) permite contar en segundos todas las filas guardadas y repetir desde cero la parte más costosa por lotes. Las ampliaciones posteriores se han revisado internamente con IA y quedan fuera de ese dictamen.
