# SPDX-License-Identifier: MIT
"""Read only the metadata ranges needed for the October 2026 benchmark."""
import hashlib
import re
import tempfile
import unicodedata
from urllib.request import Request, urlopen

REVISION = "ec84d740ee21a502ebaa330dc450d777d5b027a8"
URL = ("https://huggingface.co/datasets/scholarweave/arxiv-latex/resolve/"
       f"{REVISION}/arxiv_part_0049.parquet")
# Inclusive byte ranges of the first three row groups (excluding LaTeX) and footer.
RANGES = [
    (4, 1405535, "e1ceb5d0794482bc8c4a7dc735686c1e6005327b18bd50f3ef0b7227f364d817"),
    (171949840, 173372918, "98bce280d17b049bdc3035e67ec0e984bf5ae476db61a94e165c35a131f6ccd3"),
    (308309377, 309727405, "66bead3d9f53b6113450a02d0745a4943783181db5ac0b2ace43497070092fdf"),
    (2726186398, 2733699407, "55b1fc4bb420eb8453b98306cc0fe8d4556efa5f22c2381f83279d7f7668d548"),
]


def metadata():
    import pyarrow.parquet as pq

    # A sparse temporary file keeps the original offsets without downloading the bodies.
    with tempfile.TemporaryFile() as stream:
        stream.write(b"PAR1")
        for first, last, digest in RANGES:
            req = Request(URL, headers={"Range": f"bytes={first}-{last}", "Accept-Encoding": "identity"})
            with urlopen(req, timeout=90) as response:
                if response.status != 206:
                    raise RuntimeError("Dataset server did not honor the byte range")
                data = response.read(last - first + 1)
            if hashlib.sha256(data).hexdigest() != digest:
                raise RuntimeError(f"Unexpected data in range {first}-{last}")
            stream.seek(first)
            stream.write(data)
        stream.seek(0)
        return pq.ParquetFile(stream).read_row_groups(
            [0, 1, 2], columns=["id", "categories", "title", "abstract"]
        ).to_pylist()


ACCENTS = {
    "'": "\u0301", '"': "\u0308", "^": "\u0302", "~": "\u0303", "=": "\u0304",
    "H": "\u030b", "v": "\u030c", "c": "\u0327", "`": "\u0300", "u": "\u0306",
}
ACCENT = re.compile(r"""\\(['"^~=`]|[Hvcu](?![A-Za-z]))\s*(?:\{([A-Za-z])\}|([A-Za-z]))""")


def tokenize(text):
    text = unicodedata.normalize("NFKC", text).replace("\u00ad", "")
    text = re.sub(r"https?://\S+|www\.\S+|\b10\.\d{4,}/\S+|[\w.+-]+@[\w.-]+", " ", text)
    text = re.sub(r"\\\[.*?\\\]|\\\(.*?\\\)|\$\$.*?\$\$|\$[^$]*\$", " ", text, flags=re.S)
    # Keep names like Schr\"odinger and Poincar\'e intact before removing commands.
    text = ACCENT.sub(lambda m: (m[2] or m[3]) + ACCENTS[m[1]], text)
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\\(?:\w*cite\w*|\w*ref|url|label|begin|end)\*?(?:\[[^\]]*\])?\{[^{}]*\}"
                  r"|\\[A-Za-z@]+\*?", " ", text)
    text = text.replace("{", "").replace("}", "")
    return re.findall(r"(?<![\w\\])[A-Za-zÀ-ÖØ-öø-ÿĀ-ž]{3,}(?!\w)", text)


def sample():
    papers = {}
    for row in metadata():
        subject = row["categories"].split()[0]
        if subject.startswith(("math.", "stat.", "econ.")):
            papers[row["id"]] = tokenize(row["title"]) + tokenize(row["abstract"])
    if len(papers) != 1350:
        raise RuntimeError("Unexpected size of the arXiv sample")
    return papers
