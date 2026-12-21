"""ST-149. Reconstruct integer cells and compare two synthetic rankings."""

from hashlib import sha256
import subprocess
from defusedxml import ElementTree as ET
from scipy.stats import beta, norm
from statistics import variance
from math import sqrt


def source():
    url = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8202540.1/PMC8202540.1.xml"
    data = subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "45", "--max-filesize", "3000000", url]
    )
    assert (
        sha256(data).hexdigest()
        == "6081c8c8a1b0bf5d4fea3a7568fbaf10d21e90b44d76b3ba1cba285a455753d2"
    )
    r = ET.fromstring(data)
    assert (
        r.findtext('.//article-id[@pub-id-type="doi"]') == "10.1007/s40121-021-00460-4"
    )

    def text(e):
        return " ".join("".join(e.itertext()).split())

    tables = {
        text(t.find("label")): [[text(c) for c in tr] for tr in t.findall(".//tr")]
        for t in r.findall("./body//table-wrap")
        if t.find("label") is not None
    }
    assert tables["Table 4"][0][1:4] == [
        "Overall (n = 420)",
        "Stable group (n = 415)",
        "Progressive group (n = 5)",
    ]
    t = tables["Table 5"]
    assert t[2][3:] == ["0.97", "(0.95–0.99)"] and t[3][3:] == ["0.83", "(0.79–0.87)"]
    assert t[9] == ["ACCCDL vs CALL", "p = 0.047", "p = 0.018"]
    assert "Delong test" in text(r.find("body"))
    assert "over 30%" in text(r.find(".//abstract")).lower()
    assert tables["Table 1"][0][1:4] == [
        "Overall (n = 814)",
        "Stable group (n = 796)",
        "Progressive group (n = 18)",
    ]
    t6 = tables["Table 6"]
    assert [row[1] for row in t6[9:12]] == ["55.6%", "97.6%", "34.5%"]
    assert [k for k in range(19) if round(100 * k / 18, 1) == 55.6] == [10]
    assert [k for k in range(797) if round(100 * (796 - k) / 796, 1) == 97.6] == [19]
    assert round(100 * 10 / 29, 1) == 34.5
    return t6


def reconstruct(t):
    out = []
    for i, cut in [(1, 12), (8, 20)]:
        assert t[i] == [f"Cutoff value > {cut}"]
        assert [x[2] for x in t[i + 1 : i + 5]] == [
            "Sensitivity",
            "Specificity",
            "PPV",
            "NPV",
        ]
        a, b, c, d = [x[3].rstrip("%") for x in t[i + 1 : i + 5]]
        rows = [
            (tp, fp, 5 - tp, 415 - fp)
            for tp in range(6)
            for fp in range(416)
            if f"{100 * tp / 5:.1f}" == a and f"{100 * (415 - fp) / 415:.1f}" == b
        ]
        assert len(rows) == 1
        tp, fp, fn, tn = rows[0]
        assert (
            abs(100 * tp / (tp + fp) - float(c)) < 0.05
            and abs(100 * tn / (tn + fn) - float(d)) < 0.05
        )
        out.append(rows[0])
    return out


def ranking(losses):
    # Each entry is the number of non-events ranked above one event. No ties.
    assert len(losses) == 5 and all(0 <= v <= 415 for v in losses)
    pos = [1 - v / 415 for v in losses]
    neg = [sum(v <= i for v in losses) / 5 for i in range(415)]
    return sum(pos) / 5, sqrt(variance(pos) / 5 + variance(neg) / 415)


def main():
    cells = reconstruct(source())
    assert cells == [(4, 22, 1, 393), (1, 1, 4, 414)]
    print("TP FP FN TN", cells)
    print(
        "Exact binomial 95% reference limits for 1/2",
        beta.ppf(0.025, 1, 2),
        beta.ppf(0.975, 2, 1),
    )
    for losses in [[0, 1, 1, 1, 55], [1, 11, 12, 12, 22]]:
        assert sum(losses) == 58
        for tp, fp, _, _ in cells:
            # Insert the cutoff after tp events and fp non-events.
            assert max(losses[:tp]) <= fp <= min(losses[tp:])
        print("Synthetic AUC and DeLong SE", ranking(losses))
    print(
        "Upper p bound only under common normal-Wald assumptions",
        2 * norm.sf(0.13 * norm.ppf(0.975) / 0.07),
    )
    for k in (4034, 3450):
        auc = k / 4150
        x = auc * 420
        print(
            "Illustrative beta-quantile limits",
            auc,
            beta.ppf(0.025, x, 421 - x),
            beta.ppf(0.975, x + 1, 420 - x),
        )


if __name__ == "__main__":
    main()
