"""Text cleaning that never alters financial values."""
import re

# The PDFs' font has no rupee glyph, so extraction yields "n" (or a black box) before amounts.
_RUPEE = re.compile(r"(?<![A-Za-z0-9])n(?=\d)")


def clean_line(line: str) -> str:
    line = line.replace("(cid:127)", "•").replace("■", "₹")
    line = _RUPEE.sub("₹", line)
    line = line.replace("**", "").replace("`", "")
    return re.sub(r"[ \t]+", " ", line).strip()
