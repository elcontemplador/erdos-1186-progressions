# Seven overlapping windows in 198 sites

**Erdős #1186 · elcontemplador · 29 December 2026**

In a two-colouring of an interval, count a monochromatic arithmetic progression of five terms once by its start and positive step. Let $H_d$ count those with step $d$, and $T$ count those with step at most 45. A cheap window here means a consecutive 192-site interval with $T\le15$.

[Resumen en español](#resumen-en-español) · [Earlier enumeration](README.md) · [Problem](https://erdosproblemaday.com/problem/1186)

**Claim.** Suppose a 198-site word has $T\le18$ and *some* consecutive 192-site window has $T\le15$. Then its seven such windows from left to right have the profile
$$
 (14,13,13,12,13,13,14)
$$
and its full count is 22.

Start with the complete [through-15 list](README.md) at 192 sites. Every specified window has a representative in that list, up to reflection and interchange of the two colours. Try all seven positions for the window and both colours at each added site. At each extension charge exactly the new hits through step 45. No desired word is lost by stopping at cost above 18. Restore both directions and normalize the first colour to zero.

With the 10,113,328 raw inputs and [extend.c](extend.c), add the right sites first. This gives 724 leaves before restoring the two readings and removing repetitions. With the 10,113,129 distinct stored inputs, [quick18.py](quick18.py) uses the column method from [the cost-16 check](SIXTEEN.md) with the opposite extension order. Clip the cost in each byte at 19. At each step the sum before clipping is at most $19+45=64$. Each input has at most $7\cdot 2^6=448$ completions. Both computations give the same [114 readings](rows198.txt).

Direct counting gives the profile above. Every reading has $T=18$, $H_{27}=H_{46}=H_{47}=2$ and no hit at step 48 or 49. Among them the counts at step 44 are 12 through 16 with frequencies 4, 16, 32, 40 and 22. Adding one site at a specified end of these 114 readings in both possible colours gives 228 extensions. At each end the truncated counts 20, 21, 22 and 23 have frequencies 119, 41, 55 and 13.

Two consequences follow.

* Any example with **18 hits in total** at width 198 must have at least 16 hits through step 45 in **every** consecutive 192-site window. At most two of its hits can touch the removed sites in any of the seven cuts. In particular at least 14 hits would be contained in sites 7 through 192, numbered from one. Indeed deleting the first six and deleting the last six lose at most two hits each. The claim alone implies this.
* In any word of length **at least 199** with $T\le18$, every consecutive 192-site window has $T\ge16$. It suffices to check length 199 by restriction. A cheaper window lies in at least one of the two 198-site intervals. That interval would have the displayed profile, so all six shared windows are cheap. Both intervals would therefore have that profile. The window starting one place from the left of the whole word would have cost 13 according to the first profile and 14 according to the second.

Run the following to check just the returned words, regenerate them from the compressed inputs, or use a full local run of the earlier enumeration.

~~~sh
python -I -B quick18.py --list
python -I -B quick18.py
python -I -B quick18.py --library ./extend.so --folder through15
~~~

These checks settle only the indicated branch. A missing root in the earlier enumeration would compromise its completeness.

## Resumen en español

Hay otra restricción para 198. Desliza una ventana de 192 casillas desde la izquierda hasta la derecha. Hay siete posiciones posibles. Si alguna ventana tiene 15 grupos o menos al contar distancias hasta 45, y la fila completa tiene como máximo 18 en esa misma cuenta, quedan [114 filas](rows198.txt). Las siete cuentas son siempre **14, 13, 13, 12, 13, 13 y 14**. Al incluir las distancias largas, las 114 filas tienen 22 grupos. Por tanto, cualquier ejemplo con 18 en total necesita al menos 16 en cada ventana. La [comprobación](quick18.py) se puede repetir desde las filas publicadas.

La misma lista da una restricción para cualquier fila de al menos 199 casillas que tenga 18 grupos o menos al contar hasta distancia 45. Cada ventana de 192 casillas tiene al menos 16. De lo contrario, en un tramo de 199 dos recortes de 198 desplazados una casilla tendrían que mostrar el mismo perfil. La segunda ventana tendría que dar 13 y 14 a la vez. Este resultado deja abierto el mínimo exacto en 198 casillas.
