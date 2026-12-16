# Halyk Agentic Challenge

**Extract loan covenants from banking documents. Calculate the result in Python.**

[**Run the offline demo**](#quick-start) · [**See how it works**](#how-it-works) · [**Read the competition postmortem**](docs/results-and-design.md)

> **Synthetic demo:** Capital expenditure was **$1.25 million** against a **$1 million** limit. Python returns `BREACH` and identifies `TXN-DEMO-1` as evidence. The demo needs no API key or competition data. It tests the calculation, not whether a model read the document correctly.

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

### What goes in, what comes out

- **Input:** a document pack, a transaction ledger, and a submission template.
- **Output:** `submission.json` with `COMPLIANT` / `BREACH`, a calculated amount or ratio, and an evidence transaction ID when the pipeline can identify one.
- **Review:** inspect the extracted clause definitions and adjustments separately from the Python calculation. Correct arithmetic does not prove correct extraction.

### What the results show

**Repository-reported competition result:** 0.9389 on the open pack, but 0.6139 on the hidden pack (83rd of 160). The [failure analysis](docs/results-and-design.md) explains where rules fitted to the open documents missed unseen formats. This is a competition case study, not a production benchmark or a substitute for human review.

## Quick start

Python 3.11 or later, from a checkout:

```bash
git clone https://github.com/vassiliylakhonin/halyk-agentic-challenge.git
cd halyk-agentic-challenge
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/hac demo
```

`hac demo` runs one explicitly synthetic capex covenant without an API key or private competition data.

Expected output:

```json
{
  "fixture": "synthetic; not customer or competition data",
  "status": "BREACH",
  "actual": 1250000.0,
  "threshold": 1000000.0,
  "evidence_txn_id": "TXN-DEMO-1",
  "model_called": false
}
```

The synthetic capex amount exceeds the configured limit. This exercises the calculation layer; it does not test document extraction.

### Process an authorised document pack

For a real document pack, copy [.env.example](.env.example) to `.env` and fill in the key for the selected provider (OpenAI by default). Then run:

```bash
.venv/bin/hac solve \
  --docs-dir path/to/documents \
  --ledger path/to/ledger.csv \
  --template path/to/submission_template.json \
  --out submission.json \
  --team YOUR_TEAM \
  --contact-email YOUR_EMAIL \
  --samples 3
.venv/bin/hac check --submission submission.json --template path/to/submission_template.json
```

`--provider` selects OpenAI or Anthropic. CLI flags override `provider`, `model`, and `samples` in the run configuration; use `hac --config path/to/config.json solve ...` to provide a different file. Set your own team and contact email rather than relying on the competition configuration. A solve run sends document content to the configured model provider; use only material you are authorised to process there. Competition documents and answer keys are not bundled.

When an answer key is available, `hac score --submission submission.json --key path/to/ground_truth.json --cells` applies the organiser's scoring formula.

## Choose a starting point

| Your task | Start here |
| --- | --- |
| Run a synthetic covenant without a model key | [Quick start](#quick-start) and `hac demo` |
| Inspect the reusable calculation layer | [Metric and ledger code](src/hac/) |
| Understand the open-to-hidden performance gap | [Results and design notes](docs/results-and-design.md) |
| Run a document pack you are authorised to process | [Solve and check commands](#quick-start) |


## How it works

| Stage | Responsibility |
|---|---|
| Read documents | Select agreement editions, link borrower records, and recover scanned text |
| Extract specifications | Ask a model for structured clause definitions and ledger adjustments, then validate the reply against the declared schema locally before anything is computed from it |
| Compute | Evaluate the metric specification against the ledger in Python |
| Reconcile | Compare repeated readings and record agreement and extracted specifications |
| Export | Write the competition submission and check its structure against a template |

Model extraction can be wrong even when the arithmetic is exact. Some document recognition and categorisation still use rules fitted to the open pack. The pipeline's deadline-oriented fallbacks can produce a populated cell without reliable evidence; a complete submission is not a verified answer.

## Results and limitations

| Dataset | Borrowers | Score | Placing |
|---|---|---|---|
| Open pack | 12 | 0.9389 | — |
| Hidden pack | 27 | 0.6139 | 83 / 160 |

The hidden pack used document conventions that the open-pack rules did not cover. Repeatedly passing the open pack concealed those gaps. See [results and design notes](docs/results-and-design.md) for the detailed failure analysis, evidence-transaction limits, and deadline behaviour.

Outputs require human review against source documents. This is a competition implementation, not an audit or legal, financial, accounting, or compliance advice.

## Code and tests

The reusable components live under [src/hac/](src/hac/): metric specifications and evaluation, document and ledger linking, provider adapters, repeated-reading consensus, and submission scoring. [cli.py](src/hac/cli.py) defines the available commands.

```bash
.venv/bin/python -m pip install pytest
.venv/bin/python -m pytest tests -q
```

The tests run without an API key. They cover deterministic arithmetic, refusal to execute expressions as code, adjustments, entity matching, consensus, scoring, and rejection of model output that violates its declared schema. Passing them does not validate model extraction on unseen documents.

Model replies carry a schema when requested, but a schema is a request, not a guarantee. `src/hac/schema_check.py` validates every reply against that schema locally and rejects it whole on a mismatch - the clause then falls back to the rule-based reader rather than a silently defaulted field. The template-plus-validation shape follows arXiv:2510.23990; that paper covers ISDA CSA derivatives contracts, not loan covenants, so the principle transfers and its numbers do not.

## Contributing

[Open an issue](https://github.com/vassiliylakhonin/halyk-agentic-challenge/issues) with a synthetic reproduction, expected calculation, and actual output. Useful contributions include document-format edge cases, deterministic arithmetic tests, and clearer failure analysis. Do not upload private banking documents, provider keys, or competition answer keys.

## License

[MIT license](LICENSE).
