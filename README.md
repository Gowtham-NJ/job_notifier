# Gowtham Job Notifier

A worldwide job and postdoc monitor tailored to computational chemistry, computational biophysics, molecular simulation, electronic structure, scientific computing, research software, atomistic machine learning, applications-scientist, and adjacent roles.

The notifier fetches public job feeds and career APIs, scores each role against `profile.json`, stores seen jobs in SQLite, and sends new matches through one or more notification services.

## What this version includes

- **60 enabled sources** and 26 documented disabled sources.
- Worldwide acceptance (`location_mode: "all"`) with no country or regional ranking preference. Relevant jobs in Asia, Europe, North America, South America, Africa and Oceania are eligible; unknown locations are retained. Genuine remote roles can receive a work-mode bonus.
- Confirmed-background terms include GROMACS, CP2K, Gaussian, Quantum ESPRESSO, Python/Bash/Fortran, Git, HPC, MD, DFT, QM/MM, alchemical free energies, POD, Landauer/Marcus transport and the master's Gaussian TDDFT/MCTDH project. Separate search terms cover directions to learn, including MLIPs, coarse-graining, enhanced sampling, structural bioinformatics and catalysis; they do not claim prior expertise.
- High-priority and standard matching; senior/principal positions remain visible but are capped at standard priority.
- Hard exclusions for doctoral training and experimental duties in the tailored notifier, while retaining computational postdocs and roles requiring an existing PhD.
- Cross-source duplicate collapsing based on company, title, and location.
- Safe first-run and per-source seeding, preventing old jobs from flooding notification channels.
- GitHub Actions execution every three hours in `Europe/Prague`, plus offline checks on pushes and pull requests. The scheduler timezone does not restrict job locations. Workflow actions use Node 24.
- Telegram delivery by default, with optional Slack, Discord, ntfy, and Pushover fallbacks.
- Fixture, filtering, database, and notification regression tests.

## Source coverage

### Structured company ATS feeds

The code supports Greenhouse, Lever, Ashby, SmartRecruiters, Workday, Recruitee, and Workable.

Configured target employers include Schrodinger, Isomorphic Labs, AQEMIA, Recursion, SES AI, Eikon Therapeutics, Superluminal Medicines, Flagship Pioneering, QuEra, CuspAI, Genesis Molecular AI, Iambic Therapeutics, Relay Therapeutics, Bicycle Therapeutics, Output Biosciences, Proxima, and Topos Bio.

### Specialist scientific and research-software sources

- CCL.NET Jobs
- CHARMM-GUI Jobs
- MolSSI Molecular Sciences Jobs
- CECAM Careers
- Thomas Young Centre
- Helmholtz AI Careers
- US-RSE Jobs
- Society of Research Software Engineering
- ISCB Career Center
- MathJobs relevant computational listings
- Science Careers keyword RSS feeds, enriched with full structured vacancy details

### Broad academic and institutional sources

- AcademicJobsOnline
- jobs.ac.uk
- Jobbnorge
- ResearchJobs.cz
- Arbeitnow Europe
- Leibniz Association
- Inria
- EMBL partner opportunities
- CERN
- University Positions public keyword listings and structured vacancy details

