import csv
import hashlib
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
SOURCE = ROOT / "bank+marketing.zip"
DIGEST = "e0bf5f5de5b846e2f18e9d90606637267d46dfa260e0f17bb12e605db5efbeb4"
FIELDS = "age job marital education default balance housing loan contact day month duration campaign pdays previous poutcome y".split()


def unpack(path, names):
    with ZipFile(path) as archive:
        if sorted(archive.namelist()) != sorted(names):
            raise ValueError("Unexpected ZIP contents")
        for name in names:
            if archive.getinfo(name).file_size > 10_000_000:
                raise ValueError("Unexpected file size")
            data = archive.read(name)
            dest = RAW / name
            if dest.is_symlink() or dest.resolve().parent != RAW:
                raise ValueError("Unsafe destination")
            if dest.exists():
                if dest.read_bytes() != data:
                    raise FileExistsError(dest)
            else:
                with dest.open("xb") as f:
                    f.write(data)


def prepare():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Source ZIP changed")
    if RAW.resolve() != RAW:
        raise ValueError("Unexpected raw directory redirection")
    RAW.mkdir(parents=True, exist_ok=True)
    unpack(SOURCE, ["bank.zip", "bank-additional.zip"])
    unpack(RAW / "bank.zip", ["bank-full.csv", "bank.csv", "bank-names.txt"])
    path = RAW / "bank-full.csv"
    with path.open(newline="", encoding="utf8") as f:
        reader = csv.reader(f, delimiter=";")
        if next(reader) != FIELDS:
            raise ValueError("Unexpected schema")
        counts = {"yes": 0, "no": 0}
        for row in reader:
            if len(row) != 17 or row[-1] not in counts:
                raise ValueError(f"Invalid row {reader.line_num}")
            counts[row[-1]] += 1
        if sum(counts.values()) != 45211 or not all(counts.values()):
            raise ValueError(counts)
    print(path, "45211 x 17, y =", counts)
    return path


if __name__ == "__main__":
    prepare()
