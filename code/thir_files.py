"""Which of the Nimbus 7 files that Test 3 needs are in this repository: whole, in part, or not at all."""
import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def counts():
    """Files wanted, here as a whole, here in part, never opened."""
    wanted = {line.split("\t")[2] for line in (ROOT / "data" / "manifest" / "thir_files.tsv").read_text().splitlines() if line.count("\t") >= 2 and not line.startswith("#")}
    whole = wanted & {p.name for p in (ROOT / "data" / "raw").iterdir()}
    part = {n for n in wanted - whole if any(f"orbit{n.split('_')[2][1:]}" in p.name for p in (ROOT / "data" / "raw" / "other_days").glob("*.TAP"))}
    return len(wanted), len(whole), len(part), len(wanted - whole - part)


if __name__ == "__main__":
    print("wanted %d, whole %d, in part %d, never opened %d" % counts())
