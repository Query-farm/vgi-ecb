# Changelog

## 0.2.1 (2026-12-06)

- Dependency updates:
  - Bump the actions group with 4 updates (#6)
  - Bump ruff from 0.17.4 to 0.17.6 in the python group (#7)

## 0.2.0 (2026-11-25)

- Speaks VGI protocol 3.4: require vgi-python `>=0.55.2,<0.56`; uv.lock re-locked. This release
  needs Haybarn 2.0.1 (or stock DuckDB 2.0 with `INSTALL vgi FROM query_farm`): Haybarn 2.0.0
  loads a 3.3 `vgi` extension that cannot attach it.
- SQL tests run on haybarn-unittest 2.0.1rc3 (CI and Makefile).
- New `serve` extra (`vgi-python[http,oauth]`); the Docker image installs it, so the image runs in
  Orchard hosted mode (`VGI_ORCHARD_HOSTED=1` with VGI_JWT_ISSUER, VGI_JWT_AUDIENCE,
  VGI_JWT_JWKS_URI and VGI_SIGNING_KEY). The Docker HEALTHCHECK uses `HEAD /health`, which
  stays anonymous in hosted mode.

## 0.1.4 (2026-11-16)

- Move to Python 3.14: `requires-python >=3.14`, CI, the Docker image and lint tooling target 3.14.
- The HTTP User-Agent reports the real version (`vgi-ecb/0.1.4`).

## 0.1.3 (2026-11-16)

- Bump vgi-python to 0.52.2.

## 0.1.2 (unreleased)

- Docs link to the ECB Data Portal API: the catalog documentation now ends with a
  "Sources and references" section linking the upstream service, its API
  documentation and where to get an API key (VGI183).
- The `main` schema comment is now a short one-line summary, so the schema's
  `vgi.doc_md` adds detail instead of repeating it (VGI102).
- The catalog's executable example now calls the worker instead of only
  querying DuckDB's own catalog (`duckdb_functions()`): `ecb.main.datasets(flow := 'EXR')` looks up the exchange-rates dataflow.

## 0.1.1 (2026-11-14)

- The catalog comment is now one plain-text sentence saying what the worker covers (rule
  VGI001). The longer Markdown description stays in the catalog's `vgi.doc_md` and
  `vgi.doc_llm` tags.
- Verify HTTPS against the operating-system trust store (truststore). Standalone Python
  builds such as uv's ship without a usable CA bundle, so every live request failed with
  "network request failed".
- Composed example queries: observations or series decoded through codes() code lists,
  plus a composed agent test task.

## 0.1.0

Initial European Central Bank worker with five typed SQL functions, authenticated HTTP,
source-aware parsing, bounded retries and reproducible engine/artifact contracts.
