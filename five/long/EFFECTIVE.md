# An explicit length from the same plan

**elcontemplador · A finite consequence of [PACKING](PACKING.md)**

Assume the eight local inequalities in [PACKING §1](PACKING.md#1-local-inputs). Then **for every integer $n\ge10^{13}$**,
$$
 A(n;5)>\frac{n^2}{9900}.
$$
The bound is intended as a sufficient threshold. It is not expected to be near the first valid length. We use a slightly smaller main term here than in the limiting calculation. The limiting argument does not require this note.

## 1. Counting chains with an error bound

Use the primes up to 45, their density factor $P$ and the chains of [PACKING §2](PACKING.md#2-chains). Write $R(t)$ for the number of positive integers at most $t$ with no prime factor up to 45. For every real $t\ge0$,
$$
 |R(t)-Pt|\ \le\ 2^{10}\frac{318}{210}.
$$

First take only the primes $2,3,5,7$. Their discrepancy is periodic with period 210 because exactly 48 residue classes survive. It is linear between consecutive integers. For $j=1,\ldots,210$ count coprime integers just before and at $j$, multiply the count by 210 and subtract $48j$. The largest absolute value is 318, as checked by [effective.py](effective.py). For each subset of the remaining ten primes let $m$ be their product, including $m=1$ for the empty subset. Multiples of $m$ that are coprime to 210 correspond to numbers coprime to 210 up to $t/m$. Inclusion-exclusion gives the stated error by summing absolute bounds. The linear terms sum to $Pt$.

Let $C_a(n)$ be the total number of chains of length at least $a\ge186$ over the admissible positive steps $d$. At one step the number of such residue classes is
$$
 f_a(d)=\min\{d,(n-(a-1)d)_+\}.
$$
As a function on the nonnegative real line this rises from zero to $n/a$ and then decreases to zero. Its integral is $n^2/(2a(a-1))$ and its total variation is $2n/a$. Partial summation gives
$$
 \left|C_a(n)-\frac{Pn^2}{2a(a-1)}\right|
 \le \frac{3102 n}{a}.
$$
Indeed the difference is $-\int_0^\infty (R(t)-Pt) f'_a(t)\,dt$. The two corners do not affect the integral. The numerical factor uses $2\cdot 2^{10}\cdot318/210<3102$.

## 2. A staircase of guaranteed credits

Discard chains of length at least $10^9$ and keep exactly the plan of [PACKING §3](PACKING.md#3-certificate-format) for the other lengths. For the numerical lower bound we credit a chain of length $L$ with a quantity $g(L)$ no larger than the plan guarantees. Outside $186\le L<10^9$ set $g(L)=0$.

* In a position band the same windows fit throughout. Use its constant credit.
* In each periodic band, beginning at its lower end $a$, take the next interval up to but excluding $a+\max(1,\lfloor a/1024\rfloor)$, clipping at the end of the band and at $10^9$. Continue from each new endpoint. On that interval count only windows fitting at length $a$. Every such placement still fits at any longer length in the band. The count per row uses the whole periods and remainder in [PACKING §4](PACKING.md#4-two-evaluations). Round each row's credit down to a multiple of $1/10^8$ and add the results.

Let $\Delta g(a)=g(a)-g(a-1)$. Sum over every endpoint, including the final drop to zero. The [program](effective.py) checks the original loads again and verifies
$$
 M=P\sum_a\frac{\Delta g(a)}{2a(a-1)}\ \ge\ \frac{101137092683}{10^{15}},
 \qquad
 V=\sum_a\frac{|\Delta g(a)|}{a}<407.
$$
For the first sum it groups the two contributions from each constant interval $[a,b)$ to use the positive mass $1/(2a(a-1))-1/(2b(b-1))$. In units of $1/10^8$ of credit it rounds each mass times its credit down at scale $10^{30}$ before multiplying the sum by $P/10^8$. For the second sum it rounds each term up at scale $10^8$.

## 3. Conclusion

In any colouring, the total credit is at most the number of hits, by the load check. A chain of length $L$ contributes $\sum_{a\le L}\Delta g(a)=g(L)$ to the lower estimate. Therefore
$$
 A(n;5)\ge\sum_a\Delta g(a)C_a(n)\ge M n^2-3102 V n.
$$
The absolute values in $V$ allow decreases at band boundaries. Finally
$$
  \frac{101137092683}{10^{15}}-\frac{3102\cdot407}{10^{13}}
   >\frac1{9900}.
$$
This proves the claim.
