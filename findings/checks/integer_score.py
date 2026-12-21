"""Check Table 8 for a 301-person unweighted sample, nearest percentage point."""
TABLE = {
    '2':(94,38,62,85,71), '3':(88,52,67,79,73), '4':(81,64,72,75,74),
    '5':(76,73,77,72,75), '5.5':(71,78,79,70,74),
    '6':(64,82,81,66,72), '7':(52,89,86,59,68),
}


def fits(x,n,r):
    return n>0 and abs(200*x-2*r*n)<=n


def matrices(row, N=301, accuracy=True):
    se,sp,ppv,npv,acc = row
    for cases in range(1,N):
        controls=N-cases
        for tp in range(cases+1):
            if not fits(tp,cases,se):
                continue
            for tn in range(controls+1):
                pos = tp+controls-tn
                if (fits(tn,controls,sp) and fits(tp,pos,ppv) and fits(tn,N-pos,npv)
                        and (not accuracy or fits(tp+tn,N,acc))):
                    yield cases,tp,tn,pos


def area_range():
    from itertools import product
    from fractions import Fraction
    curve = [TABLE[str(i)][:2] for i in range(7,1,-1)]+[(97,24)]
    def area(e):
        points = [(0,0)]+[(200-2*sp+dx,2*se+dy)
                        for (se,sp),(dx,dy) in zip(curve,zip(e[::2],e[1::2]))]+[(200,200)]
        return Fraction(sum((b-a)*(c+d) for (a,c),(b,d) in zip(points,points[1:])),80000)
    bounds = [area(e) for e in product((-1,1),repeat=14)]
    return min(bounds),area([0]*14),max(bounds)


if __name__ == '__main__':
    print(area_range())
    for name,row in TABLE.items():
        for use in (False,True):
            matches=list(matrices(row,accuracy=use))
            print(name,use,len(matches),[(min(g),max(g)) for g in zip(*matches)])
