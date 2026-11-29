# Member 1 (24i-3112) — Quality Engineering Summary

## 1. System and Scope

The system under test is **Expense Approval**, a full-stack reimbursement workflow application (Spring Boot 4.1 / Java 21 backend, PostgreSQL 16 + Flyway schema, React 19 + TypeScript frontend) with three roles (`EMPLOYEE`, `MANAGER`, `FINANCE`) and a five-state lifecycle (`DRAFT` → `SUBMITTED` → `MANAGER_APPROVED` → `FINANCE_APPROVED` / `REJECTED`).
Source: [`docs/team/01_system_and_scope.md`](01_system_and_scope.md).

Member 1 scoped white-box unit testing, JaCoCo enforcement, static analysis, PIT mutation testing, CI quality gating, and UC1/UC2 Playwright E2E automation on the core domain and service layer (`ExpenseService`, `AuthService`, `RequestStatus`, `ExpenseRequest`) plus `ExpenseDtos` validation.

---

## 2. Static Analysis (SonarQube)

Scanned with SonarQube Community `26.11.0.134175` using team-only JaCoCo XML (`75` unit tests at scan time; `ExpenseController` at `0.0%` proves integration tests were excluded).
Evidence: [`docs/team/evidence/05_sonar_measures.txt`](evidence/05_sonar_measures.txt), [`docs/team/02_static_analysis.md`](02_static_analysis.md).

| Metric | Measured Value | Plain-Language Meaning |
|---|---|---|
| Quality Gate | **OK** (`SQE-CI`: PASSED) | All quality gate thresholds met |
| Bugs | **0** (Reliability **A**) | No static reliability defects |
| Vulnerabilities | **2** (Security **D**) | Both upstream in `SecurityConfig.java` (`S4502` CSRF disabled for stateless JWT; `S5122` CORS wildcard) |
| Code Smells | **0** (0 min debt, Rating **A**) | Clean maintainability |
| Overall Coverage | **56.9%** (55.9% line, 61.1% branch) | Unit tests only; scoped classes are 100% |
| Duplication | **0.0%** | No duplicated blocks |
| Cyclomatic / Cognitive Complexity | **171 / 53** (project) | `ExpenseService.java` file-level: **45 / 22** |

**Hand-calculated vs Sonar complexity**: SonarQube exposes complexity at **file level only** (`ExpenseService.java` = 45 cyclomatic, 22 cognitive). Hand-calculation on `ExpenseService.assertCanDecide` gives `V(G) = E - N + 2 = 15 - 11 + 2 = 6`, and `predicates + 1 = 4 ifs + 1 && + 1 = 6`.
Evidence: [`docs/team/03_mcdc_and_cfg.md`](03_mcdc_and_cfg.md), [`docs/team/evidence/05_sonar_measures.txt`](evidence/05_sonar_measures.txt).

---

## 3. White-Box Testing (JaCoCo, MCC, MC/DC)

- **JaCoCo 100% gate** (enforced in `pom.xml`): `ExpenseService` (100% line/branch), `AuthService` (100% line/branch), `RequestStatus` (100% line/branch), `JwtService` (100% line/branch), `AppUserPrincipal` (100% line/branch), `ExpenseRequest` (100% line).
  Evidence: [`docs/team/10_coverage_scope.md`](10_coverage_scope.md), [`docs/team/evidence/06_team_only_clean_jacoco.txt`](evidence/06_team_only_clean_jacoco.txt).
- **MCC & MC/DC (`assertCanDecide`)**: 7 feasible condition combinations (short-circuit `if` chain prevents reaching later guards when earlier ones throw) and full MC/DC independence pairs for D1, D2, D3-A, D3-B, and D4 mapped to `ExpenseServiceWhiteBoxTest`.
  Evidence: [`docs/team/03_mcdc_and_cfg.md`](03_mcdc_and_cfg.md), [`docs/team/05_decision_tables.md`](05_decision_tables.md), [`docs/team/06_state_transitions.md`](06_state_transitions.md).

#### Full MCC Table for `ExpenseService.assertCanDecide` (from `03_mcdc_and_cfg.md` L152–167)

