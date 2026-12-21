"""ST-142. Check document identity, panel attribution and all 16 image comparisons."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import re
from defusedxml import ElementTree as ET
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

SOURCES = [
    ("PMC9198209", "s12974-022-02514-x", "hBMECs", 5, (799,604),
     "2d91187fbfabf4076e0ab9ed0ffd59b9adae9df365ac8ccc139af8f6bbdc4c11",
     "572b5d47d6405f184bdc5646fcb74f9e454d2d9ee28b11ea2ebf4ffad2f36640"),
    ("PMC9258770", "s12868-022-00728-6", "SK-N-SH", 4, (792,599),
     "f9e2e1ff66fdb0274ec8281643354e6b5bf834ba3c985787d8ab5b5479df4539",
     "a8500def976e9839895b3eeb92aeaa010c9c63522c5b288216b56facf3aa11b0")
]


def read(url, digest):
    data = subprocess.check_output(["curl","-fsSL","--retry","2","--max-time","60",
                                    "--max-filesize","8000000",url])
    if sha256(data).hexdigest() != digest:
        raise ValueError("Version change, review before use: " + url)
    return data


def archive(pmc, ext, digest):
    return read(f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.{ext}",digest)


def words(node):
    return " ".join(" ".join(node.itertext()).split())


def grid(pmc, suffix, label, page, size, pdf_hash, xml_hash):
    doc = ET.fromstring(archive(pmc,"xml",xml_hash))
    assert doc.findtext('.//article-id[@pub-id-type="doi"]') == "10.1186/"+suffix
    section = next(s for s in doc.findall("./body/sec") if s.findtext("title") == "Results")
    assert "DAPI" in words(doc.find(".//fig[@id='Fig1']/caption"))
    if pmc=="PMC9258770":
        discussion = next(s for s in doc.findall("./body/sec") if s.findtext("title")=="Discussion")
        assert any(x.get("rid")=="CR31" for x in discussion.iter("xref"))
        assert "02514-x" in words(doc.find(".//ref[@id='CR31']"))
    paragraphs = [words(p) for p in section.iter("p")
                  if any(x.get("rid")=="Fig1" for x in p.iter("xref"))]
    assert any("Fig. 1 A" in p and label in p.split("Fig. 1 A")[1].split(".")[0]
               for p in paragraphs)
    pdf = archive(pmc,"pdf",pdf_hash)
    assert pdf == read("https://link.springer.com/content/pdf/10.1186/"+suffix+".pdf",pdf_hash)
    with TemporaryDirectory() as folder:
        prefix = Path(folder)/"grid"
        subprocess.run(["pdfimages","-png","-f",str(page),"-l",str(page),"-",str(prefix)],
                       input=pdf,check=True)
        with Image.open(str(prefix)+"-000.png") as im:
            assert im.size == size
            return [np.asarray(channel.resize((792,599),Image.Resampling.LANCZOS),float)
                    for channel in (im.convert("L"), *im.convert("RGB").split())]


def cells(a):
    return np.array([a[y:y+238,x:x+322] for y in (25,336) for x in (32,438)])


def matrix(a,b):
    data = np.concatenate([cells(a),cells(b)])
    return np.corrcoef(data.reshape(8,-1))[:4,4:]


def check():
    notice=ET.fromstring(archive("PMC13843230","xml",
        "68ee05d0ea3da3554aaf3194639f60cbb2f852ce0edc6f72c1f32a6970fc5ee9"))
    body=words(notice.find("body"))
    assert "ACTB" in body and "Fig. 6" in body and not re.search(r"Fig(?:ure)?[.]?\s*1(?![0-9])",body,re.I)
    pairs=list(zip(*(grid(*s) for s in SOURCES)))
    for band,(x,y) in zip("RGB",pairs[1:]):
        diagonal=np.diag(matrix(x,y))
        print(band,diagonal)
        assert diagonal.min() > .94
    a,b=pairs[0]
    reported=np.array([[.988,-.010,.020,.010],[-.010,.988,-.075,-.023],
                       [.022,-.074,.981,-.003],[.005,-.018,.003,.980]])
    assert np.allclose(matrix(a,b),reported,atol=.00051,rtol=0)
    for sigma, expected in [(0,[.988,.988,.981,.980]),(5,[.962,.965,.950,.952])]:
        scores=matrix(a,b) if not sigma else matrix(a-gaussian_filter(a,sigma),b-gaussian_filter(b,sigma))
        print(sigma, scores)
        assert np.allclose(np.diag(scores),expected,atol=.00051,rtol=0)
        assert np.max(np.abs(scores[~np.eye(4,dtype=bool)])) < .076


if __name__=="__main__":
    check()
