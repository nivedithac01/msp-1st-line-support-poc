"""Tests for MSP 1st Line Support Operations Monitor."""

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "msp_support_monitor.py"


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_queue_command():
    result = _run("queue")
    assert result.returncode == 0
    assert "TICKET QUEUE HEALTH" in result.stdout
    assert "open tickets" in result.stdout


def test_queue_client_filter():
    result = _run("queue", "--client", "Apex Financial")
    assert result.returncode == 0
    assert "TICKET QUEUE HEALTH" in result.stdout


def test_m365_command():
    result = _run("m365")
    assert result.returncode == 0
    assert "MICROSOFT 365 ISSUE PATTERNS" in result.stdout


def test_ad_tasks_command():
    result = _run("ad-tasks")
    assert result.returncode == 0
    assert "ACTIVE DIRECTORY PROVISIONING" in result.stdout
    assert "pending tasks" in result.stdout


def test_escalations_command():
    result = _run("escalations")
    assert result.returncode == 0
    assert "ESCALATION TRACKER" in result.stdout
    assert "2nd Line" in result.stdout


def test_sla_command():
    result = _run("sla")
    assert result.returncode == 0
    assert "SLA RISK DASHBOARD" in result.stdout
    assert "SLA health" in result.stdout


def test_clients_command():
    result = _run("clients")
    assert result.returncode == 0
    assert "CLIENT SUPPORT SUMMARY" in result.stdout


def test_report_command():
    result = _run("report")
    assert result.returncode == 0
    assert "DAILY SUPPORT REPORT" in result.stdout
    assert "Escalated to 2nd Line" in result.stdout
    assert "Microsoft 365" in result.stdout


def test_no_command_shows_help():
    result = _run()
    assert result.returncode == 1
