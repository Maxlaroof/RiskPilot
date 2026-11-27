import json
from urllib.request import Request, urlopen


def generate_local_comment(prompt):
    """Return unvalidated LLM text from the local Ollama server."""
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt must not be empty.")

    request = Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps({
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0, "num_predict": 512},
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError) as exc:
        raise RuntimeError("Ollama unavailable or invalid response.") from exc

    if not isinstance(result, dict):
        raise RuntimeError("Invalid Ollama response.")

    text = result.get("response")
    if (
        result.get("done") is not True
        or result.get("done_reason") != "stop"
        or not isinstance(text, str)
        or not text.strip()
    ):
        raise RuntimeError("Empty or incomplete Ollama response.")

    return text.strip()