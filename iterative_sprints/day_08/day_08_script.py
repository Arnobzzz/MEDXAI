"""Day 08 - the graph view, and the two optional extensions.

The medicine table is not a flat table. A medicine connects to a generic, a
generic connects to a drug class, a medicine connects to a manufacturer and a
dosage form. That is a heterogeneous graph, and it is the natural input for the
Graph Transformer extension of the research notebook.

This day builds that graph and measures it, so the extension has a concrete
structure to work against. It also records the two optional extensions from the
notebook - TabPFN and biomedical text embeddings - together with the exact
commands that enable them, so the protocol is reproducible even when the heavy
dependency is not installed.

Outputs:
    outputs/day_08_graph_statistics.json
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

EXTENSIONS = [
    {
        "name": "TabPFN tabular foundation model",
        "notebook_cell": "11",
        "purpose": "A pretrained tabular foundation model, fitted on the same feature matrix, "
                   "as a reference point against gradient boosting.",
        "enable": "pip install tabpfn",
        "runtime": "slow on CPU; use a Colab GPU runtime",
    },
    {
        "name": "Biomedical text embeddings",
        "notebook_cell": "12",
        "purpose": "Semantic vectors from the generic monographs - pharmacology, dosage, "
                   "contraindications - concatenated onto the tabular features.",
        "enable": "pip install sentence-transformers",
        "runtime": "GPU strongly recommended; RUN_TEXT_EMBEDDINGS=True in the notebook",
    },
]


def main() -> int:
    banner("Day 08 - the heterogeneous graph and the optional extensions")

    tables, med, clean, report = load_medicine()

    banner("Nodes")
    nodes = {
        "medicine": int(clean["brand_id"].nunique()),
        "generic": int(clean["generic"].nunique()),
        "manufacturer": int(clean["manufacturer"].nunique()),
        "dosage_form": int(clean["dosage_form"].nunique()),
    }
    table([(k, f"{v:,}") for k, v in nodes.items()], ["node type", "count"])

    banner("Edges")
    edges = {
        "medicine -> generic": int(len(clean)),
        "medicine -> manufacturer": int(len(clean)),
        "medicine -> dosage_form": int(len(clean)),
        "generic -> drug_class": int(len(tables["drug_class"])),
        "generic -> indication": int(len(tables["indication"])),
    }
    table([(k, f"{v:,}") for k, v in edges.items()], ["edge type", "count"])

    total_nodes = sum(nodes.values())
    total_edges = sum(edges.values())
    print()
    print(f"  {total_nodes:,} nodes, {total_edges:,} edges across five node types")
    print("  Every medicine is attached to a generic, a manufacturer and a dosage form,")
    print("  which is what makes this a heterogeneous graph rather than a bipartite one.")
    print("  The Graph Transformer in the notebook consumes exactly this structure.")

    banner("Optional extensions")
    for extension in EXTENSIONS:
        print(f"  {extension['name']}")
        print(f"     notebook cell {extension['notebook_cell']} - {extension['purpose']}")
        print(f"     enable with: {extension['enable']}")
        print(f"     {extension['runtime']}")

    payload = {
        "day": 8,
        "nodes": nodes,
        "edges": edges,
        "total_nodes": total_nodes,
        "total_edges": total_edges,
        "optional_extensions": EXTENSIONS,
    }
    path = write_json(payload, "day_08_graph_statistics.json")
    print(f"\ngraph statistics written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
