"""Medprice-XAI-BD.

An explainable and uncertainty-aware machine learning framework for medicine
price prediction in Bangladesh.

The package is under active construction. Modules are added as the corresponding
pipeline stages land; see the roadmap in the repository README.
"""

from medxai.build import build, derive_product_id
from medxai.schema import (
    ALIASES,
    CANONICAL_FIELDS,
    OPTIONAL_FIELDS,
    REQUIRED_FIELDS,
    clean_text,
    FIELD_DOCS,
    column_inventory,
    conformance_report,
    load_table,
    match_columns,
    normalise,
    quality_flags,
    to_bool,
    to_number,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "build",
    "clean_text",
    "derive_product_id",
    "to_bool",
    "to_number",
    "ALIASES",
    "CANONICAL_FIELDS",
    "OPTIONAL_FIELDS",
    "REQUIRED_FIELDS",
    "FIELD_DOCS",
    "column_inventory",
    "conformance_report",
    "load_table",
    "match_columns",
    "normalise",
    "quality_flags",
]
