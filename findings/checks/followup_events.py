"""ST-083. Aggregate labels transcribed from two forest plots and two tables."""

from hashlib import sha256
from subprocess import check_output
from io import BytesIO
from zipfile import ZipFile
from math import ceil

if __package__:
    from .cox_events import information
else:
    from cox_events import information

BASE = "https://mdpi-res.com/d_attachment/covid/covid-05-00076/article_deploy/covid-05-00076"
SOURCES = {
    BASE + ".pdf": "0db91155a1258e8538aef3fb4573490301dc15a97fd6fe5864098921fdb9fd8f",
    BASE
    + "-s001.zip": "e8dd4871569240f73baedea3f87a26953b6abbe173060177aaa003aa5a22b7cb",
    "https://pmc-oa-opendata.s3.amazonaws.com/PMC12931959.1/nihms-2141849-f0004.jpg": "f4f66d133a7e1455c5e84ac469a923598c77fea1922bfef4838005cfa10f57f9",
}
SUPP = "b34cab5eb4f97f53588a3ec2efc3c148c5913c0668df852a22a82c281112f0a9"
DEAD = [8, 413, 17, 4, 464, 79, 54, 68, 4, 2, 79, 17, 16, 30, 56, 122]
ALIVE = [17, 1034, 60, 18, 916, 307, 199, 247, 12, 12, 160, 26, 68, 132, 74, 316]


def check():
    assert 557 + 1428 == 1985
    assert sum(DEAD) == 1433 and sum(ALIVE) == 3598
    assert sum(DEAD) + sum(ALIVE) == 5031
    assert DEAD[1] + ALIVE[1] == 1447
    assert DEAD[4] + ALIVE[4] == 1380
    return dict(
        excess_events=1549 - 557,
        static_min=ceil(4 * information("1.13", "1.7")),
        dynamic_min=ceil(4 * information("1.307", "1.67")),
        prose_min=ceil(4 * information("1.31", "1.67")),
        cough_share=round(100 * 1447 / 5031, 1),
        breathlessness_share=round(100 * 1380 / 5031, 1),
    )


if __name__ == "__main__":
    for url, digest in SOURCES.items():
        b = check_output(
            ["curl", "-fsSL", "--max-time", "45", "--max-filesize", "24000000", url]
        )
        if sha256(b).hexdigest() != digest:
            raise ValueError("source changed " + url)
        if url.endswith(".zip"):
            with ZipFile(BytesIO(b)) as z:
                if (
                    sha256(z.read("covid-3606272-supplementary.pdf")).hexdigest()
                    != SUPP
                ):
                    raise ValueError("supplement changed")
    print(check())
