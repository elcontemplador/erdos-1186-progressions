/* Independent scalar readback. This file may be compiled separately.
   No search data structures, bit selection, or shared source. */
#include <stdint.h>
#include <string.h>
#ifdef _WIN32
#define OUT __declspec(dllexport)
#else
#define OUT
#endif

/* Mark the two possible new colours on the right, and likewise on
   the left after reversal. A set bit means the new cost is <=15. */
static unsigned follow(const unsigned char *s, int cost, int reversed) {
    int diff[2]={0,0};
    for (int d=1; d<=45; d++) {
        int base=reversed ? -1 : 192;
        int step=reversed ? d : -d;
        int c=s[base+step];
        if (s[base+2*step]==c && s[base+3*step]==c && s[base+4*step]==c)
            diff[c]++;
    }
    return (cost+diff[0]<=15)+2*(cost+diff[1]<=15);
}

/* Check all letters and both budgets. Use one byte per site and read
   the five letters in each progression. Return a 1-based error index. */
OUT uint64_t plain(const unsigned char *src, uint64_t count, uint64_t inputs,
                   int special, unsigned char *flags, uint64_t *hist, uint64_t *by_case) {
    for (uint64_t row=0; row<count; row++) {
        uint64_t p[5];
        memcpy(p,src+sizeof p*row,sizeof p);
        uint64_t tag=p[4];
        int f=(tag>>8)&1;
        if ((tag&255)!=192 || (tag>>32)>=inputs || p[1]>>31 || p[3]>>32)
            return row+1;
        unsigned char s[192];
        for (int j=0; j<96; j++) {
            s[2*j+f]=(p[j/64]>>(j%64))&1;
            s[2*j+1-f]=(p[2+j/64]>>(j%64))&1;
        }
        int q=0,m=0,total=0,b=0,even_special=0;
        for (int d=1; d<=45; d++) {
            int hits[2]={0,0};
            for (int c=0; c<2; c++) {
                int sum=0;
                for (int i=c; i+4*d<192; i+=2) {
                    int x=s[i];
                    int diff=(x^s[i+d]) | (x^s[i+2*d]) | (x^s[i+3*d]) | (x^s[i+4*d]);
                    sum+=1-diff;
                }
                hits[c]=sum;
            }
            total+=hits[0]+hits[1];
            if (d%2) m+=hits[0]+hits[1];
            else q+=hits[f];
            if (d==44) { b=hits[0]+hits[1]; even_special=hits[f]; }
        }
        if (total>15 || 2*q+m>15 || q!=(int)((tag>>9)&127) ||
            m!=(int)((tag>>16)&255) || total!=(int)((tag>>24)&255) ||
            (q==7 && even_special>0)!=special) return row+1;
        ++hist[16*total+b];
        ++by_case[2*q+f];
        flags[row]=(unsigned char)(follow(s,total,0) | (follow(s,total,1)<<2)
                                   | ((total<=14)<<4));
    }
    return 0;
}
