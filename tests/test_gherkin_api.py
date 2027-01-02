"""pytest-bdd bindings for API scenarios in features/o-my-debrief.feature."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pytest_bdd import given, parsers, scenario, then, when

from omy_debrief.demo.generate import MISSION_ID, write_mission
from omy_debrief.store import clear_cache

@scenario(
    "../features/o-my-debrief.feature",
    "Query milestones and state at time via Swagger-documented API",
)
def test_query_milestones_and_state_at_time():
    """Primary debrief API flow: milestones and state_at."""


@pytest.fixture
def api_context(tmp_path: Path) -> dict:
    root = tmp_path / "data"
    root.mkdir()
    write_mission(root)
    os.environ["DEBRIEF_DATA_DIR"] = str(root)
    os.environ["DEBRIEF_RULES"] = str(
        Path(__file__).resolve().parents[1] / "config" / "milestone-rules.yaml"
    )
    clear_cache()
    from omy_debrief.api.app import app

    return {"client": TestClient(app), "mission_id": MISSION_ID, "start_time": None}


@given("the o-my-debrief services are running (recorder, API, display)")
def services_running(api_context: dict) -> None:
    r = api_context["client"].get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@given(
    parsers.re(
        r"a mission parquet dataset from o-my-sim or live o-my is available via the API"
    )
)
def mission_available(api_context: dict) -> None:
    client = api_context["client"]
    r = client.get("/api/missions")
    assert r.status_code == 200
    missions = r.json()
    match = next((m for m in missions if m["mission_id"] == MISSION_ID), None)
    assert match is not None
    api_context["start_time"] = match["start_time"]


@given("the FastAPI reader is running and has loaded a mission's parquet")
def reader_loaded(api_context: dict) -> None:
    mission_available(api_context)


@when(parsers.re(r"I use the Swagger UI or call GET /milestones\?mission=xxx"))
def call_milestones(api_context: dict) -> None:
    mid = api_context["mission_id"]
    api_context["milestones_response"] = api_context["client"].get(
        f"/api/milestones?mission={mid}"
    )


@then(
    parsers.re(
        r"I receive a list of key events with times, types, and summaries "
        r"\(collections, strikes, BDA verifications, dissemination\)"
    )
)
def milestones_list(api_context: dict) -> None:
    r = api_context["milestones_response"]
    assert r.status_code == 200
    ms = r.json()
    assert len(ms) >= 3
    kinds = {m["kind"] for m in ms}
    assert "sensor_collect" in kinds
    assert "strike_executed" in kinds
    assert all(
        m.get("timestamp") and (m.get("summary") or m.get("title"))
        for m in ms[:5]
    )


@when(parsers.re(r"I call GET /state_at\?time=\.\.\.&mission=xxx"))
def call_state_at(api_context: dict) -> None:
    mid = api_context["mission_id"]
    t = api_context["start_time"]
    api_context["state_response"] = api_context["client"].get(
        f"/api/state_at?mission={mid}&time={t}"
    )


@then(
    parsers.re(
        r"I get interpolated or last-known platform state "
        r"\(fuel %, weapons bay status, active payload, datalink, weapons remaining\) "
        r"plus nearby events"
    )
)
def platform_state(api_context: dict) -> None:
    r = api_context["state_response"]
    assert r.status_code == 200
    body = r.json()
    assert body["fuel_percent"] <= 100
    assert body.get("weapons_bay") in {"open", "closed"}
    assert "tasks" in body


@then("the response schema is fully documented in OpenAPI")
def openapi_documented(api_context: dict) -> None:
    r = api_context["client"].get("/openapi.json")
    assert r.status_code == 200
    paths = r.json().get("paths", {})
    assert "/api/milestones" in paths
    assert "/api/state_at" in paths