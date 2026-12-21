"""ST-055. Enumerate possible intersections by outcome within one parent cohort."""
from fractions import Fraction


def bounds(left, right, capacity):
    """Each pair is (deaths, survivors). Return rate and shared counts."""
    if min(*left, *right) < 0 or max(sum(left), sum(right)) > capacity:
        raise ValueError("invalid counts or parent size")
    size = sum(left) + sum(right)
    if not size:
        raise ValueError("empty union")
    deaths = left[0] + right[0]
    cases = []
    for shared in range(min(left[0], right[0]) + 1):
        low = max(0, size - capacity - shared)
        high = min(left[1], right[1])
        if low <= high:
            # For fixed shared deaths the rate cannot fall as shared survivors rise.
            for survivors in (low, high):
                rate = Fraction(deaths - shared, size - shared - survivors)
                cases.append((rate, shared, survivors))
    if not cases:
        raise ValueError("incompatible outcome margins")
    return min(cases), max(cases)


if __name__ == "__main__":
    print(bounds((227, 598), (214, 520), 1122 - 20))
