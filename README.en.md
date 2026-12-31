# Master's Application Manager

[简体中文](README.md) · v2.3.0 · [Install](docs/install.en.md) · [Try the demo](examples/README.md)

**Do you need another course, or just the paperwork?** Share a redacted transcript and a target program. The skill compares the admissions wording with your evidence and suggests up to three next steps.

Covers US Health Data Science (HDS), Biomedical Informatics (BMI), Health Informatics (HI), Bioinformatics (BIOINF), Biostatistics (BIOSTAT) and Computational Biology (COMPBIO).

**Choosing a field?** Try “/方向诊断 I studied biology and used Python for a class. Compare bioinformatics and computational biology for a data analysis career.” Get a comparison based on your goals, evidence and what to check next. [Try the examples](examples/README.md).

**Unable to take an elective at home?** Check whether formal academic credit is required, who issued it and whether your program recognizes the course. A platform certificate alone does not document college credit. [Community college checklist and email](references/prerequisites.md)

**Have a program in mind?** Share redacted course records and current requirements. The skill checks documented content, units, grades, timing and permission to combine or reuse credits.

You can reuse the file, shortlist, writing and planning workflows elsewhere. Check local rules for each program.

**Taking a US course from China?** Try `/补课库 BU-BS multivariable calculus` or `/补课库 UW-BHI Python`. Compare 76 courses and 132 sections or date windows from five community college providers with published rules for 19 representative programs. Verify academic credit, overseas enrollment, exam access and program approval separately. [Offline catalog and inquiries](references/bridge.md)

**Reviewing career paths?** Use `/履历池` to audit privately supplied CVs with dates for each position. The target is 30 graduates per field, with at most two per awarding institution across all six fields. The repository contains no personal profiles. [Criteria and schema](references/alumni.md)

## Start in 30 seconds

1. [Install the skill](docs/install.en.md) and enable it in a private workspace. In Codex, try `$masters-application-manager Check my prerequisites in English`.
2. Attach a redacted transcript or paste course details and admissions text. You can start with [fictional sample materials](examples/transcript.md).
3. Ask in your own words. Type “menu” for numbered choices. [Optional shortcuts](docs/shortcuts.en.md) include `/缺口 P01`.

## Example conversation

> **Applicant**　Only consider P01. I've attached a transcript and a Python project summary. Should I register for another class now?
>
> **Manager**　Check your transfer credits first. The records do not yet establish that you need another course.
>
> 1. **Calculus · Required, duration unclear.** “One year of calculus is required.” D01 shows only Calculus I. Look for a second term or transfer credit.
> 2. **Linear algebra · Required, equivalence unclear.** “A course in linear algebra is required.” The title Quantitative Methods in D01 is inconclusive. Compare its syllabus with the program's equivalency rules.
> 3. **Programming · Optional, strong preference.** “Programming experience is highly desirable but not required.” D02 describes Python data cleaning. Include a code sample and explain your contribution.

This illustrative exchange quotes fictional P01 requirements. For a real application, check the current admissions cycle. [Evidence rules in Chinese](references/evidence.md)

[Download the three-sheet Excel example](examples/shortlist.xlsx) · [View the corresponding tracker](examples/tracker.yaml)

![Workbook excerpts showing the decision, individual requirements and comparable cases](examples/preview.png)

## What to ask next

- **Shortlist**　“Compare the required courses at these two schools for clinical analytics.” The assistant checks your preferences before building a workbook.
- **Writing**　“Which internship best explains why I chose this program?” Connect contributions to specific resources and supporting evidence.
- **Graduate outcomes (Beta)**　“What do HI graduates do? Which internships helped?” Separate first destinations, current roles and doctoral study. School spotlights are labeled. Use these examples for qualitative comparisons only. [Sources and progress](references/outcomes.md)
- **Alumni**　“Find people with a background like mine.” The private shortlist allows two people per institution across all fields combined. The full library keeps earlier records. [Selection rules](references/decisions.md)
- **Switch assistants**　Request a handoff summary, attach it in a new conversation and ask “Restore my file and show my next step.” Keep originals for exact quotations.

With write access, progress lives in `applications/tracker.yaml` in your private workspace. Redact materials first. You handle messages, payments and submissions. [Privacy](docs/privacy.md)

## How it works

```mermaid
flowchart LR
  I[Materials and questions] --> S[SKILL.md routes the task]
  S -->|On demand| Y[skill.yaml fields and menu]
  S --> R[references/ rules]
  Y --> V[Check sources and evidence]
  R --> V
  V --> T[Local tracker.yaml]
  V -->|Optional| P[scripts/ calculations and export]
  P --> X[Excel shortlist]
```

## Evaluation and development

[20 scenarios](tests/scenarios.tsv) have offline component checks. All 20 offline scenarios passed locally on v2.3.0. Conversation trials are evaluated separately.

| Model | Two-round conversation pass rate |
|---|---|
| Claude | Untested |
| Codex / GPT | Untested |
| Gemini | Untested |
| DeepSeek | Untested |

[Evaluation protocol](docs/evaluation.md) · [Optional data tools](docs/data-tools.en.md) · [Migration](MIGRATION.md) · [MIT](LICENSE)
