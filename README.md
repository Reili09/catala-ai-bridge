# Catala-AI-Bridge

Deterministic legal evaluation bridge pairing **Catala (1.3.2)** with **Python** so AI/LLM components only extract and structure inputs while formal legal logic remains auditable and deterministic.

## Architecture

- `law/housing_subsidy.catala_en` — Literate legal specification and type-checked rules for the simplified Housing Assistance Act.
- `tests/test_housing_subsidy.catala_en` — Test suite executed via `clerk test`.
- `bridge/subsidy_bridge.py` — Validates structured JSON payloads and invokes `catala interpret` via `subprocess` to compute `monthly_benefit`.

## Prerequisites

- `opam` with **Catala 1.3.2** and `clerk` initialized (`clerk start`).
- Python 3.10+.

## Usage

```bash
clerk typecheck
clerk test
python3 bridge/subsidy_bridge.py
```
