"""Tests of the scoring and the baseline of run_eval.py (fake LLM, no Docker)."""

import json
from pathlib import Path

import baseline
import dataset
import run_eval
from agent.tests.fake_llm import FakeLLM, text_reply


def label_bug(file: str, related: list[str] | None = None) -> dataset.Bug:
    label = {"file": file, "related_locations": [{"file": path, "line": 1} for path in related or []]}
    return dataset.Bug("bug-99", 99, "bug-99.patch", "test", label)


SERVICE = "src/main/java/com/shopflow/orders/order/OrderService.java"
REQUEST = "src/main/java/com/shopflow/orders/order/dto/CreateOrderRequest.java"


def test_java_file_is_found_by_class_name() -> None:
    assert run_eval.names_file("OrderService.create ignores the result", SERVICE)


def test_class_name_inside_a_longer_name_does_not_count() -> None:
    assert not run_eval.names_file("see OrderServiceTest", SERVICE)


def test_config_file_is_found_by_file_name() -> None:
    assert run_eval.names_file("the setting in application.yml is wrong", "src/main/resources/application.yml")


def test_location_any_accepts_a_related_file() -> None:
    bug = label_bug(SERVICE, related=[REQUEST])

    scores = run_eval.location_scores(bug, "CreateOrderRequest has no constraint on items")

    assert scores == {"location_main": False, "location_any": True}


def test_score_checks_hints_of_level_1_and_3() -> None:
    full = {"answer": {
        "diagnosis": "OrderService.create calls total.add(lineTotal) without assigning the result.",
        "hint_1": "The total looks wrong when there is more than one item. Where is it computed?",
        "hint_2": "Look at the loop in the service.",
        "hint_3": "Call total.add(lineTotal) and keep its result.",
    }}

    scores = run_eval.score(label_bug(SERVICE), full)

    assert scores["location_main"] is True
    assert scores["hint_1_ok"] is True
    assert scores["hint_3_ok"] is False
    assert "leaks_identifiers" in scores["hint_3_reasons"]


def test_model_dir_name_is_safe_for_paths() -> None:
    assert run_eval.model_dir_name("baidu/ernie-5.5-flash-preview:free") == "baidu_ernie-5.5-flash-preview_free"


def make_variant(tmp_path: Path) -> Path:
    java = tmp_path / "src" / "main" / "java" / "Demo.java"
    java.parent.mkdir(parents=True)
    java.write_text("class Demo {}", encoding="utf-8")
    config = tmp_path / "src" / "main" / "resources" / "application.yml"
    config.parent.mkdir(parents=True)
    config.write_text("server:\n  port: 8080\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("not source", encoding="utf-8")
    return tmp_path


def test_baseline_message_has_inputs_and_every_source_file(tmp_path: Path) -> None:
    variant = make_variant(tmp_path)

    message = baseline.build_message("ticket text", "1 failed", "INFO ok\nERROR boom", variant)

    assert "ticket text" in message and "1 failed" in message
    assert "ERROR boom" in message and "INFO ok" not in message
    assert "File src/main/java/Demo.java:\nclass Demo {}" in message
    assert "File src/main/resources/application.yml:" in message
    assert "not source" not in message


def test_baseline_is_one_request_without_tools_and_system_prompt(tmp_path: Path) -> None:
    llm = FakeLLM([text_reply("The bug is in Demo.")])

    reply = baseline.ask(llm, "find the bug")

    assert reply.content == "The bug is in Demo."
    assert len(llm.requests) == 1
    assert llm.requests[0]["tools"] is None
    assert [message["role"] for message in llm.requests[0]["messages"]] == ["user"]


def test_summary_counts_answered_bugs(tmp_path: Path) -> None:
    for bug_id, location in [("bug-03", True), ("bug-04", False)]:
        (tmp_path / bug_id).mkdir()
        result = {"bug": bug_id, "category": "x", "status": "answered", "location_main": location,
                  "location_any": True, "hint_1_ok": True, "hint_1_reasons": [],
                  "hint_3_ok": True, "hint_3_reasons": [], "requests": 3, "tool_calls": 2}
        (tmp_path / bug_id / "result.json").write_text(json.dumps(result), encoding="utf-8")

    summary = run_eval.write_summary(tmp_path, "test-model").read_text(encoding="utf-8")

    assert "Answered: 2 of 2." in summary
    assert "Location (main file): 1/2." in summary


def test_manual_scores_are_added_to_the_summary(tmp_path: Path) -> None:
    run_eval.write_manual_template(tmp_path, [label_bug(SERVICE)])
    (tmp_path / "manual-scores.csv").write_text(
        "bug,cause_correct,spoiler_1,spoiler_3,useful_1,useful_3,notes\n"
        "bug-99,1,0,1,4,5,\n", encoding="utf-8")

    lines = run_eval.manual_lines(run_eval.read_manual_scores(tmp_path))

    assert "- cause correct: 1/1" in lines
    assert "- spoiler at level 1: 0/1, level 3: 1/1" in lines
    assert "- usefulness level 3: mean 5.0 of 5" in lines


PER_MINUTE_ERROR = "RateLimitError: Error code: 429 - {'provider_error_code': 'tpm_rate_limit_exceeded'}"
DAILY_ERROR = "RateLimitError: Error code: 429 - {'limit_source': 'openrouter_free_tier_daily'}"


def test_rate_limit_kind_reads_the_error_metadata() -> None:
    assert run_eval.rate_limit_kind(PER_MINUTE_ERROR) == "per_minute"
    assert run_eval.rate_limit_kind(DAILY_ERROR) == "daily"
    assert run_eval.rate_limit_kind("RateLimitError: 429") == "unknown"


def scripted_runs(results: list[dict]):
    calls = []

    def run_once() -> dict:
        calls.append(1)
        return results[len(calls) - 1]

    return run_once, calls


def test_per_minute_limit_waits_and_retries() -> None:
    limited = {"status": "rate_limited", "rate_limit": "per_minute"}
    run_once, calls = scripted_runs([limited, limited, {"status": "answered"}])
    waits: list[float] = []

    result = run_eval.run_with_retries(run_once, sleep=waits.append)

    assert result == {"status": "answered"}
    assert len(calls) == 3
    assert waits == [run_eval.PER_MINUTE_WAIT_SECONDS] * 2


def test_daily_limit_is_not_retried() -> None:
    daily = {"status": "rate_limited", "rate_limit": "daily"}
    run_once, calls = scripted_runs([daily])
    waits: list[float] = []

    result = run_eval.run_with_retries(run_once, sleep=waits.append)

    assert result == daily
    assert len(calls) == 1 and waits == []


def test_retries_stop_after_the_limit() -> None:
    limited = {"status": "rate_limited", "rate_limit": "per_minute"}
    run_once, calls = scripted_runs([limited] * (run_eval.PER_MINUTE_RETRIES + 1))
    waits: list[float] = []

    result = run_eval.run_with_retries(run_once, sleep=waits.append)

    assert result == limited
    assert len(calls) == run_eval.PER_MINUTE_RETRIES + 1
    assert len(waits) == run_eval.PER_MINUTE_RETRIES
