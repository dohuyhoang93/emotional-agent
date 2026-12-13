# EVAL-SPEC-XXXX — Evaluation Specification

## 1. Evaluation Objective
- Quality dimension:
- Business target:

## 2. Dataset (Golden Set)
- Dataset path/version: `data/eval/golden_set.jsonl`
- Source and labeling method:
- Inclusion/exclusion rules:
- Update policy:

## 3. Metrics
| Metric | Definition | Target | Rationale |
|---|---|---:|---|
| Precision@K | Tỷ lệ kết quả liên quan trong K kết quả đầu | $\ge 0.7$ | Đảm bảo độ chính xác của kết quả |
| Recall@K | Tỷ lệ tài liệu liên quan được tìm thấy trong K | $\ge 0.8$ | Không bỏ sót tài liệu quan trọng |
| MRR | Mean Reciprocal Rank của kết quả liên quan đầu tiên | $\ge 0.5$ | Tài liệu đúng xuất hiện ở vị trí đầu |
| NDCG@K | Normalized Discounted Cumulative Gain | $\ge 0.7$ | Chất lượng xếp hạng theo vị trí |

## 4. Evaluation Procedure
- Command/configuration:
- Environment:
- Frequency:
- Comparison baseline:

## 5. Reporting
- Report path: `Documents/Eval/Reports/`
- Git SHA:
- Dataset version/hash:
- Known limitations:

## 6. Acceptance Decision
- Result:
- Decision owner:
- Follow-up actions:
