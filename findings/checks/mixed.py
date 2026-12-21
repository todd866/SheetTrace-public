import hashlib
import re
import subprocess
from urllib.request import urlopen

CONFUSABLE = str.maketrans("АВСЕНІКМОРТХаеіорсухѕј", "ABCEHIKMOPTXaeiopcyxsj")
WORDS = re.compile(r"[^\W\d_]{4,}", re.UNICODE)
CYR = re.compile("[\u0400-\u04ff]")
ASCII = re.compile("[a-zA-Z]")


def mixed(s):
    return [
        w
        for w in WORDS.findall(s)
        if CYR.search(w) and ASCII.search(w) and w.translate(CONFUSABLE).isascii()
    ]


HASHES = {
    "PMC8589386": "a30b1dba60469447a71f6d0c47b493d4cde540ce525c62ce2a6eab029ef73d8b",
    "PMC9212930": "6fc3d2c455e8f53cc45242bcd5226bac4253c52c2d67275747352e720486ee46",
    "PMC9239918": "e0655ff096e8a110625a6f39d630b754ed4f76f64f430f8f8d1ceca5374a78b1",
    "PMC9525242": "1a38333fd6a93b83c89d77cb8a244c3a816ebfe60eecc902ab6497077d0d9fd2",
    "PMC9608030": "b494b2e687461f7af8e957cfaf36aa6a00063efc5ed2ac3fbac1aeb2cda0aaff",
}
if __name__ == "__main__":
    for pmc, expected in HASHES.items():
        data = urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.pdf", timeout=45
        ).read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Source changed")
        s = subprocess.run(
            ["pdftotext", "-layout", "-", "-"],
            input=data,
            stdout=subprocess.PIPE,
            check=True,
        ).stdout.decode()
        hits = mixed(s)
        print(pmc, len(hits), "mixed tokens", len(set(hits)), "distinct")
        if not hits:
            raise ValueError("Check PDF decoding")