| Row | D1 | D2 | A | B | D4 | Outcome | Feasible? | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | T | — | — | — | — | NOT_PENDING | Yes | D1 true -> exit N2; D2/A/B/D4 not evaluated |
| 2 | F | T | — | — | — | Role 403 | Yes | D2 true -> exit N4 |
| 3 | F | F | T | T | — | Dept 403 | Yes | D3=A && B (B is `!dept.equals(myDept)`, so B=T means different dept) |
| 4 | F | F | T | F | T | Self 403 | Yes | D3=F (A=T,B=F -> same dept), D4=T |
| 5 | F | F | T | F | F | Allow | Yes | D3=F, D4=F -> normal return |
| 6 | F | F | F | — | T | Self 403 | Yes | A=F (FINANCE) -> D3 short-circuits to false; D4=T |
| 7 | F | F | F | — | F | Allow | Yes | A=F, D4=F -> normal return |
| 8 | F | F | T | — | — | — | Infeasible | A=T means needed=MANAGER; D2=F means me.role=MANAGER; B must be evaluated |
| — | F | F | F | T | — | — | Infeasible | A=F short-circuits; B is never read |

#### MC/DC Independence Pairs Summary (`03_mcdc_and_cfg.md` L241–247)

| Condition | True-case test method(s) | False-case test method(s) |
|---|---|---|
| D1 (`needed==null`) | `approve_statusAwaitingNobody_isNotPending_D1` (x3 statuses) | `approve_financeOnRequestFromAnotherDepartment_isAllowed_D3_A_false` |
| D2 (`role mismatch`) | `approve_employeeOnSubmitted_wrongRole_D2`, `approve_managerOnManagerApproved_wrongRole_D2` | `approve_financeOnRequestFromAnotherDepartment_isAllowed_D3_A_false` |
| A (`needed==MANAGER`) | `approve_managerOtherDepartment_isForbidden_D3_BtoTrue` | `approve_financeOnRequestFromAnotherDepartment_isAllowed_D3_A_false` |
| B (`!dept.equals(myDept)`) | `approve_managerOtherDepartment_isForbidden_D3_BtoTrue` | `approve_managerSameDepartment_isAllowed_D3_BtoFalse` |
| D4 (`self-decision`) | `approve_managerOnOwnRequest_isForbidden_D4_true`, `approve_financeOnOwnRequest_isForbidden_D4_true` | `approve_financeOnRequestFromAnotherDepartment_isAllowed_D3_A_false` |
- **Unit suite total**: **136** team tests (`DomainWhiteBoxTest`: 15, `AuthServiceWhiteBoxTest`: 11, `ExpenseServiceWhiteBoxTest`: 53, `ExpenseDtosValidationWhiteBoxTest`: 46, `SecurityWhiteBoxTest`: 11); **168** total tests with upstream suite (`125` / `157` historically at PR #5).
  Evidence: [`docs/team/10_coverage_scope.md`](10_coverage_scope.md), [`docs/team/evidence/12_fix_pr_after_logs.zip`](evidence/12_fix_pr_after_logs.zip).

---

## 4. Mutation Analysis (PIT + Custom Mutators)

- **Score (`DEFAULTS` + 2 custom mutators)**: **74/82 (90%)** before fixes → **81/82 (99%)** after adding 4 assertion-strengthening tests; extended `ALL` + custom: **312/333 (94%)** → **328/333 (98%, 99% test strength)**.
- **Custom business-rule mutators** (`tools/pit-custom-mutators/`):
  1. `DROP_DEPARTMENT_CHECK` (BR2): drops manager department equality check in `assertCanDecide` (**1/1 killed**).
  2. `SWAP_APPROVER_ROLE` (BR3/BR4): swaps `Role.MANAGER` and `Role.FINANCE` in `RequestStatus.approverRole()` (**2/2 killed**).
- **Surviving mutants**: **21** survivors/no-coverage mutants were analysed in the extended run (`ALL` + custom): **16** were killed by new assertion-strengthening tests, and **5** remain equivalent/unreachable (1 in `DEFAULTS`: `setStatus(DRAFT)` redundant with field default; plus Hibernate lazy-touch `.size()` and `javac` `MatchException` switch defaults). See [`docs/team/04_mutation_testing.md`](04_mutation_testing.md) for the full survivor table.
  Evidence: [`docs/team/04_mutation_testing.md`](04_mutation_testing.md), [`docs/team/evidence/07_pit_defaults_custom_after_run.txt`](evidence/07_pit_defaults_custom_after_run.txt), [`docs/team/evidence/07_pit_all_custom_after_run.txt`](evidence/07_pit_all_custom_after_run.txt).

#### Analysed Non-Killed Mutants (`ALL` + custom, from `04_mutation_testing.md` L122–146)

| # | Class & Method | Line | PIT Status | Mutator | Classification | Reason |
|---:|---|---:|---|---|---|---|
| 1 | `ExpenseService.list` | 82 | `NO_COVERAGE` | `ConstructorCallMutator` | Equivalent in practice | `javac` unreachable enum switch default (`MatchException`) |
| 2 | `ExpenseService.assertCanView` | 187 | `NO_COVERAGE` | `ConstructorCallMutator` | Equivalent in practice | `javac` unreachable enum switch default (`MatchException`) |
| 3 | `ExpenseService.create` | 53 | `SURVIVED` | `VoidMethodCallMutator` | Equivalent | `ExpenseRequest.java:69` defaults `status = DRAFT` |
| 4 | `ExpenseService.get` | 95 | `SURVIVED` | `NonVoidMethodCallMutator` | Equivalent in practice | `RequestDetail.of(r)` already reads `items` in tx |
| 5 | `ExpenseService.get` | 96 | `SURVIVED` | `NonVoidMethodCallMutator` | Equivalent in practice | `RequestDetail.of(r)` already reads `approvals` in tx |
| 6 | `ExpenseService.create` | 50 | `SURVIVED` | `NonVoidMethodCallMutator` | Weak assertion | `d.title()` not asserted (killed by `create_copiesTitleAndAllItemFields`) |
| 7 | `ExpenseService.create` | 50 | `SURVIVED` | `VoidMethodCallMutator` | Weak assertion | `setTitle` not asserted (killed by `create_copiesTitleAndAllItemFields`) |
| 8 | `ExpenseService.toItem` | 64 | `SURVIVED` | `NonVoidMethodCallMutator` | Weak assertion | `item.description()` not asserted (killed) |
| 9 | `ExpenseService.toItem` | 64 | `SURVIVED` | `VoidMethodCallMutator` | Weak assertion | `setDescription` not asserted (killed) |
| 10 | `ExpenseService.toItem` | 65 | `SURVIVED` | `NonVoidMethodCallMutator` | Weak assertion | `item.category()` not asserted (killed) |
| 11 | `ExpenseService.toItem` | 65 | `SURVIVED` | `VoidMethodCallMutator` | Weak assertion | `setCategory` not asserted (killed) |
| 12 | `ExpenseService.toItem` | 70 | `SURVIVED` | `NonVoidMethodCallMutator` | Weak assertion | `item.incurredOn()` not asserted (killed) |
| 13 | `ExpenseService.toItem` | 70 | `SURVIVED` | `VoidMethodCallMutator` | Weak assertion | `setIncurredOn` not asserted (killed) |
| 14 | `ExpenseService.transition` | 199 | `SURVIVED` | `VoidMethodCallMutator` | Weak assertion | `a.getRequest()` not asserted (killed by `approve_setsApprovalRequestBackReference`) |
| 15 | `AuthService.register` | 56 | `SURVIVED` | `NonVoidMethodCallMutator` | Weak assertion | `email` not asserted (killed by `register_persistsEmailAndFullName`) |
| 16 | `AuthService.register` | 56 | `SURVIVED` | `VoidMethodCallMutator` | Weak assertion | `setEmail` not asserted (killed) |
| 17 | `AuthService.register` | 58 | `SURVIVED` | `NonVoidMethodCallMutator` | Weak assertion | `fullName` not asserted (killed) |
| 18 | `AuthService.register` | 58 | `SURVIVED` | `VoidMethodCallMutator` | Weak assertion | `setFullName` not asserted (killed) |
| 19 | `AuthService.login` | 71 | `SURVIVED` | `ConstructorCallMutator` | Weak assertion | Auth token arg not captured (killed by `login_passesEmailAndPasswordToAuthenticationManager`) |
| 20 | `AuthService.login` | 71 | `SURVIVED` | `NonVoidMethodCallMutator` | Weak assertion | Principal email not asserted (killed) |
| 21 | `AuthService.login` | 71 | `SURVIVED` | `NonVoidMethodCallMutator` | Weak assertion | Credentials password not asserted (killed) |

---

## 5. CI Quality Gate

Workflow [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) enforces:
- 100% JaCoCo check on the 6 scoped classes,
- Full suite (`168` tests — `136` team + `32` upstream; `157` historically at PR #5),
- SonarQube `SQE-CI` gate (`bugs > 0`, `vulnerabilities > 2`, `code_smells > 0`, `coverage < 50%`, `duplication > 3%` — derived from measured baseline so upstream issues don't falsely block PRs while regressions fail),
- PIT mutation threshold **`95%`** (set below `99%` to allow the 1 equivalent mutant).

**Gate demonstrations** (Evidence: [`docs/team/09_blocked_and_fix_pr.md`](09_blocked_and_fix_pr.md)):
- **Blocked PR #3** (`demo/blocked-drop-department-check`, run [45770054227](https://github.com/Anfey-SE/expense-approval/actions/runs/45770054227)): failed at team-tests step (`Tests run: 120, Failures: 3`). Never merged.
- **Fix PR #5** (`fix/currency-validation`, Issue #4):
  - Commit 1 red (run [45794816172](https://github.com/Anfey-SE/expense-approval/actions/runs/45794816172)): `Tests run: 121, Failures: 1` (`currency_numeric123_isInvalid`).
  - Commit 2 green (run [45866994641](https://github.com/Anfey-SE/expense-approval/actions/runs/45866994641)): added `@Pattern(regexp = "[A-Za-z]{3}")` + 4 tests; **125** team tests, **157** full suite, Sonar `QUALITY GATE STATUS: PASSED`, PIT **81/82 (99%)**. Merged (`0dfa6ce`).

---

## 6. Use Cases UC1 & UC2 (Playwright E2E)

Automated in [`tests/team/e2e/`](../../tests/team/e2e/) (Chromium, `workers: 1`). Every test asserts both displayed UI and an independent postcondition (reload, API `GET`, or list check).
Evidence: [`docs/team/uc/UC1_submit_draft.md`](uc/UC1_submit_draft.md), [`docs/team/uc/UC2_create_draft.md`](uc/UC2_create_draft.md), [`docs/team/evidence/uc/run1.txt`](evidence/uc/run1.txt), [`docs/team/evidence/uc/run2.txt`](evidence/uc/run2.txt), [`docs/team/evidence/uc/mutation_check_currency.txt`](evidence/uc/mutation_check_currency.txt).

| UC | Flow | Test Name | Postcondition Assertion | Result |
|---|---|---|---|---|
| UC1 Submit | M | `UC1_M_submit_draft` | `uc1-submit.spec.ts` L25–29 (`page.reload()`, status + button gone + trail) | Passed (2/2 runs) |
| UC1 Submit | A1 | `UC1_A1_submit_three_items` | `uc1-submit.spec.ts` L58–62 (`page.reload()`, status + total + trail) | Passed (2/2 runs) |
| UC1 Submit | A2 | `UC1_A2_draft_not_submitted` | `uc1-submit.spec.ts` L78–82 (`page.reload()`, still `draft` + button visible) | Passed (2/2 runs) |
| UC1 Submit | E1 | `UC1_E1_button_gone_after_submit` | `uc1-submit.spec.ts` L103–106 (`page.reload()`, button count 0) | Passed (2/2 runs) |
| UC1 Submit | E2 | `UC1_E2_cross_user_access_denied` | `uc1-submit.spec.ts` L130–133 (`page.goto("/")`, absent from Carol's list) | Passed (2/2 runs) |
| UC2 Create | M | `UC2_M_create_draft_one_item` | `uc2-create.spec.ts` L31–41 (API `GET /api/requests/{id}`) | Passed (2/2 runs) |
| UC2 Create | A1 | `UC2_A1_add_remove_items` | `uc2-create.spec.ts` L76–84 (API `GET /api/requests/{id}`) | Passed (2/2 runs) |
| UC2 Create | A2 | `UC2_A2_remove_button_disabled` | `uc2-create.spec.ts` L105–108 (`page.goto("/")`, absent from list) | Passed (2/2 runs) |
| UC2 Create | E1 | `UC2_E1_blank_title` | `uc2-create.spec.ts` L128–131 (`page.goto("/")`, absent from list) | Passed (2/2 runs) |
| UC2 Create | E2 | `UC2_E2_invalid_currency` | `uc2-create.spec.ts` L153–156 (`page.goto("/")`, absent from list) | Passed (2/2 runs); failed when `@Pattern` removed |

#### UC1 & UC2 Specifications Summary (from `UC1_submit_draft.md` & `UC2_create_draft.md`)

- **UC1 — Employee submits a draft for approval** (Actor: Employee `alice@acme.com`):
  - **Preconditions:** (1) Employee is logged in. (2) A `DRAFT` expense request exists, owned by the employee, with >= 1 line item.
  - **Postconditions:** (1) Status is `SUBMITTED` (UI + reload). (2) Approval trail has a `SUBMIT` row (`draft -> submitted`). (3) `"Submit for approval"` button is no longer visible.
  - **Main Flow (`UC1_M`):** Create draft with 1 item -> click `"Submit for approval"` -> status becomes `submitted`, trail shows `SUBMIT`.
  - **Alternative Flows:** `UC1_A1` (submit draft with 3 items from Travel, Meals, Supplies; verify total & trail); `UC1_A2` (create draft and do not submit; status `draft`, button visible, trail `"Not submitted yet."`).
  - **Exception Flows:** `UC1_E1` (`"Submit for approval"` button disappears after submit and stays gone on reload); `UC1_E2` (Carol `carol@acme.com` opens Alice's request URL -> `"Request not found"`, absent from Carol's list).
- **UC2 — Employee creates a draft with line items** (Actor: Employee `alice@acme.com`):
  - **Preconditions:** (1) Employee is logged in.
  - **Postconditions:** (1) New request exists with status `DRAFT`. (2) Redirected to `/requests/{id}`. (3) Title, description, currency, items, and total match submitted values.
  - **Main Flow (`UC2_M`):** Click `"New request"`, fill 1 item, click `"Create draft"` -> lands on `/requests/{id}` with `draft` and matching total.
  - **Alternative Flows:** `UC2_A1` (add 3 items, remove middle item via `✕`, verify live Total updates `USD 100.00 -> USD 70.00`); `UC2_A2` (`✕` Remove button is disabled when only 1 item remains).
  - **Exception Flows:** `UC2_E1` (blank title blocked by HTML5 `required`, nothing created); `UC2_E2` (currency `"123"` rejected by server `@Pattern`, `.error` shows `"Request validation failed"`, nothing created).

---

## 7. Findings (Defects & Observations)

1. **Issue #4 (closed, Fixed in PR #5)**: `CreateRequest.currency` lacked `@Pattern(regexp = "[A-Za-z]{3}")`, accepting `"123"` ([`docs/team/issues/currency_validation.md`](issues/currency_validation.md)).
2. **Issue #8 (open, bug — Minor UX)**: `NewRequest.tsx` displays generic `"Request validation failed"` instead of field-level `"currency must be 3 letters"` ([`docs/team/issues/ui_generic_validation_error.md`](issues/ui_generic_validation_error.md)).
3. **Issue #9 (open, enhancement/observation)**: `PUT /api/requests/{id}` exists in `ExpenseController.java`, but no edit form exists in the React UI (covered by Member 2 at API level; [`docs/team/issues/ui_no_edit_form.md`](issues/ui_no_edit_form.md)).

---

## 8. Limitations

- Playwright E2E tests (`tests/team/e2e/`) are run locally against the live app (`:5173` / `:8081`) and are **not** yet wired into CI (`quality-gate`).
- Upstream integration tests (`src/test/`) require Docker (Testcontainers PostgreSQL 16).
- `ExpenseController.java` and security filters have `0.0%` coverage in team unit-only JaCoCo/Sonar runs (covered by upstream integration tests and Member 2's API tests).
