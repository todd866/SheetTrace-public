"""Test margins in a trial reporting full and complementary populations."""


def violations(all_counts, left, right):
    groups=(all_counts,left,right)
    if len(all_counts)<2 or any(len(g)!=len(all_counts) for g in groups):
        raise ValueError("Each group requires matching arms and a total")
    if any(type(x) is not int or x<0 for g in groups for x in g):
        raise ValueError("Need nonnegative integer counts")
    return dict(totals=[i for i,g in enumerate(groups) if sum(g[:-1])!=g[-1]],
                partition=[i for i,(a,b,c) in enumerate(zip(*groups)) if a!=b+c])
