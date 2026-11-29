import os
import re
import subprocess

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_file(rel_path):
    p = os.path.join(base_dir, rel_path)
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def strip_m2_duplicates(text):
    # Remove duplicate Sections 8..13 (Test Plan, Effort, RTM, Risk Register, Exit Criteria,
    # stale Weekly/Completion) and Section 16 unticked checklist, keeping Sections 1..7, 14, 15.
    idx8 = text.find("## 8. Test Plan")
    idx14 = text.find("## 14. Endpoint Weaknesses")
    idx16 = text.find("## 16. Submission & Demo Readiness Checklist")
    if idx8 != -1 and idx14 != -1:
        head = text[:idx8]
        tail = text[idx14:idx16] if idx16 != -1 else text[idx14:]
        note = (
            "> *Note: Shared Test Plan, Three-Point Estimation, RTM, Risk Register, Exit Criteria, "
            "and Weekly Monitoring & Completion Report appear once in Part I.*\n\n---\n\n"
        )
        return head + note + tail
    return text


def clean_latex_text(text):
    replacements = [
        (r"$\frac{O+4M+P}{6}$", "E = (O + 4M + P) / 6"),
        (r"$\frac{O + 4M + P}{6}$", "E = (O + 4M + P) / 6"),
        (r"$\le 250\text{ ms}$", "<= 250 ms"),
        (r"$\le 0.1\%$", "<= 0.1%"),
        (r"$\ge 80\%$", ">= 80%"),
        (r"$\ge 90\%$", ">= 90%"),
        (r"$\ge 90$", ">= 90"),
        (r"$T_{p95}$", "T_p95"),
        (r"$T_{p99}$", "T_p99"),
        (r"$\le$", "<="),
        (r"$\ge$", ">="),
        (r"$\rightarrow$", "->"),
    ]
    for a, b in replacements:
        text = text.replace(a, b)
    return text


sys_scope = read_file("docs/team/01_system_and_scope.md")
test_plan = read_file("docs/team/07_test_plan_and_estimation.md")
risk_exit = read_file("docs/team/08_risk_register_and_exit_criteria.md")
monitor_comp = read_file("docs/team/09_monitoring_and_completion.md")
weekly_prog = read_file("docs/team/10_weekly_progress_member2.md")
m1_report = read_file("docs/team/Member1_PDF_Section.md")
m2_report = strip_m2_duplicates(read_file("docs/team/Member2_PDF_Section.md"))
m3_report = read_file("docs/m3/report/Member3_Quality_Engineering_Report.md")
m1_ai = read_file("docs/team/ai_use_member1.md")
m2_ai = clean_latex_text(read_file("docs/team/ai_use_member2.md"))
m3_ai = clean_latex_text(read_file("docs/m3/ai-use-record.md"))

try:
    git_graph = subprocess.check_output(
        ["git", "log", "--oneline", "--graph", "--decorate", "-35", "master"],
        cwd=base_dir,
        text=True,
        encoding="utf-8",
        errors="replace",
    ).strip()
except Exception as e:
    git_graph = f"(git log unavailable: {e})"

