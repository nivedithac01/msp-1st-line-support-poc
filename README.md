# MSP 1st Line Support Operations Monitor

CLI tool for MSP first-line support teams: ticket queue health, Microsoft 365 issue patterns, Active Directory provisioning tasks, escalation tracking to 2nd Line, and SLA risk visibility across multi-client environments.

## Commands

```bash
python msp_support_monitor.py queue              # Ticket queue health
python msp_support_monitor.py queue --client X    # Filter by client
python msp_support_monitor.py m365               # Microsoft 365 issue patterns
python msp_support_monitor.py ad-tasks           # Active Directory provisioning tasks
python msp_support_monitor.py escalations        # Escalation tracking to 2nd Line
python msp_support_monitor.py sla                # SLA risk dashboard
python msp_support_monitor.py clients            # Per-client support summary
python msp_support_monitor.py report             # Daily support summary report
```

## Tests

```bash
pytest test_msp_support_monitor.py -q
```

## Tech Stack

- Python 3.10+
- argparse CLI
- CSV-backed sample data (4 MSP clients, 20 tickets, 8 AD tasks)
