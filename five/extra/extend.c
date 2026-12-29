/* Two-sided extensions of the records from fifteen.py.
   The 192-site counts in the input are checked separately in plain.c. */
#include <stdint.h>
#include <string.h>

#ifdef _WIN32
#define EX __declspec(dllexport)
#else
#define EX
#endif
typedef uint64_t U;
typedef unsigned char B;

typedef struct {
    int width, cap;
    B *words;
    U space,len;
    B sites[208];
} Search;

/* Right first, then left. Every possible starting offset of the
   192-site word has exactly one such extension order. */
static void extend(Search *a,B *s,int n,int left,int allowance) {
    if (n==a->width) {
        if (a->len<a->space) {
            B *out=a->words+n*a->len;
            for (int i=0;i<n;i++) out[i]=(B)(48+s[i]);
        }
        a->len++;
        return;
    }
    for (int side=left;side<2;side++) {
        B *edge=side ? s-1 : s+n;
        int direction=side ? 1 : -1;
        int cost[2]={0,0};
        for (int d=1;d<=45;d++){
            int h=direction*d;
            B x=edge[h];
            if (edge[2*h]==x && edge[3*h]==x && edge[4*h]==x) {
                cost[x]++;
                if (cost[0]>allowance && cost[1]>allowance) break;
            }
        }
        for (int v=0;v<=1;v++) {
            if (cost[v]<=allowance) {
                *edge=(B)v;
                extend(a,s-side,n+1,side,allowance-cost[v]);
            }
        }
    }
}

/* Each root has at most 7*2^6 leaves. A short buffer returns the
   required count, so a caller can repeat the entire batch. */
EX U extend192(const B *src,U count,int width,int cap,B *words,U space) {
    if (count>UINT32_MAX || width<192 || width>198 || cap<0 || cap>63)
        return UINT64_MAX;
    Search a={width,cap,words,space,0,{0}};
    B *s=a.sites+8;
    for (U j=0;j<count;j++){
        U p[5];
        memcpy(p,src+40*j,sizeof p);
        int f=(p[4]>>8)&1, t=(p[4]>>24)&255;
        if ((p[4]&255)!=192 || p[1]>>32 || p[3]>>32) return UINT64_MAX;
        if (t>cap) continue;
        for (int i=0;i<96;i++){
            s[2*i+f]=(p[i/64]>>(i%64))&1;
            s[2*i+1-f]=(p[2+i/64]>>(i%64))&1;
        }
        extend(&a,s,192,0,cap-t);
    }
    return a.len;
}
