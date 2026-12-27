# Base integrals for the two-label bound

[Download the CSV](terms.csv) · [Definitions](INTEGRALS.md) · [Independent quadrature](QUADRATURE.md) · [Pair audit](../pairs/MAP.md)

All 89 entries include the factorials and other prefactors in §§3–4 of the definitions. They precede multiplication by $\zeta(2)e^{-\gamma}$. Entries are rounded to the nearest 13 significant figures. An empty field means the term is absent. Use the unrounded integrals for totals.

One normalization check concerns $k=2$. With no middle coordinates the strip contributes $\int_1^2(2-T)\,dT/T=2\log 2-1$. Summing **all** middle counts supplies the factor $T$ on this strip, so the entry in the table is $L_2=\int_1^2(2-T)\,dT=1/2$.

## Checksums

Both coefficient totals below use the lower bound $R_*$ at $M=2048$ from [the calculation](quadrature.py). Using the full series for $R$ would give a base coefficient of about $2.961879135008$.

| Quantity | Value rounded to 16 decimal places |
|---|---:|
| $\sum_{k=2}^{13} L_k$ | 0.8981349390781853 |
| $\sum_{k=3}^{13}\sum_{\ell=0}^6 H_{k,\ell}$ | 0.2070933509416490 |
| $R_*$, the lower expression for $R$ at $M=2048$ | 1.1017824582942318 |
| $S=1+R_*+\sum L+\sum H$ | 3.2070107483140661 |
| $C=\zeta(2)e^{-\gamma}$ | 0.9235638316741814 |
| $CS$ | 2.9618791349332226 |
| $C(S+4278509242099534/10^{17})$ | 3.0013938988280910 |

Here $R_*=\tfrac12+\sum_{i=1}^{2048}\log(1+1/i)/(i+2)+1/2050+1/(4\cdot2051^2)$. These are finite expressions. The [rational certificate](check.py) also rounds down individual logarithms, moments with their signs, and constants in the final bound. Its guaranteed lower bound is slightly smaller.

## Strip and first three columns

| $k$ | $L_k$ | $H_{k,0}$ | $H_{k,1}$ | $H_{k,2}$ |
|---:|---:|---:|---:|---:|
| 2 | 5.000000000000e-01 | — | — | — |
| 3 | 3.166666666667e-01 | 7.459298648674e-02 | 7.958637790690e-03 | 3.874920029499e-04 |
| 4 | 7.222222222222e-02 | 6.876969704563e-02 | 1.265781654909e-02 | 1.082112304296e-03 |
| 5 | 8.581349206349e-03 | 2.417842779710e-02 | 6.988413610497e-03 | 8.876030018307e-04 |
| 6 | 6.316137566138e-04 | 5.116416949708e-03 | 2.224462060721e-03 | 3.907836088535e-04 |
| 7 | 3.187463256908e-05 | 7.990022800776e-04 | 5.003655720860e-04 | 1.158170389214e-04 |
| 8 | 1.178403460149e-06 | 1.025596251000e-04 | 8.822125751080e-05 | 2.589651181386e-05 |
| 9 | 3.342393647040e-08 | 1.144550142567e-05 | 1.292627062291e-05 | 4.666107793286e-06 |
| 10 | 7.523640795429e-10 | 1.142402370183e-06 | 1.630881079713e-06 | 7.062993778032e-07 |
| 11 | 1.379091631609e-11 | 1.035424814098e-07 | 1.813518398919e-07 | 9.237931527584e-08 |
| 12 | 2.100648106046e-13 | 8.604097869814e-09 | 1.806611530758e-08 | 1.065282758056e-08 |
| 13 | 2.702862633082e-15 | 6.602362251765e-10 | 1.632053000721e-09 | 1.099547599775e-09 |

## Remaining columns

| $k$ | $H_{k,3}$ | $H_{k,4}$ | $H_{k,5}$ | $H_{k,6}$ |
|---:|---:|---:|---:|---:|
| 3 | 1.082033599220e-05 | 1.960836694161e-07 | 2.493626448549e-09 | 2.349125016086e-11 |
| 4 | 5.363199255180e-05 | 1.744426228116e-06 | 4.024347501342e-08 | 6.942864193895e-10 |
| 5 | 6.367854275187e-05 | 2.959221299996e-06 | 9.691775451254e-08 | 2.367565381719e-09 |
| 6 | 3.746375691617e-05 | 2.285017521250e-06 | 9.719929618533e-08 | 3.064361735743e-09 |
| 7 | 1.413636142478e-05 | 1.078166290196e-06 | 5.672661258926e-08 | 2.196321303752e-09 |
| 8 | 3.888006915154e-06 | 3.588254954784e-07 | 2.261296808101e-08 | 1.041459343500e-09 |
| 9 | 8.393882644702e-07 | 9.149644739542e-08 | 6.747983344257e-09 | 3.614007218834e-10 |
| 10 | 1.491314123240e-07 | 1.884358942605e-08 | 1.597866985859e-09 | 9.782620944516e-11 |
| 11 | 2.251968312707e-08 | 3.249657146050e-09 | 3.124230456417e-10 | 2.157350387198e-11 |
| 12 | 2.958226634508e-09 | 4.816406609778e-10 | 5.190707523560e-11 | 3.998989893928e-12 |
| 13 | 3.439918820867e-10 | 6.256035160837e-11 | 7.487233910105e-12 | 6.378168385141e-13 |

## Two direct tests

For $k=3,\ell=0$ the elementary integral is $H_{3,0}=\tfrac92\log(3/2)-\tfrac74$. For $k=3,\ell=1$ put $t=T-2$. The single change of upper limit is at $t=1/2$.
$$
 H_{3,1}=\frac5{12}\int_0^1\frac{dt}{2+t}
 \int_0^{\min(t,1-t)}\frac{(1-t-z)^2}{2}(2+z)\,dz .
$$

## Reproduce

Run the following commands in this directory with python-flint 0.8.0 installed.

~~~sh
python -I -B quadrature.py --compare
python -I -B audit.py --compare
~~~

The first program computes the entries using a positive slice recurrence and interval quadrature, checks every printed digit in the CSV and compares with the convolution calculation. The second compares that calculation with the original rational lower estimates. The pair-grid gain is a separate input, verified in [the two-label audit](../pairs/audit.py).