header = """# Final Project Quality Engineering Report: Automated Testing of Expense Approval MIS

---

### Project Information & Group Details

| Parameter | Specification |
|---|---|
| **Course** | SE3002: Software Quality Engineering |
| **Academic Term** | Fall 2026 |
| **Section** | Section SE-C |
| **System Under Test** | Expense Approval Management Information System (Spring Boot 4.1, PostgreSQL 16, React 19) |
| **Repository URL** | https://github.com/Anfey-SE/expense-approval |
| **Upstream Repository** | https://github.com/LijuanTang94/expense-approval (MIT Licence) |
| **Baseline Commit** | `ae596c3` |
| **Final Integration** | Merged through PR #24 on `master` (final shared docs & PDF finalised by Member 1) |
| **Group Members** | **Member 1: Amna Hafeez (24I-3112) —** Static Analysis, White-Box Unit Testing, PIT Mutation, CI Quality Gate, UC1/UC2<br>**Member 2: Humna Attique (24I-3097) —** Test Management Lead, OpenAPI Specification, EP/BVA Test Data Generator, API Test Suite, UC3/UC4<br>**Member 3: Uswa Shafiq (24I-0761) —** Usability & WCAG 2.1 AA Accessibility, Defensive Security, k6 Performance, ACID Failure Recovery, UC5/UC6, Defect RCA |

---

## Executive Summary & Work Allocation Matrix

This document compiles the complete, end-to-end quality engineering deliverables for the Expense Approval MIS project. Testing was conducted across the software lifecycle, encompassing static code analysis, statement/branch white-box coverage, mutation analysis with custom domain mutators, specification-based equivalence partitioning and boundary value analysis, REST API integration, browser end-to-end automation, non-functional accessibility and defensive security audits, and load/stress recovery benchmarks.

### Work Division and Component Traceability

| Functional Area | Primary Deliverables | Lead Author | Marks Weighting | Status |
|---|---|---|---|---|
| **System & Scope** | Baseline verification, 16 functional requirements, 4 business rules, 3 user roles, seed data & reset scripts | Member 1 (Shared) | 5 | Complete (`docs/team/01_system_and_scope.md`) |
| **Static Analysis** | SonarQube Community scan, file/method complexity, 0 debt/smells, upstream security rules documented | Member 1 (24i-3112) | 5 | Complete (Reliability A, Security D documented) |
| **Test Plan, Estimation & Traceability** | 6-week schedule, 3-point effort estimation (E = (O + 4M + P) / 6) vs actuals, 16-req RTM | Member 2 (24i-3097) | 7 | Complete (78.00h actual vs 92.48h expected, -15.7% NOT MET) |
| **Risk Register & Exit Criteria** | 5x5 Risk Matrix (8 product + 2 project risks), heat map, EC-1/EC-2/EC-3 | Member 2 (24i-3097) | 5 | EC-1 Met, EC-2 Met, EC-3 Partially Met |
| **Monitoring & Completion Report** | Weekly GQM tracking, test completion report, release recommendation | Member 2 (24i-3097) | 5 | Complete (`GO with accepted known issues`) |
| **White-Box Testing** | JaCoCo 100% line/branch on 6 core classes, MCC & MC/DC on `assertCanDecide`, 136 team unit tests | Member 1 (24i-3112) | 16 | Complete (100% JaCoCo, 100% MC/DC) |
| **OpenAPI & Test Data Generator** | OpenAPI 3.0.3 spec (11 paths; 10 implemented), EP/BVA generator (257 cases), live regen demo | Member 2 (24i-3097) | 7 | Complete (`openapi.yaml`, `generate_test_data.py`) |
| **API & Integration Tests** | 120 API tests (EP, BVA, state transitions, idempotency, concurrent double-approve, coverage) | Member 2 (24i-3097) | 10 | Complete (120/120 passing in CI `python-api-tests`) |
| **Use-Case Specifications (UC1-UC6)** | Formal specs with preconditions, postconditions, 2+ alt & 2+ exc flows per UC | All Members | 3 | Complete (UC1/UC2 M1, UC3/UC4 M2, UC5/UC6 M3) |
| **Use-Case Automation (UC1-UC6)** | Playwright E2E automation: M1 (10), M2 (8), M3 (9) | All Members | 6 | Complete (27/27 Playwright tests passing) |
| **Mutation Testing & CI Gate** | PIT mutation + 2 custom mutators (99%, 81/82), GitHub Actions CI (`quality-gate`), PR #3/#5 | Member 1 (24i-3112) | 8 | Complete (81/82 killed; PR #3 blocked, PR #5 green) |
| **Usability & Accessibility** | Lighthouse audits, axe-core scans, UI fix `53f7568`, keyboard navigation tests | Member 3 (24i-0761) | 5 | Complete (`/requests/new` 75 -> 100/100, 0 axe) |
| **Defensive Security** | 5-role access matrix, OWASP ZAP passive scan (0 High), npm audit (2 High dev), Dependency-Check | Member 3 (24i-0761) | 6 | ZAP 0 High; 2 High npm audit (dev) & NVD key open |
| **Performance & Recovery** | k6 load tests (4 runs, 11,318 reqs, p95 13.12-19.19 ms), PostgreSQL failure recovery (0 dupes) | Member 3 (24i-0761) | 5 | Complete (p95 <= 19.19 ms, 0.00% err, 0 dupes) |
| **Defect Management & RCA** | Issue drafts, GitHub Issues (#4 closed, #8/#9 open), 5 Whys RCA, Pareto & Fishbone | Member 3 (24i-0761) | 7 | Complete (`docs/m3/defects/`, `docs/team/issues/`) |
| **Viva & AI-Use Record** | Individual AI-use disclosures, prompt archives, viva readiness notes | All Members | 20 | Complete (M1, M2, M3 disclosures) |

---
"""

