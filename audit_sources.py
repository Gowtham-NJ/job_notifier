"""Check live source health without sending notifications or touching notifier state."""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

from config import ConfigError, load_json, validate_companies, validate_profile
from filters import evaluate_job
from sources import fetch_jobs


def audit_sources(sources: list[dict[str, Any]], profile: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for source in sources:
        started = time.monotonic()
        row: dict[str, Any] = {'company': source['company']}
        try:
            jobs = fetch_jobs(source)
            matches = sum(evaluate_job(job, profile).matched for job in jobs)
            row.update(status='ok', fetched=len(jobs), matched=matches)
            print(f"OK {source['company']}: {len(jobs)} jobs, {matches} profile matches", flush=True)
        except Exception as exc:
            row.update(status='error', error=str(exc))
            print(f"ERROR {source['company']}: {exc}", flush=True)
        row['seconds'] = round(time.monotonic() - started, 2)
        rows.append(row)
    return rows


def write_summary(rows: list[dict[str, Any]], path: str) -> None:
    def cell(value: Any) -> str:
        return str(value).replace('|', '/').replace('\n', ' ').replace('\r', ' ')
    with Path(path).open('a', encoding='utf-8') as handle:
        handle.write('## Public job-source audit\n\nNo notifications were sent and notifier state was not changed.\n\n')
        handle.write('| Source | Status | Fetched | Matches | Details |\n| --- | --- | ---: | ---: | --- |\n')
        for row in rows:
            handle.write('| ' + ' | '.join(cell(row.get(key, '')) for key in
                ('company', 'status', 'fetched', 'matched', 'error')) + ' |\n')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--companies', default='companies.json')
    parser.add_argument('--profile', default='profile.json')
    parser.add_argument('--company', action='append', help='Check only this enabled company; repeat for multiple sources')
    parser.add_argument('--report', help='Write a JSON health report to this path')
    args = parser.parse_args()
    sources, profile = load_json(args.companies), load_json(args.profile)
    validate_companies(sources)
    validate_profile(profile)
    sources = [source for source in sources if source.get('enabled', True)]
    if args.company:
        requested = set(args.company)
        unknown = requested - {source['company'] for source in sources}
        if unknown:
            raise ConfigError('Unknown or disabled sources: ' + ', '.join(sorted(unknown)))
        sources = [source for source in sources if source['company'] in requested]
    if not sources:
        raise ConfigError('No enabled sources selected')
    rows = audit_sources(sources, profile)
    if args.report:
        Path(args.report).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        write_summary(rows, os.environ['GITHUB_STEP_SUMMARY'])
    return int(any(row['status'] == 'error' for row in rows))


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except ConfigError as exc:
        print(f'Configuration error: {exc}')
        raise SystemExit(2) from None
