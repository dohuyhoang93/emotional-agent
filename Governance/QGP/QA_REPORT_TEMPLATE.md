# QA Report Template — QGP v0.3.1 (SDD v3.1.1)

> **Trạng thái:** `Approved` — baseline port `SDD-PORT-2026-001` (2026-12-13)

> Copy thành `Documents/QA/Reports/REVIEW-<ARTIFACT>.md` hoặc `Documents/QA/Reports/QA-<CYCLE>-<GATE>-<NN>.md`. Điền đầy đủ; không bỏ mục.
> QA **không ký gate**; QA chỉ kết luận + bằng chứng. Human ký gate riêng.

---

## 0. Header

| Trường | Giá trị |
|---|---|
| Report ID | `QA-<CYCLE>-<GATE>-<NN>` hoặc `REVIEW-<ARTIFACT>` |
| Cycle ID / Process ID / Run ID | `<SDD-YYYY-NNN>` / `<Pxx-...>` / `<RUN-...>` |
| Gate | `G1 / G2 / G3 / G4 / G5 / G6 / G7 / G8 / G9 / OE` |
| Project / Profile | `<project>` / `<profile version>` |
| Candidate SHA | `<git sha hoặc N/A trước G8>` |
| Artifact versions/hashes | `<REQ vX sha256>`, `<ADR vY sha256>`, `<SPEC sha256>`, `<TEST_SPEC sha256>` |
| Date | `<YYYY-MM-DD>` |
| Executor ID / Session | `<executor agent/session>` |
| QA / Reviewer actor | `<model/session hoặc human>` |
| Independence declaration | QA ≠ Executor; chế độ `read-only`; không ký gate |
| FEEDBACK required | `Yes (FBK-...) / No` |

---

## 1. Verdict

- **Verdict:** `PASS | PASS_WITH_CONDITIONS | BLOCKED`
- **Severity counts:** BLOCKER=`n`, HIGH=`n`, MEDIUM=`n`, LOW=`n`
- **Tóm tắt 1–3 câu.**

---

## 2. Scope & Inputs

- Tài liệu/code đã đọc (liệt kê + hash).
- Phạm vi: dimension nào áp dụng (theo Profile/GATE_MATRIX).
- Ngoài phạm vi (nếu có) + lý do.

---

## 3. Method & Environment

- Môi trường: OS, container/image, DB, commit SHA.
- Lệnh đã chạy (build/test/e2e/perf/security) + thời gian.
- Công cụ/phiên bản.

---

## 4. Gate Checklist Results

| Dimension | Áp dụng | Kết quả | Ghi chú |
|---|---|:-:|---|
| D01 Identity | yes/no | ✅/⚠️/❌/n/a | |
| D02 Data lifecycle | | | |
| D03 State/concurrency | | | |
| D04 AuthZ/tenancy | | | |
| D05 Contract | | | |
| D06 Failure/recovery | | | |
| D07 Observability | | | |
| D08 Performance | | | |
| D09 Threat model | | | |
| D10 Privacy/retention | | | |
| D11 Data quality | | | |
| D12 Test integrity | | | |
| D13 Change/migration | | | |
| D14 Audit/governance | | | |
| D15 UX/a11y | | | |
| D16 Supply chain | | | |

---

## 5. Findings

| ID | Dimension | Severity | Evidence | Impact | Required action | Owner | Status |
|---|---|---|---|---|---|---|---|
| F-01 | D01 | BLOCKER | `file:line`, command+exit | ... | ... | ... | open/fixed/verified/waived |

- Evidence MUST tái lập được (command + exit code + log/DB query).
- Mỗi fix MUST có regression test (fail-trước-pass-sau) hoặc bằng chứng tương đương.

---

## 6. Evidence Appendix

- Build/test:
  - `<command>` → exit=`<code>`, log=`<path>`
- E2E:
  - `<command>` → `<n> passed / <m> failed / <k> skipped`, exit=`<code>`
- Performance:
  - `EXPLAIN ANALYZE ...` → `<output/tóm tắt>`, P95=`<...>`
- Security/at-rest:
  - Cross-user/cross-tenant: ...
  - DB/backup at-rest: ...
- DB queries/checks: ...

---

## 7. Conditions / Override

- Conditions (`PASS_WITH_CONDITIONS`):
  - `C-01`: `<điều kiện>`, owner, deadline, cách xác minh.
- Nếu Human override BLOCKED:
  - Lý do + risk acceptance + người chịu trách nhiệm + thời hạn (bắt buộc).

---

## 8. Residual Risk & Acceptance

| Risk | Mức | Mitigation/acceptance | Người chấp nhận |
|---|---|---|---|
| ... | ... | ... | ... |

---

## 9. Re-verification History

| Lần | Candidate SHA | Kết quả | Ghi chú |
|---|---|---|---|
| 1 | `<sha>` | BLOCKED | ... |
| 2 | `<sha>` | PASS | ... |

---

## 10. Sign-off

- **QA:** `<tên/model>` — `<ngày>` — verdict ở trên.
- **Human gate signature:** *(do Human điền; KHÔNG do QA)* — `APR/G5/G6 record + SHA`.

---
_Template version: QGP v0.3._
