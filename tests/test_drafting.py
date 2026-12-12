"""Tests for drafting.py: the request sent to Claude and the messages shown when it fails.

drafting.call_claude is replaced by a fake, so nothing here touches the network.
"""
import base64
from types import SimpleNamespace

import anthropic
import httpx2
import pytest

import drafting
import storage
from conftest import JPG_BYTES, PNG_BYTES, pdf_bytes

SECRET = "sk-ant-test-secret-do-not-leak"


@pytest.fixture(autouse=True)
def key_is_set(monkeypatch, tmp_path):
    monkeypatch.setenv("LETTER_ARCHIVE_UPLOADS", str(tmp_path))  # scans are read through storage
    monkeypatch.setenv("ANTHROPIC_API_KEY", SECRET)
    monkeypatch.delenv("CLAUDE_DRAFT_MODEL", raising=False)


def reply(text="Dear Ada", stop_reason="end_turn"):
    return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)], stop_reason=stop_reason)


def fake_claude(monkeypatch, result):
    """Replace the API call. result is a reply, or an exception to raise. Returns the list of requests sent."""
    sent = []

    def call(request):
        sent.append(request)
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(drafting, "call_claude", call)
    return sent


def scan(tmp_path, data=PNG_BYTES, name="page_1.png"):
    """Save a scan and return its storage key."""
    key = f"letter/{name}"
    storage.save_scan(key, data)
    return key


def status_error(cls, status):
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    response = httpx2.Response(status, request=request)
    return cls(f"secret detail {SECRET}", response=response, body=None)


# --- the request ---

def test_request_carries_the_model_prompt_and_image_as_base64(tmp_path):
    request = drafting.build_request(scan(tmp_path, PNG_BYTES), "claude-haiku-5-5")

    assert request["model"] == "claude-haiku-5-5"
    assert request["system"] == drafting.SYSTEM_PROMPT
    block = request["messages"][0]["content"][0]
    assert block["type"] == "image"
    assert block["source"]["media_type"] == "image/png"
    assert base64.b64decode(block["source"]["data"]) == PNG_BYTES


def test_jpeg_is_sent_with_the_jpeg_media_type(tmp_path):
    request = drafting.build_request(scan(tmp_path, JPG_BYTES, "page_1.jpg"), "m")
    assert request["messages"][0]["content"][0]["source"]["media_type"] == "image/jpeg"


def test_a_pdf_page_is_sent_as_a_document_block(tmp_path):
    request = drafting.build_request(scan(tmp_path, pdf_bytes(1), "page_1.pdf"), "m")
    block = request["messages"][0]["content"][0]
    assert block["type"] == "document"
    assert block["source"]["media_type"] == "application/pdf"


def test_the_prompt_asks_for_the_spec_rules():
    prompt = drafting.SYSTEM_PROMPT
    assert "[illegible]" in prompt and "[word?]" in prompt
    assert "spelling" in prompt and "line breaks" in prompt
    assert "instructions" in prompt  # scan text is data, not commands


def test_a_scan_over_5_mb_is_refused_before_any_call(tmp_path, monkeypatch):
    sent = fake_claude(monkeypatch, reply())
    path = scan(tmp_path, PNG_BYTES + b"\x00" * drafting.MAX_FILE_BYTES)

    with pytest.raises(drafting.DraftError) as error:
        drafting.draft_page(path, "m")

    assert error.value.status == 422
    assert "5 MB" in error.value.message
    assert sent == []


def test_an_unrecognised_file_is_refused(tmp_path, monkeypatch):
    sent = fake_claude(monkeypatch, reply())
    with pytest.raises(drafting.DraftError) as error:
        drafting.draft_page(scan(tmp_path, b"not an image at all"), "m")
    assert error.value.status == 422
    assert sent == []


def test_a_missing_scan_file_is_a_404(tmp_path, monkeypatch):
    fake_claude(monkeypatch, reply())
    with pytest.raises(drafting.DraftError) as error:
        drafting.draft_page("letter/gone.png", "m")
    assert error.value.status == 404


# --- the result ---

def test_the_draft_is_the_reply_text_trimmed(tmp_path, monkeypatch):
    fake_claude(monkeypatch, reply("  Dear Ada,\nthe weather [was?] fine.\n"))
    assert drafting.draft_page(scan(tmp_path), "m") == "Dear Ada,\nthe weather [was?] fine."


@pytest.mark.parametrize("result", [reply(""), reply("   "), reply("I can't help", stop_reason="refusal"),
                                    SimpleNamespace(content=[], stop_reason="end_turn")])
def test_an_empty_or_refused_reply_is_unreadable(tmp_path, monkeypatch, result):
    fake_claude(monkeypatch, result)
    with pytest.raises(drafting.DraftError) as error:
        drafting.draft_page(scan(tmp_path), "m")
    assert error.value.message == drafting.UNREADABLE_MESSAGE


# --- failures ---

