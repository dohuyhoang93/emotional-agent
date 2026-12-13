# Emotional-Agent — Documents Directory Map (SDD v3.1.1)

> **Tiêu chuẩn áp dụng:** Spec-Driven Development Guide v3.1.1 + QGP v0.3.1
> **Port record:** `SDD-PORT-2026-001` (2026-12-13) — bộ khung SDD port từ `/home/hoang/Demo/thema`,
> **không mang theo RUNS/Approvals/History của THEMA**.
> **Trạng thái hiện hành:** xem [../PROJECT_STATE.yaml](../PROJECT_STATE.yaml); bàn giao: [../HANDOFF.yaml](../HANDOFF.yaml).
> **Cập nhật:** 2026-12-13.

---

## 1. Sơ đồ thư mục chuẩn

```text
Emotional-Agent/
├── AGENTS.md                        ← Hiến pháp vận hành cho mọi AI Agent
├── PROJECT_STATE.yaml               ← Trạng thái duy nhất hiện hành (cycle/ocap/feedback/implementation)
├── HANDOFF.yaml                     ← Bàn giao canonical (FMT-HANDOFF-YAML, không có HANDOFF.md)
│
├── Process/                         ← 26 Process Standard (FMT-PROCESS-YAML)
│   ├── P01-REQ/ … P26-G9/           ← PROCESS_STANDARD.yaml + RUNS/ (run record, bản instantiate)
│
├── Governance/QGP/                  ← Quality Gate Protocol v0.3.1
│   ├── QA_GATE_PROTOCOL.md          ← Core: 9 gate, 16 dimension, verdict/severity, stop conditions
│   ├── DIMENSION_CATALOG.yaml       ← D01–D16
│   ├── GATE_MATRIX.yaml             ← Gate × Dimension
│   ├── CHANGE_CLASS_MATRIX.yaml     ← Change class × depth
│   ├── INPUT_DEPENDENCY_MATRIX.yaml ← Input binding cho 26 process
│   ├── PROFILE_TEMPLATE.yaml        ← Mẫu profile
│   ├── PROFILES/emotional-agent.yaml← Profile T2 của repo này
│   ├── DOMAIN_PACKS/snn-rl-research.md ← Invariant miền SNN-RL
│   └── QA_REPORT_TEMPLATE.md
│
├── Documents/                       ← Artifact SDD (Markdown; YAML cho GATE/APR/IMP/TEST_SPEC)
│   ├── 00_Documents_Map.md          ← File này
│   ├── Requirements/                ← REQ-*.md (P01)
│   ├── ADR/                         ← ADR-*.md (P04) + ADR baseline hiện hữu
│   ├── Risk/                        ← SFMECA-*.md (P07)
│   ├── Specifications/              ← SPEC-*.md (P10)
│   ├── Designs/                     ← DESIGN-*.md
│   ├── CodeDesign/                  ← CODE-DESIGN-*.md (P16)
│   ├── TestDesign/                  ← UT-DESIGN-*.md, IT-DESIGN-*.md (P13)
│   ├── Tests/                       ← TEST_SPEC_*.yaml
│   ├── Tasks/                       ← TASK-*.md (P19)
│   ├── Approvals/                   ← GATE-*.yaml, APR-*.yaml, SDD-PORT-2026-001.yaml
│   ├── Implementations/             ← IMP-*.yaml (P22)
│   ├── Verification/                ← VERIFY-*.md (P25)
│   ├── QA/Reports/                  ← Báo cáo QA độc lập
│   ├── QA/evidence/<CYCLE>/         ← Log, metrics, exit code theo chu kỳ
│   ├── OCAP/                        ← OCAP-*.md (process-local, human clearance)
│   ├── Feedback/                    ← FBK-*.md (feedback lan ngược trước G9)
│   ├── Incidents/                   ← INC-*.md (sau G9) + by-area/
│   └── Templates/                   ← Biểu mẫu canonical 10 file
│
├── Documents/Architecture/          ← Baseline kiến trúc hiện hữu (tham chiếu, không di dời)
├── Documents/RFC/                    ← RFC-007/008 + phân tích SOTA
├── Documents/SNN_Spec/               ← 10 chương đặc tả SNN
├── Documents/SNN_Architecture/       ← Phân tích kiến trúc/theory/failure
├── Documents/reports/                ← Báo cáo hiệu năng/lỗi lịch sử
│
├── specs/                           ← context_schema.yaml, multi_agent_audit.yaml, snn_audit_recipe.yaml
├── src/                             ← Mã nguồn agent/context/orchestrator/dashboard
├── tests/                           ← pytest (unit + integration + regression)
├── workflows/orchestrator_flux.yaml ← Luồng declarative experiment/episode/sleep/social/revolution
├── results/                         ← metrics.jsonl + checkpoints (append-only per run)
├── logs/                            ← audit.log (headless)
└── scripts/ci/                      ← check_sdd_v3_state.sh, check_process_standards.sh
```

---

## 2. Luồng artifact theo 26 process / 9 gate