parts = [
    header,
    "\n# PART I: SHARED TEST MANAGEMENT & SYSTEM SPECIFICATION\n*(Originally drafted by Member 2 — Shared Test Management Lead; finalised by Member 1 because Member 2 was unavailable)*\n\n",
    sys_scope,
    "\n---\n\n",
    test_plan,
    "\n---\n\n",
    risk_exit,
    "\n---\n\n",
    monitor_comp,
    "\n---\n\n",
    weekly_prog,
    "\n---\n\n# PART II: MEMBER 1 CONTRIBUTION (24i-3112)\n*(Static Analysis, White-Box Unit Testing, PIT Mutation Testing, CI Pipeline, UC1 & UC2)*\n\n",
    m1_report,
    "\n---\n\n# PART III: MEMBER 2 CONTRIBUTION (24i-3097)\n*(OpenAPI Specification, Automated EP/BVA Test Data Generator, API Integration Suite, UC3 & UC4)*\n\n",
    m2_report,
    "\n---\n\n# PART IV: MEMBER 3 CONTRIBUTION (24i-0761)\n*(Usability & Accessibility, Defensive Security, k6 Performance, ACID Failure Recovery, UC5 & UC6, Defect RCA)*\n\n",
    m3_report,
    "\n---\n\n# PART V: CONSOLIDATED AI ASSISTANCE DISCLOSURES\n\n",
    "> **Finalisation Disclosure:** Shared test management documents (`07_test_plan_and_estimation.md`, `08_risk_register_and_exit_criteria.md`, `09_monitoring_and_completion.md`, `10_weekly_progress_member2.md`) and the final PDF build were finalised by Member 1 (24I-3112) with Antigravity because Member 2 was unavailable.\n\n",
    "### AI Usage Record — Member 1 (24i-3112)\n\n",
    m1_ai,
    "\n---\n\n### AI Usage Record — Member 2 (24i-3097)\n\n",
    m2_ai,
    "\n---\n\n### AI Usage Record — Member 3 (24i-0761)\n\n",
    m3_ai,
    f"""
---

### Appendix: Git Commit History & Build Traceability

#### Pull Request Integration Summary (`Anfey-SE/expense-approval`)

| PR | Branch | Author | Status | Summary |
|---|---|---|---|---|
| **#1** | `member1/white-box-unit-tests` | Anfey-SE | Merged | White-box unit tests, JaCoCo, PIT, SonarQube, CI workflow |
| **#2** | `member1/decision-state-boundary-tests` | Anfey-SE | Merged | Decision tables, state transitions, DTO boundary tests |
| **#3** | `demo/blocked-drop-department-check` | Anfey-SE | **Closed (not merged)** | Blocked PR demonstration (3 unit test failures) |
| **#5** | `fix/currency-validation` | Anfey-SE | Merged (`0dfa6ce`) | Currency `@Pattern` fix (closes Issue #4) |
| **#6** | `docs/evidence-blocked-and-fix-pr` | Anfey-SE | Merged (`64b2d50`) | Blocked PR & fix PR CI logs and screenshots |
| **#7** | `member1/use-cases-uc1-uc2` | Anfey-SE | Merged | UC1 & UC2 specs and 10 Playwright E2E tests |
| **#10** | `member1/final-docs` | Anfey-SE | Merged | Consistency fixes, hand-off notes, PDF section, prompts |
| **#11** | `member1/final-checks` | Anfey-SE | Merged | Tool versions, coverage scope, `SecurityWhiteBoxTest` (136 tests) |
| **#12–#18** | `member2/*` | humnaattique4-sys | Merged | OpenAPI spec, EP/BVA generator, 120 API tests, UC3/UC4 E2E, CI `python-api-tests`, GQM reports |
| **#19** | `member3/usability-security-performance-uc5-uc6` | humnaattique4-sys | Merged | UC5/UC6 E2E (9), a11y fix `53f7568`, ZAP, k6, recovery, RCA |
| **#20–#24** | `member2/*` | humnaattique4-sys | Merged | Combined report, PDF generator, formatting, logo & URL fixes |

#### Raw Git Log (`git log --oneline --graph --decorate -35 master`)

```text
{git_graph}
```

- **Release Recommendation:** **GO FOR RELEASE — With Accepted Known Issues** (EC-1 Met, EC-2 Met, EC-3 Partially Met).
"""
]

combined = "".join(parts)

emoji_replacements = {
    '✅': '[Passed]',
    '🔄': '[In Progress]',
    '⚠️': '[Accepted]',
    '❌': '[Failed]',
    '✓': '[Passed]',
    '✗': '[Failed]',
    '✕': '[x]',
    '🟢': '[Approved]',
    '🎯': '',
    '👉': '',
    '📸': 'Figure: ',
    '🎉': '',
}
for k, v in emoji_replacements.items():
    combined = combined.replace(k, v)

combined = re.sub(r'\*{3,}', '**', combined)

out_path = os.path.join(base_dir, "docs", "team", "Final_Project_Report_Combined.md")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(combined)

print("Saved Final_Project_Report_Combined.md cleanly! Length:", len(combined))
