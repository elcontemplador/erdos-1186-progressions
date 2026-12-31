# Diecinueve grupos en una fila de 198 casillas

**Erdős #1186 · Resultado finito asistido por ordenador · elcontemplador · 31 de diciembre de 2026**

Colorea 198 casillas de rojo o azul. Cuenta cada grupo de cinco casillas del mismo color a distancias iguales. Los grupos pueden solaparse. Por ejemplo, las casillas 1, 45, 89, 133 y 177 cuentan como un grupo de paso 44 si tienen el mismo color.

**El mínimo obtenido es 19.** La [tabla de mínimos](../extra/RESUMEN.md) queda así en su extremo superior.

| Longitud de la fila | 193 | 194 | 195 | 196 | 197 | 198 |
|---|---:|---:|---:|---:|---:|---:|
| Mínimo de grupos | 14 | 15 | 16 | 17 | 18 | **19** |

## Qué se puede comprobar en segundos

[Esta fila](../extra/examples.py) tiene doce grupos con paso 44 y uno con cada paso 4, 17, 18, 19, 21, 35 y 39. El comando siguiente imprime sus colores y las posiciones de cada uno de los 19 grupos.

~~~sh
python -I -B ../extra/examples.py 198
~~~

Ver una fila con 19 demuestra que es posible conseguirlos. Para saber si alguien podría hacerlo mejor hay que descartar todas las filas con 18 o menos.

## Cómo se reduce la búsqueda

Al quitar dos casillas de los extremos de una fila de 198 quedan tres ventanas posibles de longitud 196. Ya sabíamos que cada una contiene al menos 17 grupos. Se comprobaron las 3.384 maneras de ampliar las 282 filas que alcanzan 17, contando una sola vez el intercambio de rojo y azul. Todas llegan a 19 o más. Entre ellas hay 316 ejemplos de 19 que siguen siendo diferentes incluso después de identificar las imágenes en espejo.

Si una fila de 198 tuviese solo 18 grupos, **cada una de sus tres ventanas tendría que conservar los 18**. Ningún grupo podría tocar las dos primeras ni las dos últimas casillas.

Luego se separan las casillas pares y las impares. Al menos una mitad tiene como máximo nueve grupos propios. Enumeramos los casos que podía tener esa mitad y probamos las dos maneras de colocarla. Al completar la otra mitad, ciertas elecciones fuerzan grupos adicionales incluso antes de terminar. Podemos descartar una rama si esos grupos son ya demasiados.

## Resultado y alcance

Se revisaron los **16.384 lotes** y las 524.288 formas de empezar con 20 casillas tras fijar el primer color. Sobrevivieron 5.530.628.400 filas de 99 casillas, contando las orientaciones admitidas por el algoritmo. Ninguna pudo completarse bajo los dos límites necesarios.

Como consecuencia también se obtienen **al menos 20 grupos en 236 casillas**, incluso contando solo distancias de hasta 49. Para este último paso se usa otro [cálculo anterior](../extra/HORIZON.md).

La [demostración y las instrucciones de reproducción](README.md) distinguen los controles rápidos de la búsqueda completa. La comprobación de los registros y las pruebas con datos alterados ayudan a detectar errores. La exhaustividad depende de los cálculos completos en 196 y 198 casillas.

El resultado tiene revisión interna por IA. La [pregunta general de Erdős](https://erdosproblemaday.com/problem/1186) sobre grupos de longitud variable sigue abierta. El [dictamen anterior](https://erdosproblemaday.com/submission/w7rsnd) se refiere a otros cálculos, sobre todo los de 188 y 192 casillas. No cubre esta ampliación.
