"""Regenerate Detroit SRTs with compact longitude notation and original timing."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
DEGREES = {"83°W": "eighty-three degrees west", "81.3°W": "eighty-one point three degrees west"}


def generate():
    cues = json.loads((ROOT / "altyazi.json").read_text())
    for cue in cues:
        for short, spoken in DEGREES.items():
            cue["en"] = cue["en"].replace(short, spoken)
    with TemporaryDirectory() as tmp:
        stage = Path(tmp) / ROOT.name
        stage.mkdir()
        (stage / "words.json").symlink_to(ROOT / "words.json")
        (stage / "altyazi.json").write_text(json.dumps(cues))
        subprocess.run([sys.executable, ROOT.parents[1] / "araclar/altyazi.py", stage], check=True)
        dest = ROOT / "out/altyazi"
        dest.mkdir(parents=True, exist_ok=True)
        for path in (stage / "out/altyazi").glob("*.srt"):
            text = path.read_text()
            for short, spoken in DEGREES.items():
                text = text.replace(spoken, short)
            (dest / path.name).write_text(text)


if __name__ == "__main__":
    generate()
