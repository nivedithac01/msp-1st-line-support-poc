"""MSP 1st Line Support Operations Monitor.

CLI tool for MSP first-line support teams: ticket queue health, Microsoft 365
issue patterns, Active Directory provisioning tasks, escalation tracking to 2nd
Line, and SLA risk visibility across multi-client environments.
"""

import argparse
import csv
import io
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"


def _load_csv(name: str) -> list[dict]:
    path = DATA_DIR / name
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _hours_ago(hours: int) -> str:
    return (datetime.now() - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_queue(args: argparse.Namespace) -> None:
    """Show ticket queue health across clients."""
    tickets = _load_csv("tickets.csv")
    open_tickets = [t for t in tickets if t["status"] in ("Open", "In Progress")]

    if args.client:
        open_tickets = [t for t in open_tickets if t["client"] == args.client]

    print(f"\n{'='*60}")
    print(f"  TICKET QUEUE HEALTH  —  {len(open_tickets)} open tickets")
    print(f"{'='*60}\n")

    # Group by priority
    by_priority = {}
    for t in open_tickets:
        by_priority.setdefault(t["priority"], []).append(t)

    for priority in ["P1", "P2", "P3", "P4"]:
        group = by_priority.get(priority, [])
        if group:
            print(f"  [{priority}] {len(group)} ticket(s)")
            for t in group[:5]:
                sla_flag = " !! SLA AT RISK" if t.get("sla_risk") == "Yes" else ""
                print(f"    #{t['id']:>4}  {t['client']:<18} {t['summary'][:40]:<40}{sla_flag}")
            if len(group) > 5:
                print(f"    ... and {len(group) - 5} more")
            print()

    # SLA summary
    at_risk = [t for t in open_tickets if t.get("sla_risk") == "Yes"]
    if at_risk:
        print(f"  WARNING: {len(at_risk)} ticket(s) at SLA risk\n")


def cmd_m365(args: argparse.Namespace) -> None:
    """Show Microsoft 365 issue patterns."""
    tickets = _load_csv("tickets.csv")
    m365_tickets = [t for t in tickets if t["category"] == "Microsoft 365"]

    print(f"\n{'='*60}")
    print(f"  MICROSOFT 365 ISSUE PATTERNS  —  {len(m365_tickets)} total tickets")
    print(f"{'='*60}\n")

    # Group by subcategory
    by_sub = {}
    for t in m365_tickets:
        sub = t.get("subcategory", "General")
        by_sub.setdefault(sub, []).append(t)

    for sub, group in sorted(by_sub.items(), key=lambda x: -len(x[1])):
        open_count = sum(1 for t in group if t["status"] in ("Open", "In Progress"))
        print(f"  {sub:<30} Total: {len(group):>3}   Open: {open_count:>3}")

    print()


def cmd_ad_tasks(args: argparse.Namespace) -> None:
    """Show Active Directory provisioning tasks."""
    tasks = _load_csv("ad_tasks.csv")
    pending = [t for t in tasks if t["status"] == "Pending"]

    print(f"\n{'='*60}")
    print(f"  ACTIVE DIRECTORY PROVISIONING  —  {len(pending)} pending tasks")
    print(f"{'='*60}\n")

    for t in pending:
        print(f"  [{t['type']}] {t['user_name']:<25} Client: {t['client']:<18} Due: {t['due_date']}")

    if not pending:
        print("  No pending AD tasks.\n")
    print()


def cmd_escalations(args: argparse.Namespace) -> None:
    """Show escalation tracking to 2nd Line."""
    tickets = _load_csv("tickets.csv")
    escalated = [t for t in tickets if t["status"] == "Escalated"]

    print(f"\n{'='*60}")
    print(f"  ESCALATION TRACKER  —  {len(escalated)} tickets with 2nd Line")
    print(f"{'='*60}\n")

    for t in escalated:
        days = t.get("days_escalated", "?")
        print(f"  #{t['id']:>4}  {t['client']:<18} {t['summary'][:35]:<35}  {days} day(s) with 2nd Line")

    if not escalated:
        print("  No escalated tickets.\n")
    print()


def cmd_sla(args: argparse.Namespace) -> None:
    """Show SLA risk dashboard."""
    tickets = _load_csv("tickets.csv")
    open_tickets = [t for t in tickets if t["status"] in ("Open", "In Progress")]
    at_risk = [t for t in open_tickets if t.get("sla_risk") == "Yes"]

    print(f"\n{'='*60}")
    print(f"  SLA RISK DASHBOARD")
    print(f"{'='*60}\n")

    total = len(open_tickets)
    risk_count = len(at_risk)
    safe_count = total - risk_count
    pct = (safe_count / total * 100) if total else 100

    print(f"  Open tickets:      {total}")
    print(f"  Within SLA:        {safe_count}")
    print(f"  At risk:           {risk_count}")
    print(f"  SLA health:        {pct:.0f}%\n")

    if at_risk:
        print("  AT-RISK TICKETS:")
        for t in at_risk:
            print(f"    #{t['id']:>4}  [{t['priority']}]  {t['client']:<18}  {t['summary'][:40]}")
    print()


def cmd_clients(args: argparse.Namespace) -> None:
    """Show per-client support summary."""
    tickets = _load_csv("tickets.csv")

    by_client = {}
    for t in tickets:
        by_client.setdefault(t["client"], []).append(t)

    print(f"\n{'='*60}")
    print(f"  CLIENT SUPPORT SUMMARY  —  {len(by_client)} clients")
    print(f"{'='*60}\n")

    print(f"  {'Client':<20} {'Total':>6} {'Open':>6} {'Escalated':>10} {'SLA Risk':>9}")
    print(f"  {'-'*20} {'-'*6} {'-'*6} {'-'*10} {'-'*9}")

    for client, group in sorted(by_client.items()):
        total = len(group)
        open_c = sum(1 for t in group if t["status"] in ("Open", "In Progress"))
        esc = sum(1 for t in group if t["status"] == "Escalated")
        risk = sum(1 for t in group if t.get("sla_risk") == "Yes" and t["status"] in ("Open", "In Progress"))
        print(f"  {client:<20} {total:>6} {open_c:>6} {esc:>10} {risk:>9}")

    print()


def cmd_report(args: argparse.Namespace) -> None:
    """Generate daily support summary report."""
    tickets = _load_csv("tickets.csv")
    ad_tasks = _load_csv("ad_tasks.csv")

    open_tickets = [t for t in tickets if t["status"] in ("Open", "In Progress")]
    escalated = [t for t in tickets if t["status"] == "Escalated"]
    at_risk = [t for t in open_tickets if t.get("sla_risk") == "Yes"]
    pending_ad = [t for t in ad_tasks if t["status"] == "Pending"]

    print(f"\n{'='*60}")
    print(f"  DAILY SUPPORT REPORT  —  {datetime.now().strftime('%Y-%m-%d')}")
    print(f"{'='*60}\n")

    print(f"  Total tickets:          {len(tickets)}")
    print(f"  Open:                   {len(open_tickets)}")
    print(f"  Escalated to 2nd Line:  {len(escalated)}")
    print(f"  SLA at risk:            {len(at_risk)}")
    print(f"  Pending AD tasks:       {len(pending_ad)}")

    m365 = [t for t in open_tickets if t["category"] == "Microsoft 365"]
    hw = [t for t in open_tickets if t["category"] == "Hardware"]
    net = [t for t in open_tickets if t["category"] == "Network"]

    print(f"\n  Open by category:")
    print(f"    Microsoft 365:  {len(m365)}")
    print(f"    Hardware:       {len(hw)}")
    print(f"    Network:        {len(net)}")
    print()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="msp_support_monitor",
        description="MSP 1st Line Support Operations Monitor",
    )
    sub = parser.add_subparsers(dest="command")

    q = sub.add_parser("queue", help="Ticket queue health")
    q.add_argument("--client", help="Filter by client name")

    sub.add_parser("m365", help="Microsoft 365 issue patterns")
    sub.add_parser("ad-tasks", help="Active Directory provisioning tasks")
    sub.add_parser("escalations", help="Escalation tracking to 2nd Line")
    sub.add_parser("sla", help="SLA risk dashboard")
    sub.add_parser("clients", help="Per-client support summary")
    sub.add_parser("report", help="Daily support summary report")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    commands = {
        "queue": cmd_queue,
        "m365": cmd_m365,
        "ad-tasks": cmd_ad_tasks,
        "escalations": cmd_escalations,
        "sla": cmd_sla,
        "clients": cmd_clients,
        "report": cmd_report,
    }

    if args.command in commands:
        commands[args.command](args)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
