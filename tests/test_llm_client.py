import io
import json

import pytest
import llm_client
from reporting import build_factual_summary


def test_local_comment_request(monkeypatch):
    def fake_urlopen(request, timeout):
        payload = json.loads(request.data)
        assert request.full_url == "http://127.0.0.1:11434/api/generate"
        assert payload["prompt"] == "Test"
        assert payload["stream"] is False
        assert timeout == 240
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
            "horizon": "one_trading_day",
            "units": "decimal_losses",
            "metrics": {
                "historical_var": 0.013,
                "parametric_var": 0.014,
                "historical_es": 0.02,
                "monte_carlo_var": 0.015,
            },
        },
    }


@pytest.mark.parametrize("case", [
    "valid", "swapped", "invalid_json", "number",
    "missing_percentage", "changed_sign", "unsupported_number",
])
def test_structured_analysis(monkeypatch, case):
    report = analysis_report()
    metrics = {
        **report["performance"],
        **report["risk"]["metrics"],
        "confidence_level": 0.95,
    }
    result = {
        "metrics": metrics,
        "commentary": build_factual_summary(report),
    }
    if case == "swapped":
        metrics["historical_var"], metrics["parametric_var"] = (
            metrics["parametric_var"], metrics["historical_var"]
        )
    if case == "number":
        result["commentary"] = "Une perte de 99% est garantie."

    if case == "missing_percentage":
        result["commentary"] = result["commentary"].replace("12,00%", "")
    elif case == "changed_sign":
        result["commentary"] = result["commentary"].replace("-13,00%", "13,00%")
    elif case == "unsupported_number":
        result["commentary"] += " Sur 30 jours."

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
        "commentary": build_factual_summary(report),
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


@pytest.mark.parametrize(
    "commentary, rejected",
    [
        pytest.param("L’ES historique est un seuil de perte.", True, id="es_threshold"),
        pytest.param("L'Expected Shortfall représente un seuil estimé.", True, id="shortfall_threshold"),
        pytest.param("L’ES historique correspond à un seuil de perte.", True, id="es_threshold_variant"),
        pytest.param("Ces indicateurs sont des seuils de perte.", True, id="collective_threshold"),
        pytest.param("Ces indicateurs ne sont pas des pertes maximales garanties, mais plutôt des seuils de perte.", True, id="azure_observed_collective_error"),
        pytest.param("CES INDICATEURS\nNE SONT PAS DES PERTES MAXIMALES GARANTIES, MAIS PLUTÔT DES SEUILS DE PERTE.", True, id="collective_case_whitespace"),
        pytest.param("La VaR et l’ES historique sont des seuils de perte.", True, id="named_collective_threshold"),
        pytest.param("L’ES historique n’est pas un seuil de perte.", False, id="valid_es_threshold_negation"),
        pytest.param("La VaR est un seuil de perte. L’ES est une perte moyenne dans la queue défavorable.", False, id="valid_distinct_risk_definitions"),
        pytest.param("Ces indicateurs ne sont pas des pertes maximales garanties.", False, id="valid_collective_loss_limit"),
        pytest.param("Ces indicateurs ne sont pas des seuils de perte.", False, id="valid_collective_threshold_negation"),
        pytest.param("La VaR est une perte maximale.", True, id="var_maximum"),
        pytest.param("La VaR historique correspond à la perte maximale.", True, id="historical_var_maximum"),
        pytest.param("L’ES historique représente une perte maximale.", True, id="es_maximum"),
        pytest.param("L'Expected Shortfall mesure la perte maximale.", True, id="expected_shortfall_maximum"),
        pytest.param("LA VAR HISTORIQUE\n EST UNE PERTE MAXIMALE.", True, id="case_and_whitespace"),
        pytest.param("La volatilité constitue une perte maximale.", True, id="volatility_maximum"),
        pytest.param("La VaR plafonne les pertes.", True, id="var_caps_losses"),
        pytest.param("L’ES historique garantit une protection contre les pertes.", True, id="es_guarantee"),
        pytest.param("Le niveau de confiance représente la probabilité de subir une perte.", True, id="confidence_loss_probability"),
        pytest.param("Le seuil de confiance correspond à une probabilité de perte.", True, id="confidence_probability_variant"),
        pytest.param("Les performances passées garantissent les performances futures.", True, id="past_guarantees_future"),
        pytest.param("Les rendements passés ne garantissent pas les rendements futurs. La VaR est une perte maximale.", True, id="negation_does_not_hide_other_claim"),
        pytest.param("La VaR n'est pas une perte maximale.", False, id="valid_var_negation"),
        pytest.param("La VaR historique ne garantit pas une protection contre les pertes.", False, id="valid_guarantee_negation"),
        pytest.param("L’ES historique représente une perte moyenne dans la queue défavorable.", False, id="valid_es_mean"),
        pytest.param("La volatilité mesure la dispersion des rendements.", False, id="valid_volatility"),
        pytest.param("Le niveau de confiance n'est pas la probabilité de subir une perte.", False, id="valid_confidence_negation"),
        pytest.param("Les performances passées ne garantissent pas les performances futures.", False, id="valid_past_performance_limit"),
        pytest.param("L'ES ne plafonne pas les pertes.", False, id="valid_loss_cap_negation"),
        pytest.param("La VaR est un seuil estimé. L’ES n’est pas une perte maximale.", False, id="valid_combined_definitions"),
    ],
)
def test_additional_commentary_reference_cases(monkeypatch, commentary, rejected):
    report = analysis_report()
    result = {
        "metrics": {
            **report["performance"],
            **report["risk"]["metrics"],
            "confidence_level": report["risk"]["confidence_level"],
        },
        "commentary": build_factual_summary(report) + " " + commentary,
    }
    monkeypatch.setattr(
        llm_client,
        "generate_local_comment",
        lambda prompt, *, format_schema=None: json.dumps(result, ensure_ascii=False),
    )
    if rejected:
        with pytest.raises(ValueError, match="Misleading financial commentary"):
            llm_client.generate_local_analysis(report)
    else:
        assert llm_client.generate_local_analysis(report) == result


