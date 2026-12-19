"""Bounded collectors for official public vacancy pages (no login or challenge bypass)."""
from __future__ import annotations

import re
import sys
import time
from typing import Any
from urllib.parse import urljoin, urlsplit, urlunsplit

import requests
from bs4 import BeautifulSoup, Tag

from sources import _get_soup, _job, _json_ld_job, _nearest_card_text, _page_text
from filters import clean_text

_EMPTY = re.compile(r'no (?:current |open |matching |available )?(?:jobs|positions|vacancies|results)|no opportunities|0 results|0 vacancies', re.I)
_CLOSED = re.compile(r'applications are now closed|(?:this )?(?:position|vacancy) (?:has been filled|is closed)|no longer accepting applications|job (?:is )?no longer available|(?:job|vacancy) not found', re.I)
_RESEARCH = re.compile(r'computational|molecular|atomistic|chemistry|biophysics|quantum|electronic structure|materials|protein|simulation|modelling|modeling|bioinformatics', re.I)
_GENERIC_TITLE = re.compile(r'^(?:learn more|view (?:job|details)|apply(?: now)?|read more|search jobs|careers|job details|job search|recruitment|career opportunities|job openings|search page)$', re.I)


def _card(anchor: Tag) -> tuple[str, str]:
    title = clean_text(anchor.get_text(' ', strip=True) or anchor.get('aria-label', ''))
    card = _nearest_card_text(anchor)
    if not title or _GENERIC_TITLE.fullmatch(title):
        for parent in anchor.parents:
            if not isinstance(parent, Tag) or parent.name in {'main', 'body', 'html'}:
                break
            if len(clean_text(parent.get_text(' ', strip=True))) > 5000:
                break
            heading = parent.find(['h2', 'h3', 'h4'])
            if heading:
                title = clean_text(heading.get_text(' ', strip=True))
                card = clean_text(parent.get_text(' ', strip=True))
                break
    return title, card


def _job_url(value: str, listing_url: str, hosts: set[str], pattern: str) -> str | None:
    parts = urlsplit(urljoin(listing_url, value))
    if parts.scheme not in {'http', 'https'} or parts.netloc.casefold() not in hosts:
        return None
    if not re.fullmatch(pattern, parts.path):
        return None
    return urlunsplit((parts.scheme, parts.netloc, parts.path, '', ''))


def _next_page(soup: BeautifulSoup, current: str) -> str | None:
    for anchor in soup.select('a[href]'):
        rel = anchor.get('rel') or []
        label = clean_text(anchor.get_text(' ', strip=True))
        if 'next' not in rel and not re.fullmatch(r'next(?: page)?[ »›]*|[»›]|pr[oó]xima(?: p[aá]gina)?', label, re.I):
            continue
        url = urljoin(current, anchor['href'])
        parts, base = urlsplit(url), urlsplit(current)
        same_listing = parts.path.rstrip('/').removesuffix('/index.html') == base.path.rstrip('/').removesuffix('/index.html')
        numbered_page = re.fullmatch(re.escape(base.path.rstrip('/')) + r'/page/\d+/?', parts.path)
        if parts.netloc == base.netloc and (same_listing or numbered_page):
            return url
    return None


def fetch_public_board_jobs(source: dict[str, Any], company: str) -> list[dict[str, str]]:
    hosts = {host.casefold() for host in source['allowed_hosts']}
    pattern = source['job_path_pattern']
    limit = int(source.get('max_detail_pages', 40))
    listing_limit = int(source.get('max_listing_pages', 1))
    delay = float(source.get('request_delay_seconds', 0.25))
    required = source.get('required_card_pattern')
    required_title = source.get('required_title_pattern')
    candidates: dict[str, tuple[str, str]] = {}
    visited: set[str] = set()
    for start in source.get('urls') or [source['url']]:
        current = start
        for _ in range(listing_limit):
            if current in visited:
                break
            if visited:
                time.sleep(delay)
            visited.add(current)
            soup = _get_soup(current)
            if re.search(r'verify (?:that )?you are human|access denied|checking your browser', soup.get_text(' ', strip=True), re.I):
                raise ValueError(f'{company}: no recognized vacancy links; access challenge at {current}')
            recognized = 0
            for anchor in soup.select('a[href]'):
                url = _job_url(anchor['href'], current, hosts, pattern)
                if not url:
                    continue
                recognized += 1
                title, card = _card(anchor)
                if required_title and not re.search(required_title, title, re.I):
                    continue
                if required and not re.search(required, f'{title} {card}', re.I):
                    continue
                if not title or _GENERIC_TITLE.fullmatch(title):
                    continue
                if url not in candidates or len(title) > len(candidates[url][0]):
                    candidates[url] = title, card
            if not recognized and not _EMPTY.search(soup.get_text(' ', strip=True)):
                raise ValueError(f'{company}: no recognized vacancy links or empty-results message at {current}')
            next_url = _next_page(soup, current)
            if not next_url:
                break
            current = next_url
    # For bounded collections, read scientifically relevant cards first.
    ordered = sorted(candidates.items(), key=lambda item: not bool(_RESEARCH.search(' '.join(item[1]))))
    jobs = []
    missing_details = []
    for url, (title, card) in ordered[:limit]:
        time.sleep(delay)
        try:
            soup = _get_soup(url)
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code in {404, 410}:
                continue
            raise
        text = _page_text(soup)
        if _CLOSED.search(text):
            continue
        structured = _json_ld_job(soup, company, url)
        if structured:
            structured['source'] = 'public_board'
            structured['url'] = url
            if not structured['location']:
                structured['location'] = source.get('default_location', '')
            if not structured['description']:
                raise ValueError(f'{company}: missing vacancy description at {url}')
            jobs.append(structured)
        else:
            if re.search(r'verify (?:that )?you are human|access denied|checking your browser', text, re.I):
                raise ValueError(f'{company}: missing vacancy details or access challenge at {url}')
            if len(text) < 80:
                missing_details.append(url)
                continue
            heading = soup.find('h1')
            heading_title = clean_text(heading.get_text(' ', strip=True)) if heading else ''
            if heading_title and not _GENERIC_TITLE.fullmatch(heading_title):
                title = heading_title
            jobs.append(_job(company, title, source.get('default_location', ''), url, text, 'public_board'))
        if source.get('title_prefix'):
            jobs[-1]['title'] = source['title_prefix'] + jobs[-1]['title']
    if missing_details:
        if not jobs:
            raise ValueError(f'{company}: missing vacancy details on all {len(missing_details)} attempted detail pages')
        print(f'WARNING: {company}: retained {len(jobs)} vacancies; {len(missing_details)} detail pages were incomplete (partial coverage).', file=sys.stderr)
    return jobs
