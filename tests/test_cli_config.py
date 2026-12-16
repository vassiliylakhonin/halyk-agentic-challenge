"""CLI regression: config defaults and explicit flags reach solve without a model call."""

import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from hac.cli import main


@pytest.mark.parametrize(
    ("overrides", "expected"),
    [
        ([], ("anthropic", "model-in-config", 7)),
        (["--provider", "openai", "--llm-model", "model-on-cli", "--samples", "2"],
         ("openai", "model-on-cli", 2)),
    ],
)
def test_solve_model_config_precedence(tmp_path, monkeypatch, overrides, expected):
    monkeypatch.chdir(tmp_path)
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({
        "provider": "anthropic", "model": "model-in-config", "samples": 7,
        "team": "Test", "contact_email": "test@example.com", "out_dir": str(tmp_path / "traces"),
    }), encoding="utf-8")
    mock_solve = Mock(return_value=SimpleNamespace(summary=lambda: {}, adjustments=[], traces=[]))
    monkeypatch.setattr("hac.solve.solve", mock_solve)
    assert main(["--config", str(cfg), "solve", "--docs-dir", "docs", "--ledger",
                 "ledger.csv", "--template", "template.json", *overrides]) == 0
    kwargs = mock_solve.call_args.kwargs
    assert (kwargs["provider"], kwargs["model"], kwargs["samples"]) == expected