@pytest.mark.parametrize("origin,expected", [
    (None, "http://127.0.0.1:11434/api/generate"),
    ("https://riskpilot-llm.internal.example/", "https://riskpilot-llm.internal.example/api/generate"),
    ("http://localhost:11434", "http://localhost:11434/api/generate"),
    ("http://[::1]:11434", "http://[::1]:11434/api/generate"),
])
def test_ollama_request_uses_configured_origin(monkeypatch, origin, expected):
    if origin is None:
        monkeypatch.delenv("RISKPILOT_OLLAMA_URL", raising=False)
    else:
        monkeypatch.setenv("RISKPILOT_OLLAMA_URL", origin)

    def fake_urlopen(request, timeout):
        assert request.full_url == expected
        return io.BytesIO(b'{"response":"Test","done":true,"done_reason":"stop"}')

    monkeypatch.setattr(llm_client, "urlopen", fake_urlopen)
    assert llm_client.generate_local_comment("Test") == "Test"


@pytest.mark.parametrize("origin", [
    "", "http://remote.example", "ftp://remote.example", "https://",
    "https://user:password@remote.example", "https://remote.example/api/generate",
    "https://remote.example?key=value", "https://remote.example/#section",
    "https://remote.example:invalid", "https://remote.example:70000",
    "https://remote.example:0", "https://bad host.example",
])
def test_invalid_origin_fails_before_network_call(monkeypatch, origin):
    monkeypatch.setenv("RISKPILOT_OLLAMA_URL", origin)

    def unexpected_request(*args, **kwargs):
        pytest.fail("Invalid origin must not trigger a network request")

    monkeypatch.setattr(llm_client, "urlopen", unexpected_request)
    with pytest.raises(ValueError, match="RISKPILOT_OLLAMA_URL"):
        llm_client.generate_local_comment("Test")


@pytest.mark.parametrize("api_key", [None, "a" * 64])
def test_ollama_server_auth_header(monkeypatch, api_key):
    monkeypatch.setenv("RISKPILOT_OLLAMA_URL", "https://llm.example.com")
    if api_key is None:
        monkeypatch.delenv("RISKPILOT_OLLAMA_API_KEY", raising=False)
    else:
        monkeypatch.setenv("RISKPILOT_OLLAMA_API_KEY", api_key)

    def fake_urlopen(request, timeout):
        expected = None if api_key is None else "Bearer " + api_key
        assert request.get_header("Authorization") == expected
        assert api_key is None or api_key.encode() not in request.data
        assert request.full_url == "https://llm.example.com/api/generate"
        return io.BytesIO(b'{"response":"Bonjour","done":true,"done_reason":"stop"}')

    monkeypatch.setattr(llm_client, "urlopen", fake_urlopen)
    assert llm_client.generate_local_comment("Test") == "Bonjour"


@pytest.mark.parametrize("api_key", ["short", "A" * 64, "a" * 63 + "\nX: bad"])
def test_ollama_rejects_bad_secret_before_network(monkeypatch, api_key):
    monkeypatch.setenv("RISKPILOT_OLLAMA_API_KEY", api_key)
    def unexpected_request(*args, **kwargs):
        pytest.fail("Invalid secret must be rejected before networking.")
    monkeypatch.setattr(llm_client, "urlopen", unexpected_request)
    with pytest.raises(ValueError, match="configuration") as error:
        llm_client.generate_local_comment("Test")
    assert api_key not in str(error.value)



@pytest.mark.parametrize("horizon,expected_label", [
    ("one_calendar_day", "sur un jour calendaire"),
    ("one_observation_interval", "durée variable"),
])
def test_crypto_and_mixed_horizons_reach_llm_and_validation(monkeypatch, horizon, expected_label):
    report = analysis_report()
    report["risk"]["horizon"] = horizon
    result = {
        "metrics": {**report["performance"], **report["risk"]["metrics"],
                    "confidence_level": report["risk"]["confidence_level"]},
        "commentary": build_factual_summary(report),
    }
    def fake_generate(prompt, *, format_schema=None):
        assert expected_label in prompt
        return json.dumps(result, ensure_ascii=False)
    monkeypatch.setattr(llm_client, "generate_local_comment", fake_generate)
    assert llm_client.generate_local_analysis(report) == result
