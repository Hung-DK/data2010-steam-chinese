"""Download the two raw files into data/raw/ (they are not stored in git).

Each file is one exact commit of the Hugging Face dataset FronkonGames/steam-games-dataset (file games.csv).
The SHA-256 below is checked after the download, so the notebook always gets the same bytes.
Run from anywhere: python scripts/download_data.py
Files that are already there and correct are skipped.
"""
import hashlib
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
URL = "https://huggingface.co/datasets/FronkonGames/steam-games-dataset/resolve/{commit}/games.csv"

FILES = {
    "games_2024.csv": ("aefdeb1ff1a739b92ac5338682cc2610a0328505",
                       "c755572b804a5c43f4f005aacef23cadfe92ae77d03daebf908d521c81285821"),
    "games_2026.csv": ("52ba62abfa707a2fa31f4d147c2777a9d9fbd2da",
                       "1b48008b01a799d82385d6e66ba0cb65dd477b6aa4b6c2ec8c443025ab6880ad"),
}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (commit, expected) in FILES.items():
        target = RAW / name
        if target.exists() and sha256(target) == expected:
            print(f"{name}: already there and correct")
            continue
        print(f"{name}: downloading from commit {commit[:7]} ...")
        part = target.with_name(name + ".part")
        urllib.request.urlretrieve(URL.format(commit=commit), part)
        if sha256(part) != expected:
            part.unlink()
            raise SystemExit(f"{name}: checksum does not match, file deleted. Try again.")
        part.replace(target)
        print(f"{name}: done")


if __name__ == "__main__":
    main()
