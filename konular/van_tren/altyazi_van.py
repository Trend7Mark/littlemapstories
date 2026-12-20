"""Regenerate Lake Van subtitles with the story's numeric spellings."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import story


def timestamp(ms):
    return f"00:00:{ms // 1000:02},{ms % 1000:03}"


def generate():
    root = Path(__file__).resolve().parent
    target = root / "out/altyazi"
    target.mkdir(parents=True, exist_ok=True)
    # Phrase onsets measured in voice.flac after pauses.
    onset = {"At Tatvan,": 7230, "Next stop,": 10560, "Why not": 12730,
             "Trace the": 15820, "Oops,": 16990, "There goes": 19990,
             "Each is": 29780, "Rivers flow": 38270, "Workers built": 46320}
    cues = json.loads((root / "altyazi.json").read_text())
    words = story.C.WORDS
    with TemporaryDirectory() as tmp:
        work = Path(tmp) / root.name
        work.mkdir()
        (work / "words.json").write_text(json.dumps(words))
        (work / "altyazi.json").write_bytes((root / "altyazi.json").read_bytes())
        subprocess.run([sys.executable, root.parents[1] / "araclar/altyazi.py", work],
                       check=True)
        for lang in cues[0]:
            path = work / "out/altyazi" / f"{root.name}_{lang}.srt"
            blocks = [b.splitlines() for b in path.read_text().strip().split("\n\n")]
            index = 0
            for i, (block, cue) in enumerate(zip(blocks, cues, strict=True)):
                assert block[2] == cue[lang]
                start, end = block[1].split(" --> ")
                for prefix, ms in onset.items():
                    if cue["en"].startswith(prefix):
                        start = timestamp(ms)
                        prev = blocks[i-1][1].split(" --> ")
                        blocks[i-1][1] = prev[0] + " --> " + min(prev[1], timestamp(ms-30))
                block[1] = start + " --> " + end
                span = words[index:index + len(cue["en"].split())]
                index += len(span)
                assert start < timestamp(round(span[-1][1]*1000))
                assert end > timestamp(round(span[0][0]*1000))
            assert index == len(words)
            prev_end = ""
            for block in blocks:
                start, end = block[1].split(" --> ")
                assert prev_end < start < end
                prev_end = end
            (target / path.name).write_text("".join("\n".join(b)+"\n\n" for b in blocks))


if __name__ == "__main__":
    generate()