| Process | Artifact chính | Gate |
|---|---|---|
| P01-REQ | `Documents/Requirements/REQ-*.md` | — |
| P02-REQ-REVIEW | QA report (P02) | — |
| P03-G1 | `Documents/Approvals/GATE-<CYCLE>-G1.yaml` | G1 |
| P04-ADR | `Documents/ADR/ADR-*.md` | — |
| P05-ADR-REVIEW | QA report (P05) | — |
| P06-G2 | `GATE-<CYCLE>-G2.yaml` (định hướng, **chưa code**) | G2 |
| P07-SFMECA | `Documents/Risk/SFMECA-*.md` | — |
| P08-SFMECA-REVIEW | QA report (P08) | — |
| P09-G3 | `GATE-<CYCLE>-G3.yaml` (risk acceptance + ratify ADR) | G3 |
| P10-SPEC | `Documents/Specifications/SPEC-*.md` | — |
| P11-SPEC-REVIEW | QA report (P11) | — |
| P12-G4 | `GATE-<CYCLE>-G4.yaml` | G4 |
| P13-TEST-DESIGN | `Documents/TestDesign/{UT,IT}-DESIGN-*.md` | — |
| P14-TEST-DESIGN-REVIEW | QA report (P14) | — |
| P15-G5 | `GATE-<CYCLE>-G5.yaml` | G5 |
| P16-CODE-DESIGN | `Documents/CodeDesign/CODE-DESIGN-*.md` | — |
| P17-CODE-DESIGN-REVIEW | QA report (P17) | — |
| P18-G6 | `GATE-<CYCLE>-G6.yaml` (chưa cấp quyền code) | G6 |
| P19-TASK-DESIGN | `Documents/Tasks/TASK-*.md` | — |
| P20-TASK-REVIEW | QA report (P20) | — |
| P21-G7 | `Documents/Approvals/APR-*.yaml` | G7 (**cổng duy nhất cấp quyền code**) |
| P22-IMPLEMENT | `Documents/Implementations/IMP-*.yaml` + Candidate SHA | — |
| P23-IMPLEMENT-REVIEW | QA report (P23) trên đúng SHA | — |
| P24-G8 | `GATE-<CYCLE>-G8.yaml` (chốt Candidate SHA) | G8 |
| P25-FINAL-QA | `Documents/Verification/VERIFY-*.md` trên đúng SHA | — |
| P26-G9 | `GATE-<CYCLE>-G9.yaml` (merge/release) | G9 |

---

## 3. Baseline tham chiếu hiện hữu (không di dời)

| Nhóm | Đường dẫn | Vai trò |
|---|---|---|
| Kiến trúc | `Documents/Architecture/NEURAL_BRAIN_ARCHITECTURE.md`, `V3_AGENT_PIPELINE.md`, `architectural_overview.md` | Mô tả luồng agent/context |
| ADR baseline | `Documents/ADR/ADR-001..006*`, `SNN_Failure_Prevention.md` | Quyết định kỹ thuật đã có |
| RFC | `Documents/RFC/RFC-007_Data_Oriented_Sharded_SNN.md`, `RFC-008_Hybrid_Actor_SNN.md` | Định hướng thiết kế |
| Đặc tả SNN | `Documents/SNN_Spec/Chapter_1..10*` | Cơ sở lý thuyết neuron/synapse/learning |
| Phân tích | `Documents/SNN_Architecture/Chapter_01..06*` | Theory, methodology, failure analysis |
| Báo cáo lịch sử | `Documents/reports/*` | Hiệu năng, regression, bug analysis |
| Schema | `specs/context_schema.yaml`, `specs/multi_agent_audit.yaml`, `specs/snn_audit_recipe.yaml` | Hợp đồng context & ngưỡng an toàn SNN |
| Cấu hình | `experiments.json`, `experiments_sanity.json`, `workflows/orchestrator_flux.yaml` | Tham số & luồng chạy |

> Các tài liệu trên là **baseline tham chiếu**; muốn đưa vào chuỗi Gate phải được viện dẫn tường minh
> trong `REQ/ADR/SPEC` tương ứng kèm SHA256 tại thời điểm binding.

---

## 4. Quy ước bắt buộc

1. **Process/** chỉ YAML (`PROCESS_STANDARD.yaml`, `RUNS/RUN-*.yaml`, `RUNS/RUN-*-STANDARD.yaml`); không tạo `.md`.
2. **HANDOFF.yaml** là canonical duy nhất; không tạo `HANDOFF.md`.
3. **Documents/** giữ Markdown cho REQ/ADR/SFMECA/SPEC/DESIGN/CODE-DESIGN/TestDesign/TASK/VERIFY/OCAP/FBK/INC;
   `GATE-*.yaml`, `APR-*.yaml`, `IMP-*.yaml`, `TEST_SPEC_*.yaml` giữ YAML.
4. **Không sửa tại chỗ** baseline đã Gate; thay đổi = revision mới + SHA256 mới + FEEDBACK nếu ảnh hưởng ngược.
5. **Bằng chứng** (log, metrics, exit code) lưu tại `Documents/QA/evidence/<CYCLE>/`; metric thô ở `results/**/metrics.jsonl`.
6. **Không mang lịch sử ngoài repo:** mọi Gate/Run/hash của Emotional-Agent phải tự thân trong repo này.

---

## 5. Điểm vào nhanh

- Cần biết đang ở đâu → `PROJECT_STATE.yaml` (`cycle.current_process`).
- Cần tiếp tục việc gì → `HANDOFF.yaml` (`next_allowed_action`).
- Cần biết luật → `AGENTS.md` (§1 ưu tiên, §7 stop conditions).
- Cần biết chuẩn process hiện tại → `Process/<CURRENT>/PROCESS_STANDARD.yaml` (§1–§13).
- Cần biết chuẩn QA → `Governance/QGP/QA_GATE_PROTOCOL.md` + profile + domain pack.
- Cần biết rủi ro đang mở → `Documents/Incidents/INC-032_EngineEdit_Silent_Rollback.md`.
