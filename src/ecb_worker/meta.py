"""Discovery metadata: the one file to edit when you rename or extend the worker.

DuckDB, coding agents and the ``vgi-lint`` metadata checker all read these
tags. Keep every object documented and ``make lint`` stays at 100.

* Catalog-level tags (title, license, author, links, long description) live in
  ``CATALOG_TAGS`` below.
* Every function and table carries ``object_tags(...)``: a title, a category
  from ``SCHEMA_CATEGORIES``, search keywords, and LLM- and human-facing docs.
"""

from __future__ import annotations

import json
from typing import Any

import pyarrow as pa
from vgi.metadata import FunctionExample

CATALOG_NAME = "ecb"

SOURCE_URL = "https://github.com/Query-farm/vgi-ecb"

# Categories group functions in docs and agent tools. Every object's
# ``vgi.category`` must name one of these.
SCHEMA_CATEGORIES = [
    {
        "name": "api",
        "title": "Central Bank Statistics",
        "description": (
            "Discover European Central Bank statistical series and retrieve observations with "
            "original periods, units and source metadata."
        ),
    }
]


def keywords_array(keywords: str) -> str:
    """Turn ``"a, b, c"`` into the JSON array string ``vgi.keywords`` requires."""
    return json.dumps([k.strip() for k in keywords.split(",") if k.strip()])


def object_tags(*, title: str, category: str, keywords: str, doc_llm: str, doc_md: str) -> dict[str, str]:
    """Build the standard per-object discovery tags."""
    if category not in {c["name"] for c in SCHEMA_CATEGORIES}:
        raise ValueError(f"unknown category {category!r}; add it to SCHEMA_CATEGORIES")
    return {
        "vgi.title": title,
        "vgi.category": category,
        "vgi.keywords": keywords_array(keywords),
        "vgi.doc_llm": doc_llm,
        "vgi.doc_md": doc_md,
    }


def column(name: str, type_: pa.DataType, comment: str, *, nullable: bool = True) -> pa.Field[Any]:
    """Build an Arrow field whose ``comment`` shows up in DuckDB's ``DESCRIBE`` and agent tools."""
    return pa.field(name, type_, nullable=nullable, metadata={b"comment": comment.encode()})


#: The catalog COMMENT: one plain-text sentence directories show as the one-line description.
CATALOG_COMMENT = (
    "European Central Bank statistics as SQL tables: exchange rates, interest rates, money, "
    "prices and other euro-area time series from the ECB Data Portal, with dataflow "
    "dimensions and code lists. No API key needed."
)

