"""Automated tests for OS Learning Hub (TC1-TC13 in the technical report).

Run from the repository root:
    pip install pytest
    pytest tests
Every expected value below was worked out by hand before running the program.
"""
import sys
from pathlib import Path

import pytest

# Find app.py: normally in src/ next to tests/ (also works for web/ or when tests/ is inside the app folder)
HERE = Path(__file__).resolve().parent
for candidate in (HERE.parent / "src", HERE.parent / "web", HERE.parent):
    if (candidate / "app.py").exists():
        sys.path.insert(0, str(candidate))
        break
from app import app  # noqa: E402


@pytest.fixture()
def client():
    return app.test_client()


def cpu(client, algorithm, processes, quantum="2"):
    """processes = [(pid, arrival, burst, priority), ...]"""
    body = {"algorithm": algorithm, "quantum": quantum,
            "processes": [{"pid": p, "at": str(a), "bt": str(b), "priority": str(pr)}
                          for p, a, b, pr in processes]}
    response = client.post("/api/cpu", json=body)
    return response.status_code, response.get_json()


def averages(client, algorithm, processes, quantum="2"):
    status, data = cpu(client, algorithm, processes, quantum)
    assert status == 200, data
    return data["avg_wt"], data["avg_tat"]


# ---- CPU scheduling: textbook examples (TC1-TC6) ---------------------------------
def test_tc1_fcfs(client):
    assert averages(client, "fcfs", [("P1", 0, 24, 1), ("P2", 0, 3, 1), ("P3", 0, 3, 1)]) == (17.0, 27.0)


def test_tc2_sjf(client):
    procs = [("P1", 0, 7, 1), ("P2", 2, 4, 1), ("P3", 4, 1, 1), ("P4", 5, 4, 1)]
    assert averages(client, "sjf", procs) == (4.0, 8.0)


def test_tc3_priority(client):
    procs = [("P1", 0, 10, 3), ("P2", 0, 1, 1), ("P3", 0, 2, 4), ("P4", 0, 1, 5), ("P5", 0, 5, 2)]
    assert averages(client, "priority", procs) == (8.2, 12.0)


def test_tc4_round_robin_quantum_4(client):
    procs = [("P1", 0, 24, 1), ("P2", 0, 3, 1), ("P3", 0, 3, 1)]
    assert averages(client, "rr", procs, quantum="4") == (5.67, 15.67)


def test_tc5_round_robin_arrivals_during_slice(client):
    procs = [("P1", 0, 5, 1), ("P2", 1, 3, 1), ("P3", 2, 1, 1)]
    assert averages(client, "rr", procs, quantum="2") == (3.33, 6.33)


def test_tc6_srtf(client):
    procs = [("P1", 0, 8, 1), ("P2", 1, 4, 1), ("P3", 2, 9, 1), ("P4", 3, 5, 1)]
    assert averages(client, "srtf", procs) == (6.5, 13.0)


# ---- Idle time at the start is shown by every algorithm (TC7) ---------------------
@pytest.mark.parametrize("algorithm", ["fcfs", "sjf", "priority", "srtf", "rr"])
def test_tc7_initial_idle_block(client, algorithm):
    status, data = cpu(client, algorithm, [("P1", 3, 2, 1)])
    assert status == 200
    assert data["gantt"][0] == {"pid": "Idle", "start": 0, "end": 3}


# ---- Banker's algorithm (TC8, TC9) -------------------------------------------------
ALLOCATION = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
MAXIMUM = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]


def test_tc8_banker_safe_state(client):
    body = {"allocation": ALLOCATION, "maximum": MAXIMUM, "available": [3, 3, 2]}
    data = client.post("/api/banker", json=body).get_json()
    assert data["safe"] is True
    assert data["sequence"] == ["P1", "P3", "P4", "P0", "P2"]


def test_tc9_banker_unsafe_state(client):
    body = {"allocation": ALLOCATION, "maximum": MAXIMUM, "available": [0, 0, 0]}
    data = client.post("/api/banker", json=body).get_json()
    assert data["safe"] is False
    assert data["sequence"] == []


# ---- Input validation (TC10-TC12) ---------------------------------------------------
def test_tc10_zero_burst_rejected(client):
    status, data = cpu(client, "fcfs", [("P1", 0, 0, 1)])
    assert status == 400
    assert "burst time must be greater than 0" in data["error"]


def test_tc11_idle_id_reserved(client):
    status, data = cpu(client, "fcfs", [("Idle", 0, 2, 1)])
    assert status == 400
    assert "reserved" in data["error"]


def test_tc12_empty_quantum_rejected(client):
    status, data = cpu(client, "rr", [("P1", 0, 2, 1)], quantum="")
    assert status == 400
    assert data["error"] == "Time quantum must be a whole number."


# ---- Quiz (TC13) --------------------------------------------------------------------
def test_tc13_quiz_scoring(client):
    questions = client.get("/api/quiz").get_json()
    assert len(questions) == 5
    assert "answer" not in questions[0]                      # answers stay on the server
    data = client.post("/api/quiz", json={"answers": [1, 1, 1, 0, 1]}).get_json()
    assert data["score"] == 5 and data["total"] == 5
