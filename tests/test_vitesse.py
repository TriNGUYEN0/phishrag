"""Tests of the speed settings (branch "vitesse"): keep_alive, num_thread, warm-up of the LLM.

What must hold: the settings only add fields to the request sent to Ollama; without them, the
request is exactly the one of Étape 8; the warm-up loads the model with the SAME runner options as
the questions (otherwise Ollama would load it twice); the tests never call a real Ollama.
HTTP is replaced by a fake httpx.post that records the requests.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fastapi.testclient import TestClient  # noqa: E402

from phishrag import api  # noqa: E402
from phishrag.api import Services, create_app, warm_up_llm  # noqa: E402
from phishrag.config import llm_settings  # noqa: E402
from phishrag.rag import LLMClient, LLMUnavailableError  # noqa: E402

ANSWER = {"message": {"content": "Réponse [1]."}, "prompt_eval_count": 10, "eval_count": 5,
          "prompt_eval_duration": 1e9, "eval_duration": 1e9, "load_duration": 0}


@pytest.fixture
def requests_sent(monkeypatch):
    sent = []

    def fake_post(url, json=None, timeout=None, **kwargs):
        sent.append((url, json))
        return httpx.Response(200, json=ANSWER if url.endswith("/api/chat") else {"done": True},
                              request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", fake_post)
    return sent


def client(**extra) -> LLMClient:
    settings = {**llm_settings(), "provider": "ollama", "base_url": "http://localhost:11434/v1",
                "keep_alive": None, "num_thread": None}
    settings.update(extra)
    return LLMClient(settings)


def test_without_speed_settings_the_request_is_unchanged(requests_sent):
    client().chat([{"role": "user", "content": "q"}])
    url, payload = requests_sent[0]
    assert url.endswith("/api/chat")
    assert "keep_alive" not in payload and "num_thread" not in payload["options"]
    assert set(payload["options"]) == {"temperature", "seed", "num_predict", "num_ctx"}


def test_keep_alive_and_num_thread_are_sent(requests_sent):
    client(keep_alive="1h", num_thread=8).chat([{"role": "user", "content": "q"}])
    _, payload = requests_sent[0]
    assert payload["keep_alive"] == "1h"           # top-level field of Ollama, not an option
    assert payload["options"]["num_thread"] == 8


def test_speed_settings_do_not_touch_the_answer_settings(requests_sent):
    plain, fast = client(), client(keep_alive="1h", num_thread=8)
    plain.chat([{"role": "user", "content": "q"}])
    fast.chat([{"role": "user", "content": "q"}])
    a, b = requests_sent[0][1], requests_sent[1][1]
    for key in ("temperature", "seed", "num_predict", "num_ctx"):
        assert a["options"][key] == b["options"][key]
    assert a["messages"] == b["messages"] and a["model"] == b["model"]


def test_warm_up_loads_the_model_with_the_same_runner_options(requests_sent):
    llm = client(keep_alive="1h", num_thread=8)
    llm.chat([{"role": "user", "content": "q"}])
    llm.warm_up()
    chat, warm = requests_sent[0][1], requests_sent[1]
    assert warm[0].endswith("/api/generate")
    assert warm[1]["prompt"] == "" and warm[1]["model"] == llm.model    # empty prompt = load only
    assert warm[1]["options"] == chat["options"] and warm[1]["keep_alive"] == "1h"


def test_warm_up_failure_is_a_clear_error(monkeypatch):
    def refused(*args, **kwargs):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(httpx, "post", refused)
    with pytest.raises(LLMUnavailableError, match="préchauffage"):
        client().warm_up()


def test_warm_up_is_skipped_for_lm_studio(requests_sent):
    assert client(provider="lmstudio").warm_up() == 0.0
    assert requests_sent == []


def test_warm_up_log_says_when_it_is_done(caplog):
    class Llm:
        model = "fake"

        def warm_up(self):
            return 1.5

    with caplog.at_level(logging.INFO):
        warm_up_llm(Llm(), logging.getLogger("test"))
    assert "terminé en 1.5 s" in caplog.text


def test_warm_up_without_ollama_only_logs_a_warning(caplog):
    class Llm:
        model = "fake"

        def warm_up(self):
            raise LLMUnavailableError("Ollama absent")

    with caplog.at_level(logging.INFO):
        warm_up_llm(Llm(), logging.getLogger("test"))   # no exception: the API keeps working
    assert "impossible" in caplog.text


def test_the_api_warms_the_llm_only_when_asked(monkeypatch):
    calls = []
    monkeypatch.setattr(api, "warm_up_llm", lambda llm, log: calls.append(llm))

    class Store:
        pass

    services = Services(store=Store(), llm="fake-llm")
    with TestClient(create_app(services, preload=False)):           # tests: services given -> no warm-up
        pass
    assert calls == []
    with TestClient(create_app(services, preload=False, warm_llm=True)):
        pass
    import time
    for _ in range(50):          # the warm-up runs in a thread
        if calls:
            break
        time.sleep(0.02)
    assert calls == ["fake-llm"]
