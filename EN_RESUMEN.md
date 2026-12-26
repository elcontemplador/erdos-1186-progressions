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

Partimos del trabajo de [David Rosa](https://github.com/davidautentico/erdos_problems_from_jaen/blob/c46b3478ad84390fcd69f9fd6eab1264d64cee85/problems/1186/proofs/windows.md).
Para cada paso formamos bloques que no se solapan. Cuando dos pasos
distintos podrían contar la misma progresión, repartimos entre ellos
un presupuesto de una unidad. Usamos el orden de unos relojes aleatorios
para demostrar que la suma de las partes nunca excede la unidad.

Algunos órdenes de los relojes dejaban presupuesto sin utilizar. Al
intercambiar dos vecinos, podemos recuperar una parte. El punto delicado
es que un orden fallido puede venir de dos intercambios diferentes.
La demostración asigna a cada uno su parte.

## Qué se gana y qué queda pendiente

En el régimen en que $m$ es cada vez mayor en proporción a $k$, el
factor de la fórmula de Rosa pasa de aproximadamente **1,2238 a más
de 2,45**. Con el mismo dato inicial podemos garantizar algo más del
doble mediante esa fórmula. La mejora afecta a la garantía matemática.
Las progresiones que hay en una lista concreta siguen siendo las mismas.

Seguimos sin determinar cómo disminuye $\delta_k$ al aumentar $k$.
El [argumento completo](PACKING.md) indica cuáles son los pasos
teóricos, y el [código](packing_check.py) permite comprobar el factor.
Los [controles](controls.py) incluyen las 512 coloraciones del ejemplo.