CATALOG_DOC_LLM = (
    "Discover European Central Bank statistical series and retrieve observations with "
    "original periods, units and source metadata. The upstream public data service needs "
    "no API key. SQL NULL arguments are rejected; missing source values become NULL. Use "
    "function arguments for source filtering; SQL WHERE filters are local. HTTP worker "
    "access can require a bearer token. Start with ecb.main.datasets() for flow IDs, "
    "then ecb.main.dimension_codes(flow) for ordered key components and labels. "
    "Check which key combinations have published series before retrieving observations. "
    "Identifiers are case-sensitive. Code lists are live metadata, not fixed enums. "
    "Inspect argument descriptions and patterns with vgi_function_arguments(catalog := 'ecb')."
)
CATALOG_SOURCES_MD = (
    "\n\n## Sources and references\n\n"
    "- [ECB Data Portal](https://data.ecb.europa.eu/)\n"
    "- [ECB Data Portal API overview](https://data.ecb.europa.eu/help/api/overview)\n"
    "- [API data queries (series keys and parameters)](https://data.ecb.europa.eu/help/api/data)"
)
CATALOG_DOC_MD = (
    "# vgi-ecb\n\n"
    + CATALOG_DOC_LLM
    + (
        "\n\nQueries use bounded HTTP responses and retries. Credentials stay out of "
        "continuation state. See README.md for deployment and operational limits."
    )
    + CATALOG_SOURCES_MD
)
SCHEMA_COMMENT = "ECB Data Portal dataflows as table functions: datasets, dimensions, code lists and observations."
SCHEMA_DOC_LLM = CATALOG_DOC_LLM
SCHEMA_DOC_MD = (
    "## main\n\n"
    + CATALOG_DOC_LLM
    + (
        "\n\nDiscover source metadata before querying observations. Use named arguments to "
        "select upstream data and ORDER BY for deterministic output."
    )
)
CATALOG_TAGS = {
    "vgi.title": "ECB Statistics",
    "vgi.subtitle": (
        "Discover European Central Bank statistical series and retrieve observations with "
        "original periods, units and source metadata."
    ),
    "vgi.doc_llm": CATALOG_DOC_LLM,
    "vgi.doc_md": CATALOG_DOC_MD,
    "vgi.source_url": SOURCE_URL,
    "vgi.icon_url": "https://query.farm/media-kit/products/vgi/vgi-logo.png",
    "vgi.license": "0BSD",
    "vgi.author": "Query.Farm",
    "vgi.copyright": "Copyright 2026 Query.Farm contributors",
    "vgi.keywords": keywords_array("ecb, economics, public data, time series, duckdb, sql"),
    "vgi.support_contact": "https://github.com/Query-farm/vgi-ecb/issues",
    "vgi.support_policy_url": SOURCE_URL + "/blob/main/README.md",
    "vgi.executable_examples": json.dumps(
        [
            {
                "name": "exchange_rates_dataflow",
                "description": "Look up the ECB exchange-rates dataflow (EXR) from the keyless ECB Data Portal API",
                "sql": "SELECT flow, name FROM ecb.main.datasets(flow := 'EXR') ORDER BY flow",
                "expected_result": [{"flow": "EXR", "name": "Exchange Rates"}],
            }
        ]
    ),
}


def function_meta(
    name: str,
    title: str,
    description: str,
    schema: pa.Schema,
    sql: str,
    *,
    extra_examples: tuple[FunctionExample, ...] = (),
) -> Any:
    """Build consistent, discoverable metadata for an authenticated table function.

    ``sql`` is the primary single-function example (it also seeds the agent task);
    ``extra_examples`` follow it, typically queries composing several functions.
    """
    types = {
        "string": "VARCHAR",
        "int64": "BIGINT",
        "double": "DOUBLE",
        "date32[day]": "DATE",
        "bool": "BOOLEAN",
        "timestamp[us, tz=UTC]": "TIMESTAMP WITH TIME ZONE",
    }
    docs = (
        description
        + " Returns typed columns "
        + ", ".join(schema.names)
        + ". "
        + (
            "The public upstream API needs no key. Amounts retain source scales; original source strings "
            "remain available in JSON. NULL arguments are rejected. Missing optional response fields "
            "return NULL. Upstream errors fail the query; SQL WHERE filters are local."
        )
    )

    class Meta:
        name: str
        description: str
        tags: dict[str, str]
        examples: list[FunctionExample]

    Meta.name = name
    Meta.description = description
    Meta.tags = {
        **object_tags(
            title=title,
            category="api",
            keywords=f"ecb, economics, time series, {name}",
            doc_llm=docs,
            doc_md=f"## {name}\n\n{docs}",
        ),
        "vgi.result_columns_schema": json.dumps(
            [
                {
                    "name": f.name,
                    "type": (
                        f"DECIMAL({f.type.precision}, {f.type.scale})"
                        if pa.types.is_decimal(f.type)
                        else types.get(str(f.type), str(f.type).upper())
                    ),
                    "description": (f.metadata or {}).get(b"comment", b"").decode(),
                }
                for f in schema
            ]
        ),
    }
    Meta.examples = [FunctionExample(sql=sql, description=title), *extra_examples]
    return Meta
