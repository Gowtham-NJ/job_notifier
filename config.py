from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


class ConfigError(ValueError):
    """Raised when a JSON configuration file is invalid."""


def load_json(path: str | Path) -> Any:
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise ConfigError(f"Configuration file not found: {file_path}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(
            f"Invalid JSON in {file_path} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc


def validate_profile(profile: dict[str, Any]) -> None:
    required = {
        "minimum_score",
        "high_priority_score",
        "location_mode",
        "title_core_terms",
        "title_role_terms",
        "method_terms",
        "domain_terms",
        "hard_negative_title_terms",
        "preferred_location_terms",
    }
    missing = sorted(required - profile.keys())
    if missing:
        raise ConfigError(f"profile.json is missing required keys: {', '.join(missing)}")

    if profile["location_mode"] not in {"all", "preferred_or_remote"}:
        raise ConfigError("location_mode must be 'all' or 'preferred_or_remote'")

    minimum_score = profile["minimum_score"]
    high_priority_score = profile["high_priority_score"]
    if not isinstance(minimum_score, int) or not isinstance(high_priority_score, int):
        raise ConfigError("minimum_score and high_priority_score must be integers")
    if high_priority_score < minimum_score:
        raise ConfigError("high_priority_score must be >= minimum_score")

    for key in ("exclude_doctoral_training", "exclude_experimental_roles", "require_molecular_relevance"):
        if key in profile and not isinstance(profile[key], bool):
            raise ConfigError(f"{key} must be a boolean")

    for key in required - {"minimum_score", "high_priority_score", "location_mode"} | {
        "background_terms", "molecular_relevance_terms", "priority_research_terms",
    }:
        if key in profile and (
            not isinstance(profile[key], list)
            or any(not isinstance(term, str) or not term.strip() for term in profile[key])
        ):
            raise ConfigError(f"{key} must be a list of non-empty strings")
    if profile.get("require_molecular_relevance") and not profile.get("molecular_relevance_terms"):
        raise ConfigError("require_molecular_relevance needs non-empty molecular_relevance_terms")


def validate_companies(companies: list[dict[str, Any]]) -> None:
    token_sources = {"greenhouse", "lever", "ashby", "recruitee", "workable", "smartrecruiters", "workday"}
    url_sources = {
        "public_board",
        "rss",
        "sciencecareers",
        "universitypositions",
        "scholarshipdb",
        "findapostdoc",
        "researchjobs_cz",
        "ccl",
        "charmm_gui",
        "euraxess",
        "academictransfer",
        "jobs_ac_uk",
        "jobbnorge",
        "arbeitnow",
        "molssi",
        "cecam",
        "academicjobsonline",
        "iscb",
        "society_rse",
        "max_planck",
        "leibniz",
        "inria",
        "tyc",
        "helmholtz_ai",
        "embl_partners",
        "mathjobs",
        "jobrxiv",
        "jobicy",
        "himalayas",
        "remotive",
        "restricted",
    }
    supported = token_sources | url_sources

    if not isinstance(companies, list):
        raise ConfigError("companies.json must contain a JSON list")

    for index, source in enumerate(companies):
        if not isinstance(source, dict):
            raise ConfigError(f"companies.json entry {index} is not an object")
        for key in ("company", "source_type"):
            if not source.get(key):
                raise ConfigError(f"companies.json entry {index} is missing '{key}'")

        source_type = source["source_type"]
        company = source["company"]
        if source_type not in supported:
            raise ConfigError(f"Unsupported source_type '{source_type}' for {company}")

        if source_type in token_sources and not source.get("token"):
            raise ConfigError(f"Source {company} requires 'token'")
        if source_type in url_sources and not source.get("url"):
            raise ConfigError(f"Source {company} requires 'url'")

        if source_type == "restricted" and source.get("enabled", True) is not False:
            raise ConfigError(
                f"Restricted source {company} must remain disabled; set \"enabled\": false"
            )

        if source_type == "public_board":
            hosts = source.get("allowed_hosts")
            if not isinstance(hosts, list) or not hosts or any(
                not isinstance(host, str) or not re.fullmatch(r"[a-zA-Z0-9.-]+", host)
                for host in hosts
            ):
                raise ConfigError(f"Source {company} requires allowed_hosts")
            if not isinstance(source.get("job_path_pattern"), str) or not source["job_path_pattern"]:
                raise ConfigError(f"Source {company} requires job_path_pattern")
            try:
                re.compile(source["job_path_pattern"])
                if source.get("required_card_pattern"):
                    re.compile(source["required_card_pattern"])
                if source.get("required_title_pattern"):
                    re.compile(source["required_title_pattern"])
            except re.error as exc:
                raise ConfigError(f"Invalid public-board pattern for {company}: {exc}") from exc
            pages = source.get("max_listing_pages", 1)
            if type(pages) is not int or not 1 <= pages <= 10:
                raise ConfigError(f"Source {company} max_listing_pages must be from 1 to 10")
            delay = source.get("request_delay_seconds", 0.25)
            if not isinstance(delay, (int, float)) or not 0.25 <= delay <= 10:
                raise ConfigError(f"Source {company} request_delay_seconds must be from 0.25 to 10")

        if "max_detail_pages" in source:
            value = source["max_detail_pages"]
            if not isinstance(value, int) or value < 1 or value > 200:
                raise ConfigError(
                    f"Source {company} max_detail_pages must be an integer from 1 to 200"
                )
