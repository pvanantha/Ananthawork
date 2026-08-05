#!/usr/bin/env python3
"""Deploy PR2_BookingReportService, run it against a Salesforce org, and
render reports/PR2_Booking_Report.md from the real query results.

Usage:
    python3 scripts/generate_booking_report.py --org PR1Org
    python3 scripts/generate_booking_report.py --org PR1Org --skip-deploy
    python3 scripts/generate_booking_report.py --input bookings.json

Requires the Salesforce CLI (`sf`) to be installed and already authenticated
against the target org, unless --input is used to supply pre-extracted
record JSON (a list of objects with reference/passenger/flight/status/
amount/date/paymentStatus keys) instead of querying live.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLASS_PATH = REPO_ROOT / "force-app/main/default/classes/PR2_BookingReportService.cls"
APEX_SCRIPT_PATH = REPO_ROOT / "scripts/apex/PR2_BookingReportService_run.apex"
DEFAULT_OUTPUT = REPO_ROOT / "reports/PR2_Booking_Report.md"

JSON_LINE_RE = re.compile(r"PR2_BOOKING_JSON:(\{.*\})")


def run(cmd):
    print(f"$ {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
        raise SystemExit(f"Command failed ({result.returncode}): {' '.join(cmd)}")
    return result.stdout


def deploy_class(org):
    print(f"Deploying PR2_BookingReportService to {org}...")
    run([
        "sf", "project", "deploy", "start",
        "--target-org", org,
        "--source-dir", str(CLASS_PATH),
        "--wait", "10",
    ])
    print("Deploy succeeded.")


def fetch_records(org):
    print(f"Running PR2_BookingReportService_run.apex against {org}...")
    stdout = run([
        "sf", "apex", "run",
        "--file", str(APEX_SCRIPT_PATH),
        "--target-org", org,
        "--json",
    ])
    payload = json.loads(stdout)
    result = payload.get("result", {})
    logs = result.get("logs") or result.get("log") or ""
    if not result.get("success", True):
        raise SystemExit(f"Apex execution reported failure: {json.dumps(result, indent=2)}")

    records = []
    for line in logs.splitlines():
        match = JSON_LINE_RE.search(line)
        if match:
            records.append(json.loads(match.group(1)))
    if not records:
        print("Warning: no PR2_BOOKING_JSON lines found in the debug log; "
              "the org may have zero PR2_Booking__c records.", file=sys.stderr)
    return records


def format_inr(amount):
    amount = amount or 0
    negative = amount < 0
    amount = abs(amount)
    whole = int(amount)
    cents = round((amount - whole) * 100)
    if cents == 100:
        whole += 1
        cents = 0
    digits = str(whole)
    if len(digits) > 3:
        last3 = digits[-3:]
        rest = digits[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        digits = ",".join(groups) + "," + last3
    sign = "-" if negative else ""
    return f"{sign}₹{digits}.{cents:02d}"


def build_report(records, generated_at):
    total_count = len(records)
    total_revenue = sum((r.get("amount") or 0) for r in records)

    by_status = {}
    for r in records:
        status = r.get("status") or "Unknown"
        by_status.setdefault(status, []).append(r)

    status_order = sorted(by_status.keys(), key=lambda s: len(by_status[s]), reverse=True)

    status_stats = []
    for status in status_order:
        rows = by_status[status]
        count = len(rows)
        revenue = sum((r.get("amount") or 0) for r in rows)
        pct = (count / total_count * 100) if total_count else 0
        status_stats.append({
            "status": status,
            "count": count,
            "revenue": revenue,
            "pct": pct,
        })

    lines = []
    lines.append("# PR2 Booking Report")
    lines.append("")
    lines.append(f"_Generated: {generated_at.strftime('%B %d, %Y at %H:%M UTC')}_")
    lines.append("")

    # Executive Summary
    lines.append("## Executive Summary")
    lines.append("")
    if total_count == 0:
        lines.append(
            f"As of {generated_at.strftime('%B %d, %Y')}, SkyBook PR2 has **no bookings** "
            "on record for `PR2_Booking__c`."
        )
    else:
        breakdown_parts = [f"{s['pct']:.0f}% {s['status']}" for s in status_stats]
        if len(breakdown_parts) == 1:
            breakdown_sentence = breakdown_parts[0]
        elif len(breakdown_parts) == 2:
            breakdown_sentence = f"{breakdown_parts[0]} and {breakdown_parts[1]}"
        else:
            breakdown_sentence = ", ".join(breakdown_parts[:-1]) + f", and {breakdown_parts[-1]}"

        lines.append(
            f"As of {generated_at.strftime('%B %d, %Y')}, SkyBook PR2 has processed "
            f"**{total_count} bookings** totaling **{format_inr(total_revenue)}** in revenue, "
            f"with {breakdown_sentence}."
        )
        avg_value = total_revenue / total_count
        lines.append("")
        lines.append(
            f"The average booking value across all statuses is **{format_inr(avg_value)}**."
        )
    lines.append("")

    # Booking Summary by Status
    lines.append("## Booking Summary by Status")
    lines.append("")
    lines.append("| Status | Count | Total Revenue | % of Total |")
    lines.append("|---|---|---|---|")
    for s in status_stats:
        lines.append(
            f"| {s['status']} | {s['count']} | {format_inr(s['revenue'])} | {s['pct']:.1f}% |"
        )
    lines.append(
        f"| **Total** | **{total_count}** | **{format_inr(total_revenue)}** | **100.0%** |"
    )
    lines.append("")

    # Detailed Bookings
    lines.append("## Detailed Bookings")
    lines.append("")
    for status in status_order:
        rows = by_status[status]
        lines.append(f"### {status}")
        lines.append("")
        lines.append("| Reference | Passenger | Flight | Amount | Date | Payment Status |")
        lines.append("|---|---|---|---|---|---|")
        for r in rows:
            lines.append(
                f"| {r.get('reference') or '—'} "
                f"| {r.get('passenger') or '—'} "
                f"| {r.get('flight') or '—'} "
                f"| {format_inr(r.get('amount'))} "
                f"| {r.get('date') or '—'} "
                f"| {r.get('paymentStatus') or '—'} |"
            )
        lines.append("")

    # Key Observations
    lines.append("## Key Observations")
    lines.append("")
    if total_count == 0:
        lines.append("- No bookings are available to analyze yet.")
    else:
        highest = max(records, key=lambda r: r.get("amount") or 0)
        lines.append(
            f"- **Highest-value booking:** `{highest.get('reference') or '—'}` "
            f"({highest.get('passenger') or 'Unknown passenger'}) at "
            f"**{format_inr(highest.get('amount'))}** on {highest.get('date') or 'an unknown date'}."
        )
        top_status = status_stats[0]
        lines.append(
            f"- **Most common status:** {top_status['status']} "
            f"({top_status['count']} bookings, {top_status['pct']:.1f}% of total)."
        )
        cancelled = by_status.get("Cancelled")
        if cancelled:
            cancelled_revenue = sum((r.get("amount") or 0) for r in cancelled)
            cancelled_pct = (cancelled_revenue / total_revenue * 100) if total_revenue else 0
            lines.append(
                f"- **Cancelled revenue impact:** {len(cancelled)} cancelled booking(s) "
                f"represent **{format_inr(cancelled_revenue)}** ({cancelled_pct:.1f}% of total revenue) "
                "in unrealized revenue."
            )
    lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--org", default="PR1Org", help="Target org alias/username (default: PR1Org)")
    parser.add_argument("--skip-deploy", action="store_true", help="Skip deploying the Apex class")
    parser.add_argument("--input", help="Path to a JSON file with pre-extracted records instead of querying live")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Report output path")
    args = parser.parse_args()

    if args.input:
        records = json.loads(Path(args.input).read_text())
    else:
        if not args.skip_deploy:
            deploy_class(args.org)
        records = fetch_records(args.org)

    generated_at = datetime.now(timezone.utc)
    report = build_report(records, generated_at)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report)
    print(f"Wrote {output_path} ({len(records)} bookings).")


if __name__ == "__main__":
    main()
