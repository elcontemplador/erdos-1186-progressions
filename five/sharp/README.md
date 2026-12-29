# A uniform five-term bound from the first possible length

**Erdős #1186 · elcontemplador · 29 December 2026**

[Resumen en español](RESUMEN.md) · [Earlier effective bound](../threshold/README.md) · [Window enumeration](../extra/README.md) · [Problem](https://erdosproblemaday.com/problem/1186)

Write $A(n;5)$ for the minimum number of monochromatic arithmetic progressions of five terms in a binary colouring of $1,\ldots,n$. Count each starting site and positive common difference once. The result uses a collection of finite inequalities, an integer bound on each residue class, and a sum over possible differences. We give three versions to separate the inputs that require the most computation. The order of magnitude as the number of terms grows remains open.

## 1. Statements

Put $\delta_5=\liminf_{n\to\infty} A(n;5)/n^2$. The numerical claims are strict. In each row the first column identifies the highest cost used in classifying words on 192 to 198 sites. The first two ranges in each row can be proved using just the windows up to 198 sites. The values in the final column also use the [236-site calculation](../extra/HORIZON.md).

| Level | First range | From $n=10\,000$ | Limit inferior |
|---:|---|---|---|
| 15 | $A(n;5)>n^2/11\,200$ for $n\ge180$ | $A(n;5)>n^2/9600$ | $\delta_5>1/9250$ |
| 16 | $A(n;5)>n^2/10\,500$ for $n\ge181$ | $A(n;5)>n^2/9100$ | $\delta_5>1/8750$ |
| 17 | $A(n;5)>n^2/9900$ for $n\ge181$ | $A(n;5)>n^2/8600$ | $\delta_5>1/8300$ |

In particular the [earlier bound with denominator 9900](../threshold/README.md) extends from $10\,000$ down to **181**. This starting length is best possible. David Rosa's [example at 180](../extra/EARLY.md) has only three hits, and $3<180^2/9900$. His example at 179 has only two. Together these examples rule out lowering any of the three starting lengths in the first range by one. The denominators and the later threshold are not claimed to be optimal.

All three versions below are deductions from the finite inputs. Checking the weights and integers takes much less work than establishing the input inequalities. The dependency table makes it possible to review the two tasks separately.

## 2. Finite inputs

Write $H_j$ for the number of hits at step $j$ in a single window and $T=H_1+\cdots+H_{45}$, $B=H_{44}$. Costs and steps are internal to that window. Here are all the rules, including a few implicit weaker forms. A row of the plan uses one rule at one width.

* **178 to 185.** On widths $178,179,180,181,183,185$ use respectively $1,2,3,4,5,6$ as lower bounds on $H_1+\cdots+H_{44}$. These are [Rosa's small windows](../extra/EARLY.md), with an additional enumeration given there.
* **186 to 194.** Use lower bounds $8,9,10,11,12,14$ on $T$ at widths $186,187,188,190,192,194$. Use $T+B\ge12$ at width 188 and $T+B/2\ge15$ at width 192. See the [eight inputs](../long/PACKING.md#1-local-inputs) and their [second check](../verify/PROOF.md). The [through-15 list](../extra/README.md) also gives $T\ge13$ at width 193.
* **195.** Use $T\ge15$, $T+B/9\ge16$ and $T+H_{46}/2\ge16$. At $T=15$ the [456 readings](../extra/rows195.txt) all have $B\ge9$ and $H_{46}=2$.
* **236 and 312.** The [concentration test](../extra/HORIZON.md) takes a lower bound $c$ at width 196, 197 or 198 to $c+1$ at 236 and $c+2$ at 312, for the respective values $c=16,17,18$ used below.

For the calculation with `--short`, use the same plan of windows. Replace the guarantees for both 236 and 312 by $c$, which holds simply by using a prefix. In particular this variant does not use any part of the concentration test. The first two ranges in §1 are unchanged, and the respective limiting bounds become $1/9400$, $1/8900$ and $1/8400$, all strict.

The remaining rules for **level 17** are the following. They are checked in [the through-17 calculation](../extra/SEVENTEEN.md).

| Rule | Left hand side | Minimum guaranteed |
|---|---|---:|
| 196 | $T$ | 16 |
| 196Q | $T+H_{46}/2$ | 17 |
| 196B | $T+B/5$ | 18 |
| 196C, 196S | $T+(B+2H_j)/7$, with $j=27,46$ | 18 |
| 196V, 196N, 196M | $T+H_{46}+H_j$, with $j=35,17,4$ | 18 |
| 196D, 196E | $T+H_{27}+H_j$, with $j=35,17$ | 18 |
| 197 | $T$ | 17 |
| 197B | $T+B/11$ | 18 |
| 197D, 197S | $T+H_j/2$, with $j=27,46$ | 18 |
| 198 | $T$ | 18 |

At **level 16**, cap each guarantee in this table at 17, leaving the charges unchanged. This follows from [the through-16 calculation](../extra/SIXTEEN.md). At 196 sites any word with $T=16$ has $B\ge10$ and $H_{27}=H_{46}=2$. On at least 197 sites $T\ge17$.

At **level 15**, cap each guarantee in this table at 16. This follows directly by taking the 196-site prefix, since there is [no word of length 196 with $T\le15$](../extra/README.md). In all cases a higher charge has nonnegative coefficients and cannot invalidate a lower guarantee.

## 3. Integer bounds on individual chains

Call a positive integer rough if none of the primes up to 45 divides it. Call it smooth if every prime factor is at most 45. The integer 1 is both. Every positive difference has a unique factorization $dv$, with $d$ rough and $v$ smooth. For each rough $d$, partition $[n]$ into chains by residue modulo $d$. Count on each chain only hits with smooth step in chain coordinates. The original step is $dv$, so each hit belongs to exactly one of these counts.

On one chain of length $L$ number the sites from zero. A window of width $w$, initial position $z$ and smooth stride $u$ uses sites $z+iu$ for $0\le i<w$. Its local step $j$ has chain step $uj$. Only $1\le j\le46$ occur in the rules. Even the extra step $46=2\cdot23$ is smooth. Thus all charges have the prescribed rough part. Each rule gives a guaranteed local value $c$ and charges $p_j$ from its left hand side. For the early rules $p_{45}=0$. For step 46 the charge is zero unless explicitly listed.

Take a collection of windows with nonnegative weights. Suppose the sum of weights times charges on **each** potential progression on the chain is at most one. Sum the local inequalities with these weights. The number of hits is at least the sum of weighted guarantees. Since this count is an integer, it is at least the **ceiling of the sum**. This rounding is done separately on each chain, only after all the windows for a single choice have been combined.

### Verifying a choice

The [plan](windows.txt.xz) is compressed ASCII. Each header starts a new, alternative choice. Write $W=10^8$. Both checkers use integer arithmetic throughout, clearing denominators of the charges. A position header P lists $x,x+1$. A periodic header R gives a sampling interval $[x,y)$ with zero standing for an unbounded right end.

**Position choice.** A row lists $u$, the rule, $z$ and $a$. Place one window of weight $a/W$ at each start $z,\ldots,z+u-1$. The last site is $z+uw-1$, so $0\le z\le x-uw$ suffices for length $x$. At step $uj$ the row charges $ap_j/W$ at each integer starting position in
$$
 [z,z+u(w-4j)).
$$
The $u$ possible window starts give distinct residues modulo $u$, so there is no overlap within the row at this step. [weights.py](weights.py) adds the two endpoint changes and checks every partial sum, grouped by the **actual** step $uj$. The reward before rounding is $auc/W$ for the row.

**Periodic choice.** A row lists $u$, the rule, $m,e,a$ with $m,e\ge1$ and $me\le w-4$. In each residue class modulo $u$, use window starts whose quotient by $u$ is congruent to one of $0,e,\ldots,(m-1)e$ modulo $w-4$. Keep only windows fitting the chain, and give each weight $a/(Wm)$. For a particular progression of step $uj$, possible window starts lie in an interval of at most $w-4j$ consecutive quotients. The circular gaps between selected quotients are at least $e$ and the interval has length at most one period. Hence the number covering the progression is at most
$$
 \min\{m,\lceil(w-4j)/e\rceil\}.
$$
Multiply this by $ap_j/(Wm)$, sum over all rows contributing to the same step, and check that the result is at most one. This check is valid at **every length**. Terms with zero charge are omitted.

The number of possible starts before restricting to the chosen quotients is $b=(L-u(w-1))_+$. Write
$$
 b=qu(w-4)+s,\qquad s=tue+f,\qquad
 0\le s<u(w-4),\quad 0\le f<ue .
$$
Each period consists of $m$ blocks of $u$ starts with consecutive blocks separated by $ue$ between their first positions. Thus the number of chosen starts is
$$
 H=u(qm+\min(t,m))+[t<m]\min(f,u).
$$
The reward is $acH/(Wm)$. For $m=w-4$ this is a linear function of $b$. Prefix sums of slopes and intercepts evaluate all those rows together. The other rows are evaluated directly.

### A finite list of jumps

Compute each position choice at its stated length. For each periodic interval start at $L=x$ and advance by $\max(1,\lfloor L/2048\rfloor)$, stopping before $y$ and before $10^9$. At each sample use the best of that periodic choice and its immediate periodic neighbours. This selection serves only to find good lower bounds. No assertion about optimality between sampled lengths is needed.

At length $L$ use the best bound at **any** sampled length at most $L$ on the corresponding prefix. Ignore the remaining sites. Let $h_a$ be the positive integral increases of that running maximum. The guaranteed number of hits on a chain of length $L$ is then
$$
 g(L)=\sum_{a\le L}h_a.
$$
This represents one choice on one prefix. We do not add the rewards of different choices on the same chain.

## 4. Counting the chains

Let $R(x)$ and $D(x)$ be the count and sum of positive rough integers at most $x$. For $a\ge178$ let $C_a(n)$ count all chains of length at least $a$ across the rough steps. A chain for step $d$ starts at an integer $i\in[1,d]$ with $i+(a-1)d\le n$. Hence
$$
 C_a(n)=\sum_{d\ {\rm rough}}\min\{d,(n-(a-1)d)_+\}
       =\int_{a-1}^a D(n/t)\,dt .
$$
For the identity integrate the contribution $d$ over the part with $t\le n/d$. Adding the bounds on all chains gives
$$
 A(n;5)\ge\sum_a h_a C_a(n). \tag{1}
$$

For an integer $n$ put $x=\lfloor n/a\rfloor$ and $y=\lfloor n/(a-1)\rfloor$. Steps up to $x$ contribute their whole value. The rest contribute a linear term or zero. This yields
$$
 C_a(n)=D(x)+n(R(y)-R(x))-(a-1)(D(y)-D(x)).
$$

### Finite range

Set $N=4\,000\,000\,000$ and $X=23\,000\,000$. For every $n<N$ we have $y\le(N-1)/177<X$. Build both tables through $X$ by crossing out multiples of the fourteen primes up to 45. The counts fit in 32 bits and the sums are bounded by $X(X+1)/2<2^{48}$. At $X$ the check gives 3,259,540 rough integers summing to 37,485,578,599,416.

At the first length $n$ still to be checked, evaluate the right side $v$ of (1). For denominator $k$ require $kv>n^2$. The first $n$ positions of any longer colouring give at least $v$ hits. Hence $A(m;5)>m^2/k$ throughout
$$
 n\le m\le\lfloor\sqrt{kv-1}\rfloor .
$$
Continue with the next integer. Start the stronger bound afresh at 10,000 even if the last interval for the first bound overshoots it.

### Infinite range

Write $\rho=\prod_{p\le45}(1-1/p)$ over primes. For every $x\ge0$,
$$
 |R(x)-\rho x|\le 2^{10}\frac{318}{210}<1551.
$$
For the first four primes the discrepancy is periodic with period 210. There are 48 units modulo 210. Checking both sides of each integer jump bounds the discrepancy by $318/210$. To exclude multiples of the remaining ten primes use inclusion-exclusion. Each of the $2^{10}$ terms is a copy of the first estimate evaluated at a rescaled argument, and its main term contributes to $\rho x$. Partial summation gives
$$
 D(x)=xR(x)-\int_0^xR(t)\,dt,\qquad
 \frac{2D(x)}{x^2}\ge \rho-\frac{4\cdot1551}{x}\quad(x>0).
$$

Take $S=10^{22}$. For $x\ge X$ a lower bound for $2SD(x)/x^2$ is $\lfloor\rho S\rfloor-\lceil4\cdot1551 S/X\rceil$. For the range $x\ge N/a$, take the minimum $b_a$ of this bound and
$$
 \left\lfloor\frac{2SD(i-1)}{i^2}\right\rfloor
 \quad\text{for rough } \lfloor N/a\rfloor<i\le X.
$$
Indeed the ratio is nonincreasing between consecutive jumps. At an integral lower endpoint a jump there has already been included. A backwards scan keeps only new minima. This envelope changes 157 times.

When $n\ge N$ and $a-1\le t\le a$ we have $n/t\ge N/a$. Integrating the bounds on $D$ yields $C_a(n)\ge b_a n^2/(2Sa(a-1))$. All the $h_a$ are positive. For the second denominator $k$ of each row the program verifies
$$
 k\sum_a\left\lfloor\frac{h_a b_a}{2a(a-1)}\right\rfloor>S.
$$
This proves the bound for all remaining integers.

### Limit inferior

For fixed $a$, the discrepancy estimate gives
$$
 \lim_{n\to\infty}\frac{C_a(n)}{n^2}=\frac{\rho}{2a(a-1)}.
$$
There are only finitely many jumps. Thus
$$
 \delta_5\ge\frac{\rho}{S}\sum_a
       \left\lfloor\frac{S h_a}{2a(a-1)}\right\rfloor .
$$
For level 17 the resulting lower bound rounded down is $121029993099/10^{15}$. It also exceeds $1/8263$.

## 5. Reproduction

Run in this directory with 64-bit Python 3.11 or later and its standard library. The programs need no optimization software and do not read data from the search directories. Use either arithmetic verifier with the option `--level 15` or `--level 16` to check the weaker deductions. The default is 17.

~~~sh
python -I -B controls.py
python -I -B estimate.py
python -I -B independent.py
python -I -B estimate.py --short
python -I -B independent.py --short
~~~

[controls.py](controls.py) compares all charges across both programs, checks 3,768 direct counts of periodic starts and tests eleven chain sums by visiting individual residue classes. Each checker also rejects 21 invalid inputs. Among them are rows at strides 1 and 46 which separately satisfy the load limit. Together they exceed it by just $1/W$ at the common step $1\cdot46=46\cdot1$. The checks include disjoint intervals meeting at a boundary and the case where they overlap by one site.

[estimate.py](estimate.py) imports [weights.py](weights.py). [independent.py](independent.py) imports no project modules. It checks every translate in a periodic row, compares arrivals and departures in position rows and builds the jump list by moving through breakpoints. It generates rough integers using residues modulo 30,030 and a gcd with the remaining product. It evaluates (1) using
$$
 C_a(n)=\sum_{d\ {\rm rough}}\big[(n-(a-1)d)_+-(n-ad)_+\big],
$$
combining equal coefficients before summing. At selected lengths, including $N-1$, it also sums the contributions of the residue chains directly. For the limit inferior it sums the masses between consecutive jump positions using the constant value of $g$ on each such interval, including the final unbounded interval.

The plan has 209 periodic choices and 252 position choices, with 107,904 rows in all. Both programs return the following figures. Entries in the last two columns have been rounded down after multiplication by $10^{15}$.

| Level | Jumps | Intervals below 10,000 | Intervals from 10,000 to $N-1$ | Bound for $n\ge N$ | Limiting bound |
|---:|---:|---:|---:|---:|---:|
| 15 | 24,608 | 90 | 578 | 107,897,801,858 | 108,617,483,874 |
| 16 | 24,573 | 99 | 551 | 114,065,585,920 | 114,828,805,421 |
| 17 | 24,568 | 114 | 612 | 120,223,257,797 | 121,029,993,099 |

Each jump is written as two decimal integers separated by a space followed by LF. The two programs agree on the SHA-256 values, listed in level order.

~~~text
65a4b7281085bb5d587f2750709a674b5b972e20a5555a2d2b5ecb716a62b92c
9f0251a6f58c6e138183132fd826ac1948e48f8dcd88937c4fcf4632f6aacc2d
071cd94e94d4bd2712045b005fc9a0cd1e8ccb50c7967cdffbaa6b515628618c
~~~

For the shorter verification use the same table headings. The hashes below apply only with `--short`.

| Level | Jumps | Intervals below 10,000 | Intervals from 10,000 to $N-1$ | Bound for $n\ge N$ | Limiting bound |
|---:|---:|---:|---:|---:|---:|
| 15 | 24,595 | 90 | 830 | 106,514,686,723 | 107,231,731,191 |
| 16 | 24,566 | 99 | 753 | 112,695,210,733 | 113,455,816,982 |
| 17 | 24,556 | 114 | 851 | 118,844,244,905 | 119,648,350,482 |

~~~text
a4efcb8282ddc4dc3504ad2fae7eb63957d148e0da588b44f022c196a456d661
2cb268417c78304365a595a0909f12a3b23f05198947b311a63bc93c4bcce48d
a6313850d40138466df56f1a94966eeaba0e040241edba8d6fb6690ec146248d
~~~

The window choices were found using numerical linear optimization and selection among candidate placements. Their source is irrelevant to the deductions. The archived rational weights, the local rules and the integer checks suffice. In particular no approximate optimum or solver tolerance is required. The two programs share the input data and the mathematical reduction. Neither replaces the finite search proofs in §2.

## 6. Effective bounds closer to the limit

At level 17 we can also give concrete thresholds for the two limiting denominators in §1 and §2 and for stronger versions of both. Each entry is a strict lower bound on $A(n;5)$ for **every** $n$ from the indicated threshold onwards.

| Input | From $10^7$ | Further range |
|---|---|---|
| With the concentration test | $n^2/8300$ | $n^2/8263$ from $10^{13}$ |
| Without the concentration test | $n^2/8400$ | $n^2/8358$ from $10^{14}$ |

Use the same jumps as before. In §4 take $N'=8\,000\,000\,000$ and $X'=46\,000\,000$. The sum table fits in unsigned 64-bit integers since $X'(X'+1)/2<2^{50}$. The table has 6,519,151 rough entries with sum 149,942,171,513,819. The discrepancy proof and the interval proof are unchanged. The backwards scan gives 171 changes.

For the **last column only**, use the first seven primes in the discrepancy calculation. Their product is $510510$ and there are $92160$ reduced residues. Write $R_7$ for the count using these seven primes. On one period, the maximum absolute value of
$$
  510510 R_7(x)-92160 x
$$
including one-sided limits is $2776560$. The negative extreme occurs just before 79,753 and the positive extreme at 430,757. Between jumps this expression is linear, so checking both sides of each jump suffices. The two endpoints of a period give zero. Inclusion-exclusion for the seven remaining primes gives
$$
 |R(x)-\rho x|\le 2^7\frac{2776560}{510510}<700.
$$
Partial summation as in §4 therefore gives $2D(x)/x^2\ge\rho-2800/x$.

Let $M$ denote the starting length in the last column. Compute $b_a$ as in §4 with $M$ in place of $N$, $X'$ in place of $X$ and the new discrepancy constant 700 in place of 1551. Since the analytic bound is valid for **every** $x>0$, any $x\ge M/a$ gives the additional lower bound $\rho-2800a/M$. Thus one can replace $b_a$ by
$$
 \max\left(b_a,\ \lfloor S\rho\rfloor-\lceil 2800Sa/M\rceil\right).
$$
The second verifier floors the whole analytic expression after multiplying by $S$. Here $M$ divides $S$, so $2800Sa/M$ is an integer and the two roundings agree exactly. Take the maximum separately at each jump. There is no need to test single values of $n$ between $N'$ and $M$ because the first bound of each row already holds there.

| Input | Intervals from $10^7$ to $N'-1$ | First unused length | Lower bound at $N'$ and beyond | Lower bound at $M$ and beyond |
|---|---:|---:|---:|---:|
| With concentration | 2,982 | 8,015,486,757 | 120,558,969,968 | 121,023,409,075 |
| Without concentration | 2,666 | 8,000,868,593 | 119,178,642,214 | 119,646,338,624 |

The new backwards scan for the last column has 210 changes, the largest at $i=2202251$. Before rounding the two lower bounds in this column, the sums of the integer terms at scale $10^{22}$ are respectively 1210234090752994287 and 1196463386248618279. Multiplication by 8263 and 8358 gives excesses of 164291891991793481 and 40982265951575882 over $10^{22}$.

The last two columns give bounds on $A(n;5)/n^2$ rounded down at scale $10^{15}$. To check only this section, run the following separately from the original ranges.

~~~sh
python -I -B estimate.py --large
python -I -B independent.py --large
python -I -B estimate.py --large --short
python -I -B independent.py --large --short
~~~
