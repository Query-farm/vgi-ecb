<p align="center">
  <a href="https://query.farm">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://query.farm/media-kit/logo/wordmark-dark.svg">
      <img src="https://query.farm/media-kit/logo/wordmark-light.svg" alt="Query.Farm" width="300">
    </picture>
  </a>
</p>

<h1 align="center">vgi-ecb</h1>

<p align="center">
  <a href="https://github.com/Query-farm/vgi-ecb/actions/workflows/ci.yml"><img src="https://github.com/Query-farm/vgi-ecb/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/Query-farm/vgi-ecb/releases/latest"><img src="https://img.shields.io/github/v/release/Query-farm/vgi-ecb?sort=semver&color=45632F" alt="Latest release"></a>
  <a href="https://query.farm/products/orchard/connectors/ecb/"><img src="https://img.shields.io/badge/docs-Orchard-D9A441" alt="Documentation on Orchard"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-0BSD-blue" alt="License: 0BSD"></a>
  <a href="https://query.farm/vgi/"><img src="https://query.farm/media-kit/shields/vgi-worker.svg" alt="vgi worker: query.farm" height="20"></a>
</p>

<p align="center"><b>vgi-ecb</b> · a <a href="https://query.farm/vgi/">VGI</a> worker by <a href="https://query.farm">Query.Farm</a></p>

Python VGI worker for European Central Bank statistics. It exposes five typed SQL
functions with discovery metadata, original source values and HTTP bearer authentication.

<p align="center">
  <a href="https://query.farm/products/orchard/connectors/ecb/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://query.farm/media-kit/products/orchard/orchard-banner-dark.png">
      <img src="https://query.farm/media-kit/products/orchard/orchard-banner-light.png" alt="Documentation and hosting on Orchard: every function and table with runnable examples; run it yourself or let Query.Farm host it" width="640">
    </picture>
  </a>
</p>

## Quick start

```sql
SET allow_extension_repositories = 'allowed';

CREATE EXTENSION REPOSITORY IF NOT EXISTS query_farm
    WITH PREFIX 'https://duckdb-extensions.query.farm';

INSTALL vgi FROM query_farm;
LOAD vgi FROM query_farm;

ATTACH 'ecb' AS ecb (
  TYPE vgi,
  LOCATION 'uvx --from git+https://github.com/Query-farm/vgi-ecb@v0.2.0 vgi-ecb-worker'
);

-- Look up the ECB exchange-rates dataflow (EXR) from the keyless ECB Data
-- Portal API
SELECT flow, name FROM ecb.main.datasets(flow := 'EXR') ORDER BY flow;

-- Discover ECB dimensions
SELECT dimension, position, codelist
FROM ecb.main.dimensions('EXR')
ORDER BY position NULLS LAST, dimension;

-- Discover ECB dimension codes
SELECT code, name
FROM ecb.main.codes('CL_CURRENCY')
WHERE code IN ('USD','EUR')
ORDER BY code;
```

## Documentation

