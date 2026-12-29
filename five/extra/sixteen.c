/* For the extra end case on 196 sites. Compile this file alone.
   Reuse both fixed lists and the 192-site completion procedure.
   Demand T<=16 and 2q+M<=15 on the remaining 192 sites. */
#include "plus.c"

API U sixteen(const U *data, U count, U *out, U capacity, U *stats,
              int span, int supplementary) {
    if (count>UINT32_MAX || span<1 || span>96 ||
        supplementary<0 || supplementary>1) return UINT64_MAX-1;
    Geometry cases[2];
    for (int f=0; f<2; f++) geometry(&cases[f],192,f,16,1,span);
    Job t = {.out=out,.limit=capacity};
    for (U i=0; i<count; i++) {
        U top=data[2*i+1];
        int length=(top>>32)&255;
        int q=(top>>40)&255;
        Wide w=((Wide)(Bits)top<<64)|data[2*i];
        if (!supplementary && (length==93 || length==94)) continue;
        if (length!=96 || q>7 || w>>95 || top>>48) return UINT64_MAX-1;
        int last;
        if (count_fixed(w,length,&last)!=q || (q==7 && last)!=supplementary)
            return UINT64_MAX-1;
        t.q=q;
        t.index=i;
        t.F=w;
        t.reversed=reverse(w,length);
        for (int f=0; f<2; f++) {
            U base=t.saved;
            t.visits=0;
            solve(&t,&cases[f]);
            if (t.saved==UINT64_MAX) return t.saved;
            U *a=stats+3*(2*q+f);
            a[0]++;
            a[1]+=t.visits;
            a[2]+=t.saved-base;
        }
    }
    return t.saved;
}

/* After extending the whole list, independently recount each row
   and compact the sublist through cost 15. Nondecreasing source index
   and exact input words are checked before the record is moved. */
API U extract15(const U *data, U inputs, U *rows, U count, U *hist) {
    U kept=0, previous=0;
    for (U j=0; j<count; j++) {
        U *p=rows+5*j;
        U info=p[4];
        int f=(info>>8)&1;
        U id=info>>32;
        if (id<previous || id>=inputs || (info&255)!=192 ||
            p[1]>>31 || p[3]>>32 || p[0]!=data[2*id] ||
            p[1]!=(Bits)data[2*id+1] ||
            ((data[2*id+1]>>32)&255)!=96) return UINT64_MAX;
        previous=id;
        unsigned char word[192];
        for (int i=0; i<96; i++) {
            word[2*i+f]=(p[i/64]>>(i%64))&1;
            word[2*i+1-f]=(p[2+i/64]>>(i%64))&1;
        }
        int q=0,m=0,total=0;
        for (int d=1; d<=45; d++) {
            for (int e=0; e<2; e++) {
                int s=0;
                for (int a=e; a+4*d<192; a+=2) {
                    int x=word[a];
                    int diff=(word[a+d]^x)|(word[a+2*d]^x)|
                             (word[a+3*d]^x)|(word[a+4*d]^x);
                    s+=1-diff;
                }
                if (d%2) m+=s;
                else if (e==f) q+=s;
                total+=s;
            }
        }
        if (total>16 || 2*q+m>15 || q!=(int)((info>>9)&127) ||
            m!=(int)((info>>16)&255) || total!=(int)((info>>24)&255))
            return UINT64_MAX;
        hist[total]++;
        if (total<=15) {
            for (int i=0; i<5; i++) rows[5*kept+i]=p[i];
            kept++;
        }
    }
    return kept;
}
