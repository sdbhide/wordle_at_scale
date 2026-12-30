"""Prepare pinned inputs explicitly. Replay has no download path."""

import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

DATA = Path(__file__).resolve().parents[1] / "data"
CACHE = DATA / "cache"
ANSWERS = "wordle-answers-alphabetical.txt"
EXTRA = "wordle-allowed-guesses.txt"
SOURCES = json.loads((DATA / "sources.json").read_text())
OUTPUTS = json.loads((DATA / "normalized-v1.json").read_text())


def validate(name, raw, spec):
    actual = sha256(raw).hexdigest()
    if actual != spec["sha256"]:
        raise ValueError(f"{name}: SHA-256 mismatch, expected {spec['sha256']}, got {actual}")
    rows = raw.removesuffix(b"\n").split(b"\n")
    if len(rows) != spec["count"]:
        raise ValueError(f"{name}: expected {spec['count']} rows, got {len(rows)}")
    if any(not re.fullmatch(rb"[a-z]{5}", word) for word in rows):
        raise ValueError(f"{name}: expected five lowercase ASCII letters per row")
    if len(set(rows)) != len(rows):
        raise ValueError(f"{name}: duplicate word")
    return {row.decode("ascii") for row in rows}


@dataclass(frozen=True)
class Corpus:
    answers: tuple[str, ...]
    legal: tuple[str, ...]

    def normalized(self):
        return {name: ("\n".join(words) + "\n").encode("ascii")
                for name, words in (("answers.txt", self.answers), ("legal.txt", self.legal))}


def build(raw, sources=SOURCES):
    answers = validate(ANSWERS, raw[ANSWERS], sources[ANSWERS])
    extra = validate(EXTRA, raw[EXTRA], sources[EXTRA])
    if answers & extra:
        raise ValueError("answer and additional guess lists overlap")
    return Corpus(tuple(sorted(answers)), tuple(sorted(answers | extra)))


def prepare(cache=CACHE, *, local=None, download=False, check=False):
    raw = {}
    for name, spec in SOURCES.items():
        path = (local or cache) / name
        if download or (local is None and not check and not path.exists()):
            with urlopen(spec["url"], timeout=30) as response:
                raw[name] = response.read()
        else:
            raw[name] = path.read_bytes()
    corpus = build(raw)
    outputs = corpus.normalized()
    for name, content in outputs.items():
        validate(name, content, OUTPUTS[name])
        if check and (cache / name).read_bytes() != content:
            raise ValueError(f"{name}: normalized cache mismatch")
    if not check:
        cache.mkdir(parents=True, exist_ok=True)
        for name, content in (raw | outputs).items():
            with NamedTemporaryFile(dir=cache, delete=False) as temp:
                temp.write(content)
            Path(temp.name).replace(cache / name)
    return corpus


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--local", type=Path, help="directory with both pinned raw files")
    source.add_argument("--check", action="store_true", help="verify all four cache files offline")
    source.add_argument("--download", action="store_true", help="explicitly replace cache from pins")
    args = parser.parse_args()
    try:
        prepare(**vars(args))
    except (OSError, ValueError) as error:
        parser.error(f"{error}. Supply both pinned files with --local DIR or retry --download.")
    for name, spec in (SOURCES | OUTPUTS).items():
        print(name, spec["count"], spec["sha256"])


if __name__ == "__main__":
    main()
