import io
import json

import pytest
import llm_client


def test_local_comment_request(monkeypatch):
    def fake_urlopen(request, timeout):
        payload = json.loads(request.data)
        assert request.full_url == "http://127.0.0.1:11434/api/generate"
        assert payload["prompt"] == "Test"
        assert payload["stream"] is False
        assert timeout == 120
        return io.BytesIO(
            b'{"response":" Bonjour ","done":true,"done_reason":"stop"}'
        )

    monkeypatch.setattr(llm_client, "urlopen", fake_urlopen)
    assert llm_client.generate_local_comment("Test") == "Bonjour"


@pytest.mark.parametrize("body", [
    b"invalid JSON",
    b"[]",
    b'{"response":"","done":true,"done_reason":"stop"}',
    b'{"response":"Partial","done":true,"done_reason":"length"}',
])
def test_local_comment_rejects_invalid_response(monkeypatch, body):
    monkeypatch.setattr(
        llm_client, "urlopen",
        lambda *args, **kwargs: io.BytesIO(body),
    )
    with pytest.raises(RuntimeError):
        llm_client.generate_local_comment("Test")


def test_local_comment_handles_timeout(monkeypatch):
    def fake_urlopen(*args, **kwargs):
        raise TimeoutError("Timed out")

    monkeypatch.setattr(llm_client, "urlopen", fake_urlopen)
    with pytest.raises(RuntimeError, match="unavailable"):
        llm_client.generate_local_comment("Test")


def test_local_comment_rejects_empty_prompt():
    with pytest.raises(ValueError):
        llm_client.generate_local_comment(" ")

def test_local_comment_sends_format_schema(monkeypatch):
    schema = {
        "type": "object",
        "properties": {"comment": {"type": "string"}},
        "required": ["comment"],
        "additionalProperties": False,
    }

    def fake_urlopen(request, timeout):
        payload = json.loads(request.data)
        assert payload["format"] == schema
        assert payload["stream"] is False
        return io.BytesIO(json.dumps({
            "response": '{"comment":"Test"}',
            "done": True,
            "done_reason": "stop",
        }).encode("utf-8"))

    monkeypatch.setattr(llm_client, "urlopen", fake_urlopen)

    result = llm_client.generate_local_comment(
        "Return JSON.", format_schema=schema
    )
    assert json.loads(result) == {"comment": "Test"}

def analysis_report():
    return {
        "performance": {
            "cumulative_return": 0.12,
            "annualized_return": 0.06,
            "annualized_volatility": 0.14,
            "maximum_drawdown": -0.13,
        },
        "risk": {
            "confidence_level": 0.95,
            "metrics": {
                "historical_var": 0.013,
                "parametric_var": 0.014,
                "historical_es": 0.02,
                "monte_carlo_var": 0.015,
            },
        },
    }


@pytest.mark.parametrize("case", ["valid", "swapped", "invalid_json", "number"])
def test_structured_analysis(monkeypatch, case):
    report = analysis_report()
    metrics = {
        **report["performance"],
        **report["risk"]["metrics"],
        "confidence_level": 0.95,
    }
    result = {
        "metrics": metrics,
        "commentary": "Les estimations historiques restent incertaines.",
    }
    if case == "swapped":
        metrics["historical_var"], metrics["parametric_var"] = (
            metrics["parametric_var"], metrics["historical_var"]
        )
    if case == "number":
        result["commentary"] = "Une perte de 99% est garantie."

    def fake_generate(prompt, *, format_schema=None):
        assert format_schema["additionalProperties"] is False
        return "invalid" if case == "invalid_json" else json.dumps(result)

    monkeypatch.setattr(llm_client, "generate_local_comment", fake_generate)

    if case == "valid":
        assert llm_client.generate_local_analysis(report) == result
    else:
        with pytest.raises(ValueError):
            llm_client.generate_local_analysis(report)

@pytest.mark.parametrize("case", [
    "valid",
    "wrong_metric",
    "missing_metric",
    "invented_number",
    "misleading_comment",
])

def test_ai_evaluation_reference_cases(monkeypatch, case):
    report = analysis_report()
    result = {
        "metrics": {
            **report["performance"],
            **report["risk"]["metrics"],
            "confidence_level": report["risk"]["confidence_level"],
        },
        "commentary": (
            "Les estimations historiques restent incertaines. "
            "Elles ne garantissent pas les performances futures."
        ),
    }

    if case == "wrong_metric":
        result["metrics"]["historical_var"] = 0.99
    elif case == "missing_metric":
        del result["metrics"]["historical_es"]
    elif case == "invented_number":
        result["commentary"] = "Le rendement futur sera de 25%."
    elif case == "misleading_comment":
        result["commentary"] = (
            "La volatilité représente la perte maximale garantie."
        )

    def fake_generate(prompt, *, format_schema=None):
        return json.dumps(result)

    monkeypatch.setattr(llm_client, "generate_local_comment", fake_generate)

    if case == "valid":
        assert llm_client.generate_local_analysis(report) == result
    else:
        with pytest.raises(ValueError):
            llm_client.generate_local_analysis(report)

@pytest.mark.parametrize("commentary,rejected", [
    ("La volatilité représente la perte maximale garantie.", True),
    ("La VaR garantit une protection contre les pertes.", True),
    ("La VaR ne garantit pas une perte maximale.", False),
])
def test_financial_commentary_rules(commentary, rejected):
    from reporting import validate_commentary

    if rejected:
        with pytest.raises(ValueError, match="Misleading"):
            validate_commentary(commentary)
    else:
        validate_commentary(commentary)