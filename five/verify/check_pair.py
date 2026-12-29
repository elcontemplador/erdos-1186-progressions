"""Positive and negative controls for the production join interface."""
from pathlib import Path
import sys

from check_merge import U, LIMIT, library, need, count, join, integer, limbs, decode
from pair import placements
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"long"))
from witness import BASE, FACE, SHORT_STEPS


def main():
    lib=library(sys.argv[1])
    complement=str.maketrans("01","10")
    data=[]
    targets=set()
    inputs=[]
    hist=[0]*32
    for s in [BASE[:188],*FACE.values(),SHORT_STEPS[:192]]:
        for seq in (s,s[::-1]):
            n=len(seq)
            f=min((0,1),key=lambda j:count(seq,j)[0])
            if seq[f::2][-1]=="1":
                seq=seq.translate(complement)
            fixed=seq[f::2]
            w=integer(fixed)
            q,r,m,b=count(seq,f)
            need(q<7 and q<=r,"control",n,q)
            lo,hi=limbs(w)
            data.extend([lo,hi | (len(fixed)<<32) | (q<<40)])
            hist[8*(96-len(fixed))+q]+=1
            targets.add((len(inputs),f,seq))
            inputs.append((len(fixed),w,q))
    # Exercise the 93-site branch as well.
    fixed=BASE[:186:2]
    if fixed[-1]=="1":
        fixed=fixed.translate(complement)
    w=integer(fixed)
    q=count(BASE[:186],0)[0]
    need(q<=3,"186 control")
    lo,hi=limbs(w)
    data.extend([lo,hi | (93<<32) | (q<<40)])
    hist[24+q]+=1
    inputs.append((93,w,q))
    buf=(U*len(data))(*data)
    cap=65536
    out=(U*(5*cap))()
    prior=None
    for span in (3,6,16):
        stats=(U*24)()
        size=lib.complete(buf,len(inputs),out,cap,stats,span)
        need(size<cap and size==sum(stats[2::3]),"capacity",size)
        need(stats[::3]==placements(hist),"case dispatch")
        observed=set()
        for i in range(size):
            w,x,idx,n,f,q,m,t=decode(out[5*i:5*i+5])
            s=join(n,f,w,x)
            need(inputs[idx]==(len(s[f::2]),w,q),"association")
            goal={186:7,187:8,188:11,192:14}[n]
            a,b,c,d=count(s,f)
            need((q,m,t)==(a,c,a+b+c) and t<=goal and
                 2*q+m+int(n==187 and f==0)<=goal,"counts",idx,s)
            observed.add((idx,f,s))
        need(len(observed)==size and targets<=observed,"lost targets or duplicates")
        need(prior is None or prior==observed,"order")
        prior=observed
        print("span",span,"starts",sum(stats[::3]),"known words",len(targets),"outputs",size)
    stats=(U*24)()
    need(lib.complete(buf,len(inputs),out,size-1,stats,3)==LIMIT,"insufficient capacity")
    for delta in (1<<40,1<<32,1<<60):
        stats=(U*24)()
        bad=(U*2)(buf[0],buf[1]^delta)
        need(lib.complete(bad,1,out,cap,stats,3)==LIMIT-1,"damaged input",delta)
    print("capacity and corruption tests passed")
    fixed=BASE[::2]
    allowed=fixed[:49]+fixed[49].translate(complement)+fixed[50:]
    excluded=("1"+BASE)[::2]
    for s,expected in [(allowed,0),(excluded,7)]:
        if s[-1]=="1":
            s=s.translate(complement)
        hits=[d for d in range(1,23) for j in range(len(s)-4*d)
              if s[j]==s[j+d]==s[j+2*d]==s[j+3*d]==s[j+4*d]]
        need(len(s)==96 and len(hits)==7 and hits.count(22)==expected,"boundary word")
        lo,hi=limbs(integer(s))
        edge=(U*2)(lo,hi|(96<<32)|(7<<40))
        stats=(U*24)()
        got=lib.complete(edge,1,out,cap,stats,3)
        if expected:
            need(got==LIMIT-1,"forbidden step 22")
        else:
            need(got==0 and stats[::3]==[0]*6+[1,1],"both q=7 placements")
    print("both boundary cases at fixed cost seven passed")


if __name__=="__main__":
    main()
