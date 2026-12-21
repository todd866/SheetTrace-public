"""ST-056. Direction of change among the initially scanned participants."""
from fractions import Fraction


def report():
    # i new abnormalities among initially normal people, p persistent among
    # initially abnormal people lacking a follow-up scan in this report.
    unresolved = [i for i in range(126)
                  if len({123 + p + i < 200 for p in range(45)}) == 2]
    return dict(
        selected=[str(Fraction(200, 325)), str(Fraction(123, 156))],
        full_range=[str(Fraction(123, 325)), str(Fraction(123+44+125, 325))],
        unresolved=[min(unresolved), max(unresolved)],
        max_shared=min(123, 46) + min(33, 80),
        mutually_exclusive_if_both_in_200=156+126-200 > min(123, 46)+min(33, 80),
    )


if __name__ == "__main__":
    print(report())
