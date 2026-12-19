# Changelog

## 2026-12-19

- Add private interactive local Telegram setup with optional chat-ID discovery and explicit destination selection.
- Fail the current-matches digest before network collection if Telegram credentials are absent.
- Disable DeepMind and both AcademicKeys feeds following the user's local live-run failures.
- Restrict HKU discovery to research titles and retain valid vacancies after isolated incomplete detail responses; preserve explicit access-denial failures.

## 2026-12-18 — regional coverage and immediate digest

- Add direct HKU and Academia Sinica collection for Hong Kong and Taiwan; document direct-source gaps for mainland China and Korea instead of implying complete country coverage.
- Add an explicit manual current-matches digest, including previously seeded vacancies, without resetting or changing seen-job history.
- Explain why successful initialization/new-source seeding and quiet runs can produce no Telegram messages.

## 2026-12-18 — source repair and worldwide coverage

- Replace DeepMind's obsolete Greenhouse feed with its official Google Careers destination, without crawling disallowed pagination.
- Disable six broken/inaccessible sources with runner evidence and manual links; retain their adapters for a future verified repair.
- Add official RIKEN, OIST, CSIRO, UBC, FAPESP and LLNL collection; enrich relevant LLNL vacancies with full SmartRecruiters job-ad sections.
- Add bounded official-page collectors with host/path restrictions, structured/detail text, withdrawal handling and explicit challenge detection.
- Add a credential-free, read-only source-health CLI and GitHub workflow to verify availability in the production runner.

## 2026-12-18 — follow-up

- Upgrade checkout, Python setup and cache actions to Node 24 versions.
- Remove India/Europe location bonuses; treat relevant roles in every country equally and retain unknown locations.
- Add bounded retries and actionable, credential-safe errors for the read-only Telegram preflight. Invalid credentials still fail validation.
- Add worldwide ranking and Telegram authentication, chat-access, retry and redaction regression cases.

## 2026-12-18

- Diagnose the disabled GitHub schedule; change the cron minute to reactivate it and document the 60-day inactivity limitation.
- Refresh the tailored search around current postdoctoral and industry applications; prefer India alongside Europe while retaining worldwide opportunities.
- Distinguish confirmed experience from methods the applicant wants to learn, and require molecular/materials relevance for generic programming roles.
- Add CuspAI's public Ashby board, using the existing adapter and safe new-source seeding.
- Report total collection outages and delivery failures with a non-zero exit status; preserve successful deliveries for subsequent retries.
- Make sample runs unconditionally non-sending and keep previews free of database/state writes.
- Add offline push/PR checks and save scheduled-run state even after a later failure.

## 2026-09-09

- Reviewed all 19 distinct requested academic portals; added Science Careers and University Positions with structured detail parsing and documented unavailable/restricted sites.
- Added new-source seeding and portal parser regressions; preserved doctoral and experimental-role exclusions.
- Exclude doctoral training variants and experimental duties before tailored job scoring.
- Apply the same exclusions to personalized catalogue matches and digests, respecting doctoral opt-ins and experimental users' preferences.
- Preserve existing-PhD qualifications, postdoctoral fellowships, computational analysis of experimental data, and notification history.
- Add regression coverage for both notification paths and run the test suite before scheduled notifications.

## v4 — 2026-07-30

- Expanded from 45 to 58 enabled sources.
- Added Ashby, Recruitee and Workable ATS adapters.
- Added Genesis Molecular AI, Iambic Therapeutics, Relay Therapeutics, Bicycle Therapeutics, Output Biosciences, Proxima and Topos Bio.
- Added MathJobs, jobRxiv, AcademicKeys Science/Engineering, Jobicy and Himalayas.
- Implemented Remotive but left it disabled for a lower-frequency workflow.
- Added Slack, Discord, Telegram, ntfy and Pushover multi-channel delivery.
- Changed runtime duplicate fingerprinting to collapse matching jobs across different sources.
- Added 11 tests; 46 tests now pass.

## v3 — 2026-07-30

- Added broad scientific, institutional and research-software sources.
- Disabled repeatedly blocked sources.
- Added duplicate, seniority and AcademicTransfer fixes.