The September 2026 review covers all 19 distinct portals in the requested list (EURAXESS was listed twice). See [the portal audit](PORTAL_AUDIT.md#requested-portals--2026-09-09) for each site's status and evidence. Newly enabled portals are seeded automatically before they can send alerts.

### Additional official international boards

- RIKEN and OIST: researcher/postdoctoral vacancies in Japan, with full vacancy descriptions.
- University of Hong Kong: official research/postdoctoral vacancies.
- Academia Sinica: official postdoctoral recruitment in Taiwan, retaining English/bilingual details.
- CSIRO: Australia's national science agency, using its public career board.
- UBC Postdoctoral Fellows Office: Canadian and external postdoctoral listings; external positions are not automatically labelled as being in Canada.
- FAPESP: Brazilian research opportunities explicitly marked postdoctoral, retaining English and Portuguese vacancy text.
- Lawrence Livermore National Laboratory: public SmartRecruiters listings with full descriptions for relevant scientific titles.

These supplement worldwide specialist boards and company feeds; they do not make any country exhaustive. Scientific relevance, rather than country, determines ranking.

### Regional coverage and remaining gaps

All countries are accepted with equal geographic ranking. Dedicated collection and worldwide eligibility are separate:

| Region | Current sources / limitation |
| --- | --- |
| Mainland China | Worldwide CCL, Science Careers, AcademicJobsOnline and company feeds can supply listings. A reliable dedicated institutional collector is still a gap; Westlake's central careers index was not readable through available tools. |
| South Korea | Worldwide feeds remain eligible. Direct recruitment collection is still a gap: the KIAS public calls inspected had October/November 2026 deadlines and its application portal requires a consent step; these old calls are not labelled as fresh vacancies. |
| Hong Kong | New HKU official collector; production access must be confirmed by the source audit. |
| Taiwan | New Academia Sinica official collector; production access must be confirmed by the source audit. |
| Canada | UBC's board and global academic/company feeds. |
| South America | Dedicated FAPESP coverage in Brazil plus worldwide boards; no claim of dedicated coverage for every South American country. |
| Japan / Australia | RIKEN, OIST / CSIRO, supplemented by global boards. |
| Other countries | Global boards and worldwide company feeds; countries without a dedicated collector are not excluded. |

### University RSS feeds

Lund, KTH, Uppsala, Stockholm, Umeå, Jönköping, Karolinska Institutet, Oulu, Eastern Finland, Radboud, Karlstad, and Eindhoven University of Technology.

### Public remote feeds

- Jobicy
- Himalayas

Remotive is implemented but disabled because its public API recommends a lower polling frequency than the main three-hour workflow. It can be enabled in a separate six-hour workflow.

## Disabled sources

A subsequent local live run on 19 December also found DeepMind's public page unavailable to the HTTP parser and HTTP 403 responses from both AcademicKeys RSS feeds. All three are now disabled. HKU collection is restricted to research-relevant titles; incomplete detail responses are reported and skipped when other valid vacancies remain. Explicit access challenges still stop the source. These decisions supersede the earlier experimental integration notes.


The December 2026 runner audit removed these six sources from active collection while retaining their configuration and manual links:

- 1910 Genetics: its configured Greenhouse board returns 404; the official rebranded company page still points to it.
- EURAXESS and jobRxiv: the runner receives 403 access denials; no access-control workaround is attempted.
- AcademicTransfer and Max Planck Society: runner network errors/timeouts persist despite existing retries. Their public sites remain online, so these are collection failures, not evidence that the organisations stopped recruiting.
- EMBL Workday: the official link is unchanged, but the collector cannot use its API. EMBL partner opportunities remain enabled separately.


- ScholarshipDB and FindAPostDoc: repeated HTTP 403 responses from the server environment.
- Nature Careers: automated access to relevant job paths is disallowed by its robots policy.
- EuroScienceJobs and EuroJobs: published terms restrict automated extraction.
- Remotive: permitted, but disabled in the three-hour workflow to respect its recommended polling frequency.
- Academic Positions, Times Higher Education Jobs, PostdocJobs, INOMICS, and ResearchGate: published terms restrict the intended automated collection.
- HigherEdJobs and Society for Neuroscience NeuroJobs: current responses are bot challenges, not usable listing data.
- Postdoc Opportunities: requested hostname does not resolve.
- EMBO Careers: the requested hostname does not resolve; its official community vacancies page currently has no listings against which to verify an adapter.
- New Scientist Jobs: the jobs service has closed.
- Indeed: no usable open job-search feed verified.

The notifier does not scrape LinkedIn, Indeed, Glassdoor, or ResearchGate. These sources are fragile, login-gated, or contractually risky for unattended scraping.

## Local setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
```

Create a Telegram bot with `@BotFather`, then configure this machine privately:

```bash
.venv/bin/python setup_telegram.py
```

The setup prompts for a hidden token and the numeric chat ID. Leave the chat ID blank to inspect recent chats after sending `/start` to the bot, then explicitly select the intended destination. It validates the bot/chat without sending a message and saves only valid credentials in the ignored local `.env`, with owner-only file permissions. Existing unrelated `.env` settings are preserved. GitHub Actions secrets are separate and are never downloaded to your laptop automatically. If a separate bot service consumes updates, enter the numeric chat ID manually instead.

You can also copy `.env.example` to `.env` and fill in `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` yourself.

Validate the files without credentials, then check the configured Telegram destination without sending a message:

```bash
python main.py --validate
python main.py --check-telegram
python -m unittest discover -s tests -v
python main.py --dry-run --sample sample_jobs.json
python main.py --dry-run
```

## Notification channels

Telegram is required and attempted first. Optional channels may remain configured as fallbacks; a job is considered delivered when at least one configured channel succeeds.

## Interactive bot — Phase 11

The interactive onboarding currently supports:

1. A user sends `/start`.
2. The bot asks their name.
3. The bot asks for science fields and skills.
4. The user confirms the summary before it is saved in `jobs.db`.
5. A user can send `/cv` and upload a text-based PDF CV.
6. The bot deterministically infers a draft name, scientific fields, skills, and current/recent career stage.
7. The user confirms the draft or rejects it and continues through manual onboarding.
8. The bot collects target roles, preferred locations, and remote/on-site/hybrid preferences.
9. The user confirms job preferences before they become active.
10. `/profile` displays all structured data stored for the current Telegram user.
11. `/delete_profile` permanently deletes that user's profile after exact confirmation.
12. Real collector runs maintain a separate science-only shared job catalogue for future matching.
13. `/jobs` ranks and displays up to five catalogue jobs using the user's confirmed profile and preferences.
14. `/schedule` collects and confirms an opt-in daily digest time and IANA timezone.
15. `/pause` disables reminders while retaining the configured time for later reuse.
16. `digest.py` provides timezone-aware, per-user digests with delivery deduplication.

Run it locally for testing:

```bash
.venv/bin/python interactive_bot.py
```

Keep that process running, open the bot in Telegram, and send `/start`, `/cv`, `/preferences`, `/profile`, `/jobs`, or `/schedule`. Stop it with `Ctrl+C`. PDF files are limited to 8 MB and 30 pages. Neither the PDF nor its raw text is saved; only a confirmed structured profile is retained. Extraction uses a local scientific vocabulary and no external AI service. `/delete_profile` removes the user's structured profile and preferences without touching shared job listings. Real scheduled runs upsert broadly filtered scientific vacancies and descriptions into `job_catalog`; dry-runs and sample runs never write to it. `/jobs` is read-only and returns at most five explainable matches. `/schedule` stores an opt-in daily time and timezone, while `/pause` disables it.

Preview all currently due digests without sending or recording anything:

```bash
.venv/bin/python digest.py
```

Preview one user immediately, regardless of their scheduled time:

```bash
.venv/bin/python digest.py --test-user TELEGRAM_USER_ID
```

Send one explicit test message without recording jobs as delivered:

```bash
.venv/bin/python digest.py --test-user TELEGRAM_USER_ID --send
```

`service.py` is the Phase 11 persistent entry point. It keeps Telegram polling active, refreshes the shared catalogue every three hours, and checks for due personalized digests every minute. All three operations share one SQLite database. The existing GitHub Actions workflow remains unchanged and continues running the original tailored notifier.

Test the persistent service locally before deploying it:

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python main.py --dry-run --sample sample_jobs.json
.venv/bin/python service.py
```

The last command starts the real Telegram poller and scheduler. Send `/start` or `/jobs` in Telegram, then stop it with `Ctrl+C`. It may perform a real catalogue refresh, but the collector runs in catalogue-only mode and does not send original-notifier alerts or alter `bot_state.json`. Due opted-in digests can be sent, exactly as they will be in production.

### Persistent Railway deployment

Railway is the recommended simple host for this long-polling SQLite version. Create one service from the GitHub repository and attach one volume mounted at `/data`. Add these service variables in Railway (never add their values to Git):

```dotenv
TELEGRAM_BOT_TOKEN=<BotFather token>
TELEGRAM_CHAT_ID=<owner chat ID used by the legacy notifier>
JOB_DB_PATH=/data/jobs.db
CATALOG_INTERVAL_SECONDS=10800
DIGEST_CHECK_INTERVAL_SECONDS=60
POST_RUN_SUMMARY=false
```

The included `Procfile` starts `python service.py`. Keep exactly one replica because Telegram long polling and a single SQLite volume are intentionally single-process. Do not enable Railway Serverless/sleep for this service; the bot must remain running to receive messages. Confirm in the deployment logs that the persistent service and Telegram poller started, then send `/start` to the bot. Profiles created in a local `jobs.db` are not automatically copied to Railway, so create the profile again after first deployment unless you deliberately migrate that database.

The deployment service performs only catalogue refreshes and personalized digests. Do not replace the existing GitHub Actions workflow: it preserves the original three-hour tailored notification behavior and its separate cached state.

Optional service settings:

- `CATALOG_INTERVAL_SECONDS`: catalogue refresh interval; default `10800` (three hours).
- `DIGEST_CHECK_INTERVAL_SECONDS`: due-digest check interval; default `60`.
- `JOB_DB_PATH`: defaults to local `jobs.db`; production should point inside the mounted volume.

Refresh the shared catalogue without sending notifications or changing notifier state:

```bash
.venv/bin/python main.py --catalog-only
```

### Telegram (primary)

```dotenv
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_CHAT_ID=123456789
```

For a private chat, open the bot in Telegram and send `/start`. To discover the numeric ID, visit `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` locally and read `message.chat.id`. Group IDs are usually negative; add the bot to the group and send a message first. `python main.py --check-telegram` then verifies the bot and chat without posting anything.

### Slack (optional legacy fallback)

```dotenv
SLACK_WEBHOOK_ALL=https://hooks.slack.com/services/...
SLACK_WEBHOOK_HIGH=
```

### Discord (optional fallback)

Create incoming webhooks for the desired Discord channels:

```dotenv
DISCORD_WEBHOOK_ALL=https://discord.com/api/webhooks/...
DISCORD_WEBHOOK_HIGH=
```

### ntfy

Subscribe to a long, private topic name in the ntfy phone or web app:

```dotenv
NTFY_TOPIC_URL=https://ntfy.sh/your-long-private-topic
NTFY_TOKEN=
```

### Pushover

```dotenv
PUSHOVER_APP_TOKEN=
PUSHOVER_USER_KEY=
```

## GitHub Actions secrets

Under **Repository → Settings → Secrets and variables → Actions**, add these two required secrets:

- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`

The local `.env` is not uploaded to GitHub, so these repository secrets must be added separately. The workflow validates both secrets and confirms access to the destination chat before collecting jobs. Optional fallback environment variables supported by the Python code are documented in `.env.example`, but the default workflow intentionally injects only Telegram.

The workflow runs at minute 23 every three hours in the Prague timezone. It restores `jobs.db` and `bot_state.json` from the Actions cache and saves state even if a later delivery fails. Failed deliveries remain eligible for retry; successfully recorded deliveries are retained. Cache expiry can still cause a fresh, silent seed run.

## If alerts stop arriving

GitHub automatically disables scheduled workflows in public repositories after 60 days without repository activity. Scheduled runs themselves do not prevent this. The December 2026 investigation found this repository's notifier disabled, with the last successful run on 8 November after the previous commit on 9 September.

Check [Actions](https://github.com/Gowtham-NJ/job_notifier/actions/workflows/job-notifier.yml). Re-enable the workflow there or run:

```bash
gh workflow enable job-notifier.yml --repo Gowtham-NJ/job_notifier
```

GitHub also documents that a write-authorized commit changing the cron expression reactivates an inactive schedule; this repair changes minute 17 to minute 23 while preserving the three-hour interval. This is a restart, not a permanent exemption from GitHub's inactivity policy. See [GitHub schedule documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

Use **Run workflow** for an immediate collection after re-enabling. If its state cache has expired, the first run seeds current vacancies without sending old listings; subsequent runs alert on new matches. A green run with no notifications can therefore be expected during seeding or when nothing new qualifies.

The collector now exits unsuccessfully if no source succeeds or any attempted job delivery fails. One failing source still does not prevent healthy sources from delivering. `run_log.txt` contains individual source and delivery errors. The persistent service reports failed catalogue refreshes through the same exit status.

The separate **Notifier checks** workflow runs tests and configuration/sample validation without notification credentials or live delivery. Local sample runs are always previews, even if `--dry-run` is omitted, and previews create neither a database nor notifier state. A live dry-run previews all current matches, including jobs already seen by the notifier.

### Telegram preflight failures

The Node 20 deprecation warning is separate from a failure in **Validate Telegram destination**. The workflows now use Node 24 actions (`checkout@v6`, `setup-python@v6`, `cache/restore@v5` and `cache/save@v5`).

The Telegram check sends no message. It checks `getMe` and `getChat`, retries temporary connection/server failures, and preserves Telegram's error description without exposing the token:

- **Missing configuration:** add repository Actions secrets named exactly `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. A local `.env` is not uploaded to GitHub.
- **Unauthorized / invalid token:** replace the repository token secret with the current BotFather token.
- **Chat not found / forbidden:** check the numeric chat ID. Open the bot and send `/start` in a private chat; unblock it if needed. Add it to the intended group/channel before checking that destination.
- **Connection/server failure:** the check retries up to three times. If the service remains unavailable, the job fails visibly and can be rerun.

An invalid token or inaccessible chat cannot be repaired by upgrading Node or skipping validation. Expand the failed step to obtain its actual error; `exit code 1` alone does not identify the cause.

## Matching priorities

Every country is accepted and the tailored profile has an empty `preferred_location_terms` list, so there is no country bonus. Global specialist boards and company feeds provide worldwide coverage; the regional university sources supplement them. This does not guarantee that every vacancy worldwide is indexed.

The tailored profile favours biomolecular MD, electron/charge transport and molecular junctions, DFT/QM/MM, excited-state and quantum dynamics, surface chemistry and computational materials. It also retains polymer/soft-matter, catalysis, MLIP data generation, applications-scientist and molecular-research-software opportunities. Senior scientific positions remain reviewable at standard priority; doctoral training, management and clearly experimental duties remain excluded.

A molecular/electronic-structure/materials signal is required before generic programming or scientific-computing roles can qualify. This prevents Python, HPC and a broad software title alone from producing a high-priority alert. Search interests and confirmed skills are deliberately separate in `profile.json`; no start-date or salary filter is applied. These changes affect the original tailored notifier. They do not overwrite profiles that users have independently confirmed in the interactive bot.

## Safe upgrade behavior

On the first real run, current matches are stored without being posted. When sources are added later, only those new sources are seeded. Later runs notify only genuinely new matches.

The tailored profile enables `exclude_doctoral_training` and `exclude_experimental_roles` (both default to `true`). These exclusions run before scoring: doctoral researchers, Ph.D. positions, studentships, enrolment requirements, and clearly experimental or wet-lab duties cannot qualify through unrelated computational keywords. Existing-PhD requirements, postdoctoral fellowships, experimental collaborators, and computational analysis of experimental data remain eligible. These are text-based rules; listings that omit their duties can still need review.

The interactive `/jobs` command and daily digests apply the same checks to existing catalogue rows. Doctoral training is excluded unless a user's target roles explicitly request it. Experimental roles are excluded for users whose science fields or target roles request computational or theoretical work; other users can still receive experimental science jobs. No database reset or migration is needed, and stored profiles, catalogue rows, and delivery history are preserved.

### No Telegram messages after a successful run

Initialization and newly added sources deliberately seed existing vacancies without sending them. Normal runs send only genuinely new matches, and `POST_RUN_SUMMARY` is disabled by default. Silence can therefore be expected even when collection is working.

To receive a snapshot now without deleting state or re-sending the entire backlog, open **Actions → Gowtham Job Notifier → Run workflow** and tick **Send one Telegram snapshot of current matches, including previously seen jobs**. This checks local credential configuration before collecting vacancies and sends one message containing up to five matches. It does not change seen-job history or source-seeding state. The default unchecked workflow continues the normal new-job alerts.

There is also a standalone **Send current matches to Telegram** workflow with no inputs. It runs manually or once when its workflow file is changed on `main`; normal notifier and source-audit runs do not trigger it.

Equivalent local command, with Telegram credentials configured:

```bash
python main.py --send-current-digest
```

For diagnosis, expand **Run notifier** and copy its final `Run summary` lines (or initialization/seeding message). The **Save notifier state** and **Post job cleanup** steps only confirm state storage and cleanup; they do not show delivery counts.

## Checking source health

The **Public source audit** workflow checks every enabled source in GitHub's runner when source configuration/code changes, or when started manually. It needs no Telegram secrets, sends no messages and does not change the database or notifier state. Its run summary reports fetched jobs, profile matches and errors separately. A source with no current jobs is a valid zero result; a challenge page without recognized listings fails visibly.

```bash
python audit_sources.py
python audit_sources.py --company RIKEN --company CSIRO --report /tmp/source-audit.json
```

A source being enabled means an adapter/configuration is present; use the latest successful audit as evidence of runner availability. Local fixture tests alone do not establish live access. Access denials are not bypassed; broken sources can be disabled with a reason in `companies.json`.

## Adding sources

Edit `companies.json`. Supported source types include:

```text
greenhouse, lever, ashby, smartrecruiters, workday,
recruitee, workable, rss, public_board, euraxess, academictransfer,
academicjobsonline, jobs_ac_uk, jobbnorge, arbeitnow,
researchjobs_cz, ccl, charmm_gui, molssi, cecam, iscb,
society_rse, max_planck, leibniz, inria, tyc,
helmholtz_ai, embl_partners, mathjobs, jobrxiv, sciencecareers, universitypositions,
jobicy, himalayas, remotive
```

Example Ashby source:

```json
{
  "company": "Example Company",
  "source_type": "ashby",
  "token": "example-company",
  "enabled": true
}
```

Example RSS source:

```json
{
  "company": "Example University",
  "source_type": "rss",
  "url": "https://example.edu/jobs.rss",
  "enabled": true
}
```

## Optional keyed APIs not enabled by default

The source audit also identified USAJOBS, Adzuna, Jooble, Careerjet, Reed, and The Muse. They require account registration, API keys, country-specific setup, attribution, or introduce substantial duplication. They are documented in `PORTAL_AUDIT.md` and should be added only after the no-key sources have been observed for a few weeks.

## Runtime files

- `jobs.db`: previously seen jobs
- `bot_state.json`: initialization and source-seeding state
- `run_log.txt`: fetch/post/error log

These files and `.env` should remain outside Git tracking.

The `jobs.db` file contains two separate job datasets: `jobs` preserves the original notifier's seen-job and deduplication behavior, while `job_catalog` stores shared scientific vacancies for future per-user matching.