- **[Orchard: vgi-ecb](https://query.farm/products/orchard/connectors/ecb/)**: every function and table, with examples you can run, and setup for each way to run the worker (release binary, signed Docker image, or your own server).
- [Catalog reference](https://query.farm/products/orchard/connectors/ecb/#catalog): the full list of functions and tables with their arguments and columns.
- [Executed notebooks](notebooks/README.md): worked analyses using the published worker.
- [What is VGI?](https://query.farm/vgi/): the protocol that connects workers like this one to DuckDB.

## Discover parameter values

The development version adds `dimension_codes()`. To run the examples below
against this checkout, run `make build` and attach its local executable:

```sql
ATTACH 'ecb' AS ecb (TYPE vgi,
  LOCATION '/absolute/path/to/vgi-ecb/.venv/bin/vgi-ecb-worker');
```

Start with the catalog rather than a guessed dataset or series key:

```sql
-- 1. Find a dataflow ID, its maintaining agency and version.
SELECT flow, name, agency, version
FROM ecb.main.datasets()
ORDER BY flow;

-- 2. Discover its ordered key components and their labels in one request.
SELECT dimension, position, code, name
FROM ecb.main.dimension_codes('EXR')
ORDER BY position, code;

-- Optionally inspect just one dimension, without knowing its code-list ID.
SELECT code, name, codelist, codelist_agency, codelist_version
FROM ecb.main.dimension_codes('EXR', dimension := 'CURRENCY')
WHERE name ILIKE '%dollar%'
ORDER BY code;

-- 3. Check which combinations actually exist; an empty component is a wildcard.
SELECT series_key, title, unit
FROM ecb.main.series('EXR', '.USD.EUR.SP00.A')
ORDER BY series_key;

-- 4. Retrieve observations for a selected series.
SELECT period, value, unit
FROM ecb.main.observations('EXR', 'D.USD.EUR.SP00.A',
  start_period := '2024-01-02', end_period := '2024-01-05')
ORDER BY period;
```

For `EXR`, the key positions are `FREQ.CURRENCY.CURRENCY_DENOM.EXR_TYPE.EXR_SUFFIX`.
Thus `D.USD.EUR.SP00.A` selects daily US dollar/euro spot rates with suffix `A`.
Use `+` for alternatives (`D.USD+JPY.EUR.SP00.A`); an empty key selects all series.
Narrow large requests using keys and period arguments. `max_rows` caps returned
rows after retrieval; it does not limit the upstream request.

Code lists describe permitted component values. They do **not** guarantee that
every combination has observations in the selected period. `series()` checks
existing combinations. Time is not a series-key component. `dimension_codes()`
omits time and dimensions without a code list; `dimensions()` still shows them.

| String argument | How to discover or construct it |
| --- | --- |
| `flow` | `datasets().flow`, case-sensitive, e.g. `EXR`. Only `datasets()` uses `all` to list flows. |
| `dimension` | `dimensions(flow).dimension`, e.g. `CURRENCY`; empty in `dimension_codes()` means all enumerated non-time dimensions. |
| `codelist` | `dimensions(flow).codelist`, e.g. `CL_CURRENCY`. `dimension_codes()` resolves this automatically. |
| `agency`, `version` | For flows, use `datasets().agency` and `.version`. For `codes()`, use `dimensions(flow).codelist_agency` and `.codelist_version`. `latest` selects the newest artifact. |
| `key` | Join dimension codes in `position` order with dots; use `series()` to find existing keys. |
| `language` | Two lowercase language letters, e.g. `en`, `de`, `fr`. Falls back to English, then the first available label. This is a preference, not a fixed list of translations. |
| `start_period`, `end_period` | Native SDMX period: `2024`, `2024-S1`, `2024-Q1`, `2024-01`, `2024-W01`, or `2024-01-02`. Use matching formats for the two bounds; empty is open. |
| `updated_after` | ISO timestamp with timezone, e.g. `2024-01-01T00:00:00Z`; empty disables incremental filtering. |

`dimension_codes()` follows the exact code-list agency and version referenced by
the flow's structure. When calling `codes()` yourself, pass those fields explicitly
instead of assuming that the default agency and latest version match the structure:

```sql
SELECT dimension, position, codelist, codelist_agency, codelist_version
FROM ecb.main.dimensions('EXR')
ORDER BY position NULLS LAST, dimension;

-- Use the values returned above (these are the EXR currency reference).
SELECT code, name
FROM ecb.main.codes('CL_CURRENCY', agency := 'ECB', version := '1.0')
ORDER BY code;

-- Read the same argument hints exposed to SQL tools and coding agents.
SELECT function_name, arg_name, arg_description, arg_choices, arg_pattern
FROM vgi_function_arguments(catalog := 'ecb')
ORDER BY function_name, arg_name;
```

VGI supports fixed `choices` on arguments, but ECB's flows and code lists are live,
versioned metadata. Freezing them into enums would reject newly published values
and would not express the dependencies between flow, dimension and code. These
lookup functions provide that discovery without changing the existing VARCHAR
signatures. SQL NULL arguments are rejected; use the documented empty-string
sentinels where supported.

<p align="center">
  <a href="https://query.farm/vgi/"><img src="https://query.farm/media-kit/products/vgi/vgi-logo.png" alt="VGI: Vector Gateway Interface" width="160"></a>
</p>

## Development

```sh
make check   # everything CI runs: lint, unit tests, SQL tests, metadata lint
```

## License

0BSD, see [LICENSE](LICENSE). Written by [Query.Farm](https://query.farm).

Copyright 2026 Query Farm LLC - https://query.farm