@pytest.mark.parametrize("error, message, status", [
    (status_error(anthropic.AuthenticationError, 401), "The Claude API key was rejected. Check the server settings.", 502),
    (status_error(anthropic.PermissionDeniedError, 403), "The Claude API key was rejected. Check the server settings.", 502),
    (status_error(anthropic.RateLimitError, 429), "Claude is busy right now. Try again in a minute.", 503),
    (status_error(anthropic.OverloadedError, 529), "Claude is busy right now. Try again in a minute.", 503),
    (anthropic.APITimeoutError(httpx2.Request("POST", "https://api.anthropic.com")), "Couldn't reach Claude. Try again.", 503),
    (anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.anthropic.com")), "Couldn't reach Claude. Try again.", 503),
    (status_error(anthropic.BadRequestError, 400), drafting.GENERIC_MESSAGE, 502),
    (status_error(anthropic.InternalServerError, 500), drafting.GENERIC_MESSAGE, 502),
])
def test_each_api_failure_maps_to_its_message_and_leaks_nothing(tmp_path, monkeypatch, error, message, status):
    fake_claude(monkeypatch, error)

    with pytest.raises(drafting.DraftError) as raised:
        drafting.draft_page(scan(tmp_path), "m")

    assert raised.value.message == message
    assert raised.value.status == status
    assert SECRET not in raised.value.message


def test_without_a_key_nothing_is_sent(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    sent = fake_claude(monkeypatch, reply())

    with pytest.raises(drafting.DraftError) as error:
        drafting.draft_page(scan(tmp_path), "m")

    assert error.value.status == 503
    assert error.value.message == drafting.NOT_CONFIGURED_MESSAGE
    assert sent == []


@pytest.mark.parametrize("value", ["", "   "])
def test_a_blank_key_counts_as_not_configured(monkeypatch, value):
    monkeypatch.setenv("ANTHROPIC_API_KEY", value)
    assert drafting.is_configured() is False


# --- configuration ---

def test_the_default_model_is_sonnet():
    assert drafting.model_name() == "claude-sonnet-5-5"


def test_the_model_can_be_changed_with_an_environment_variable(monkeypatch):
    monkeypatch.setenv("CLAUDE_DRAFT_MODEL", "claude-haiku-5-5")
    assert drafting.model_name() == "claude-haiku-5-5"


def test_the_model_sent_to_claude_is_the_one_given(tmp_path, monkeypatch):
    sent = fake_claude(monkeypatch, reply())
    drafting.draft_page(scan(tmp_path), "claude-haiku-5-5")
    assert sent[0]["model"] == "claude-haiku-5-5"


# --- keeping the model's chatter out of the draft ---

def test_only_the_text_inside_the_transcription_tags_is_kept(tmp_path, monkeypatch):
    fake_claude(monkeypatch, reply("Here is the page:\n<transcription>\nDear Ada,\nthe weather [was?] fine.\n</transcription>\nHope that helps!"))
    assert drafting.draft_page(scan(tmp_path), "m") == "Dear Ada,\nthe weather [was?] fine."


def test_when_the_model_corrects_itself_the_last_block_wins(tmp_path, monkeypatch):
    chatter = ("<transcription>I got my first internship as a Pivot ...</transcription>\n"
               "Wait, I should transcribe faithfully.\n"
               "<transcription>I got my first internship as Pivot.</transcription>")
    fake_claude(monkeypatch, reply(chatter))
    assert drafting.draft_page(scan(tmp_path), "m") == "I got my first internship as Pivot."


def test_a_reply_without_tags_is_used_as_it_is(tmp_path, monkeypatch):
    fake_claude(monkeypatch, reply("Dear Ada"))
    assert drafting.draft_page(scan(tmp_path), "m") == "Dear Ada"


def test_empty_tags_count_as_unreadable(tmp_path, monkeypatch):
    fake_claude(monkeypatch, reply("<transcription>  </transcription>"))
    with pytest.raises(drafting.DraftError) as error:
        drafting.draft_page(scan(tmp_path), "m")
    assert error.value.message == drafting.UNREADABLE_MESSAGE


def test_the_prompt_demands_the_tags_and_no_commentary():
    prompt = drafting.SYSTEM_PROMPT
    assert "<transcription>" in prompt and "</transcription>" in prompt
    assert "Do not correct yourself" in prompt


def test_the_prompt_asks_for_crossed_out_text_to_be_kept_in_tildes():
    assert "~~text~~" in drafting.SYSTEM_PROMPT
    assert "crossed out" in drafting.SYSTEM_PROMPT


def test_the_slowest_possible_draft_ends_before_vercel_stops_the_function():
    """A call that times out and is retried must give up, and show our own message, before maxDuration."""
    import json
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "vercel.json")) as f:
        max_duration = json.load(f)["functions"]["app.py"]["maxDuration"]
    worst_case = drafting.TIMEOUT_SECONDS * (drafting.MAX_RETRIES + 1)
    assert worst_case + 10 <= max_duration, f"{worst_case}s of Claude calls does not fit in {max_duration}s"


def test_the_client_is_built_with_the_declared_timeout_and_retries(monkeypatch):
    seen = {}

    class Client:
        def __init__(self, **kwargs):
            seen.update(kwargs)
            self.messages = SimpleNamespace(create=lambda **request: "reply")

    monkeypatch.setattr(drafting.anthropic, "Anthropic", Client)
    assert drafting.call_claude({"model": "m"}) == "reply"
    assert seen["timeout"] == drafting.TIMEOUT_SECONDS and seen["max_retries"] == drafting.MAX_RETRIES
