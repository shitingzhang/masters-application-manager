# Developer tools

## Reading the results

Use `--list` for program IDs, then search by topic or course. Use `--include-excluded` to see rejected topic matches. Use `--excluded` separately for classes excluded because of access or data conflicts. A zero count under `--china-exam` means no class has verified China-based testing. A remote option alone does not certify that testing works in China.

| Field | Interpretation |
| --- | --- |
| courses, offerings | Distinct credit courses and their sections or date windows. Multiple windows do not earn multiple credits. |
| pricing | USD estimates. Check required co-enrollment, per-application fees, term fees, books and unknown charges. Quarter and semester units differ. |
| program, topic, status | Program, requirement and preliminary screening result. A policy match needs individual confirmation unless the program names the exact course and scope. |
| 需要正式学分 | Academic credit required. Use the credit-granting institution and transcript. A platform certificate alone is insufficient where credit is mandatory. |
| 逐课待核、待核 | Confirmation pending. A course may satisfy one part only. |
| counts, gaps, schools, largest_school | Accepted records and shortfalls per field, unique awarding institutions, and maximum across all six fields. |
| segments, after_graduation | Individual positions and those with a documented start or end month after graduation. Overlapping roles are separate. |

For the opt-in CV audit, start from the synthetic [JSON schema](../references/alumni.md). Run it on the full private file even when displaying only one field. Require a personally maintained profile or CV with the awarded degree, start and graduation months, and month-by-month positions. Record any missing duty description as `detail_status: not_listed`. One position needs additional evidence in `single_role_basis`. Explain interdisciplinary classification in `track_basis`. Audit all fields together for the two-person cap. The optional award-month-only mode never certifies completion.

## Course and CV checks

Run these commands from the repository root using Python 3.10+ and its standard library. See [catalog and scope](../references/bridge.md) and [private CV schema](../references/alumni.md). Use fresh file names for exports. CV checks read only a user-supplied private file.

```powershell
python -X utf8 scripts/bridge.py --list
python -X utf8 scripts/bridge.py --program BU-BS --keyword MAT219 --on 2026-12-29
python -X utf8 scripts/bridge.py --html bridge-2027.html
python -X utf8 scripts/alumni.py --help
```

## Other tools

For developers only. Paste a permitted excerpt or attach a redacted export for everyday use. Run commands from the repository root. Use Python 3.10+ with PyYAML and openpyxl for the full test suite. The shell examples below use Bash.

**Windows PowerShell** — use python, replace private paths with your own, and join Bash continuation lines into one command without the backslashes.

```powershell
python -m pip install pyyaml openpyxl
python -m unittest discover -s tests
$blind = Join-Path $env:TEMP "blind.tsv"
python tests/compare_sessions.py --output $blind
```

## Optional tools

You can use the skill without running scripts. The data extraction tools use the Python 3.10+ standard library. Run them from the repository root. Admissions comparisons use GradCafe, 1Point3Acres, and Reddit. Groups with fewer than 10 verified, distinct observations receive qualitative feedback only.

<details>
<summary>Check official quotations and maintain a private case library</summary>

Run `python3 scripts/evidence.py /path/to/claim.json` with a rule and an independently retrieved page. See the [evidence rules](../references/evidence.md). The checker compares supplied text and metadata offline. It cannot authenticate a domain or detect two fabricated inputs. A previous verification flag alone is insufficient.

Use only authorized, reviewed reports with the fields described in the GradCafe section. For this library, use P- plus 8–32 random alphanumeric characters for person and L- plus a similar code for locator. Keep the key to original posts in a separate private index. Use broad background categories and remove identifying details. SQLite is unencrypted and pseudonyms can still be identifiable.

```bash
python3 scripts/cases.py /path/to/private/cases.sqlite --append /path/to/private/reviewed.json
python3 scripts/cases.py /path/to/private/cases.sqlite
```

Both calls enforce the sample threshold. Duplicates do not increase the effective sample. A conflict rolls back the batch. To correct invalid records, build a new library from reviewed copies. Format checks cannot identify all personal data.

