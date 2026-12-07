"""Day 02 - sources, provenance and acquisition.

Records where the data is supposed to come from, what has actually been
acquired, and the SHA-256 of every artefact in play. Provenance is not
paperwork here: a price list gets revised, and without a hash you cannot say
which revision a result came from.

Outputs:
    outputs/day_02_provenance.json
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

SOURCE_REGISTRY = [
    {
        "source": "DGDA - Directorate General of Drug Administration",
        "publisher": "Government of Bangladesh, Ministry of Health & Family Welfare",
        "url": "https://dgda.gov.bd",
        "provides": "registered drug products and published retail/MRP price lists",
        "why": "the authoritative regulatory record of what is legally sold in Bangladesh",
        "caveat": "price lists are revised periodically and are distributed as files, not APIs",
    },
    {
        "source": "MoHFW - Ministry of Health & Family Welfare",
        "publisher": "Government of Bangladesh",
        "url": "https://mohfw.gov.bd",
        "provides": "the national Essential Medicines List and pricing policy circulars",
        "why": "explains why prices move and supplies the is_essential audit dimension",
        "caveat": "policy documents are prose; the EML needs manual extraction",
    },
    {
        "source": "WHO Essential Medicines List",
        "publisher": "World Health Organization",
        "url": "https://www.who.int/medicines/listing",
        "provides": "the reference EML and its explanatory notes",
        "why": "supports an internationally comparable essential-medicines label",
        "caveat": "contains no Bangladeshi prices",
    },
    {
        "source": "Local retail price survey",
        "publisher": "own collection or licensed feed",
        "url": "",
        "provides": "what patients actually pay, which can differ from official MRP",
        "why": "the only source that reflects the real transaction price",
        "caveat": "licence terms are the most likely blocker for a fully open release",
    },
]


def main() -> int:
    banner("Day 02 - sources, provenance and acquisition")

    rows = [(s["source"], s["provides"], s["caveat"]) for s in SOURCE_REGISTRY]
    table(rows, ["source", "provides", "caveat"])

    banner("Artefacts in play")
    tracked = []
    for label, path in [
        ("raw export", RAW_DIR),
        ("canonical build", PROCESSED_DIR / "products.csv"),
        ("synthetic fixture", FIXTURE_PATH),
    ]:
        if path.is_dir():
            for item in sorted(path.glob("*")):
                if item.is_file():
                    tracked.append({"label": label, "path": str(item.relative_to(REPO_ROOT)),
                                    "bytes": item.stat().st_size, "sha256": sha256(item)})
        elif path.exists():
            tracked.append({"label": label, "path": str(path.relative_to(REPO_ROOT)),
                            "bytes": path.stat().st_size, "sha256": sha256(path)})

    for item in tracked:
        print(f"  {item['label']:<18} {item['path']:<45} {item['sha256'][:16]}")
    if not tracked:
        print("  (no data files found - the sprint will run on the synthetic fixture)")

    df, source = canonical_frame()
    print(f"\nactive dataset    {source}")
    print(f"rows              {len(df)}")

    payload = {
        "day": 2,
        "source_registry": SOURCE_REGISTRY,
        "artefacts": tracked,
        "active_dataset": source,
        "rows": int(len(df)),
        "seed": SEED,
    }
    path = write_json(payload, "day_02_provenance.json")
    print(f"\nprovenance manifest written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