</details>

<details>
<summary>GradCafe · permissions, fields, and analysis</summary>

Check the [terms](https://www.thegradcafe.com/terms) and [robots.txt](https://www.thegradcafe.com/robots.txt). Only run permitted requests. The flag records your confirmation. Never bypass access controls, logins, or CAPTCHAs. The script identifies itself, waits eight seconds by default (minimum five), and fetches at most five pages.

```bash
python3 scripts/fetch_gradcafe.py --help
python3 scripts/analyze.py --help
```

```bash
python3 scripts/fetch_gradcafe.py "Biostatistics" --pages 1 --permitted -o /path/to/private/raw.json
python3 scripts/analyze.py /path/to/private/raw.json
```

Raw records are unverified. Review each original post before preparing a private JSON array. Replace example data paths with private paths outside this repository.

| Field | Required meaning |
|---|---|
| source, locator, captured_on | GradCafe, 一亩三分地, or Reddit, post reference, YYYY-MM-DD |
| school, program, intake, outcome | Exact program, track, campus, and intake. Only Accepted or 录取 qualify. |
| metric, value, basis | One numeric measure, scale, and definition |
| person | Anonymous key shared by confirmed duplicates. Isolate uncertain matches. |
| layer | Six fields — degree, gpa_band, language, research, internship, international |
| verified | Boolean true only after source, comparability, and duplication checks |

```bash
python3 scripts/analyze.py /path/to/private/reviewed.json > /path/to/private/report.json
```

Compare like-for-like cells by platform, program, intake, metric, scale, and background. Conflicting records require review. Small cells suppress all statistics, including counts. Larger cells include sample size, descriptive statistics, and provenance. Self-reports are subject to selection bias.

</details>

<details>
<summary>Compass and 1Point3Acres · public page extraction</summary>

```bash
python3 scripts/fetch_compass.py --help
python3 scripts/fetch_1point3acres.py --help
python3 scripts/fetch_compass.py --permitted \
  --url '<public case URL>' --select 'raw=<verified body selector>' -o /path/to/private/compass-raw.json
python3 scripts/fetch_1point3acres.py --permitted \
  --url '<public post URL>' --select 'title=<verified title selector>' \
  --select 'raw=<verified body selector>' \
  --select 'board=<verified board selector>' --group-by board -o /path/to/private/1point3acres-raw.json
```

Replace placeholders with authorized public URLs and verified selectors. Check site terms and robots.txt first. Each tag, #id, .class, tag#id, or tag.class selector must match one static element. Use up to five URLs, eight seconds apart by default (minimum five). Stop on redirects or access restrictions. Keep raw output private.

Compass pairs school and program entries with PASS or FAIL for archival use only. 1Point3Acres can extract scores from either “3.7 GPA” or “GPA: 3.7”. Explicit selectors take precedence. Verify mixed layouts manually. Missing fields are null. Review metadata.errors and the process exit status. No results do not imply zero admissions.

Neither raw output is ready for analysis. Only eligible sources may be included after review, deduplication, and stratification.

</details>

<details>
<summary>Snapshots, offline tests, and cross-assistant checks</summary>

Follow the [snapshot guide](../data/README.md) to reuse a matching private capture. Retain the original date and flag stale results. There is no automatic refresh or fallback.

```bash
python3 -m unittest discover -s tests -v
```

The tests use synthetic records. The optional review.py helpers rely on previously checked data. Web access and document interpretation depend on the host assistant.

Use [20 scenarios](../tests/scenarios.tsv) and run `python3 tests/compare_sessions.py --output "${TMPDIR:-/tmp}/blind.tsv"` to create prompts without answers. Use fresh conversations with the same skill version. Run two rounds and record model versions separately. Enter 符合 (pass), 不符合 (fail), or 未决 (unresolved), an integer follow-up count, and an evidence ID. Compare human annotations with `python3 tests/compare_sessions.py session1.tsv session2.tsv`. The tool cannot grade free text.

</details>
