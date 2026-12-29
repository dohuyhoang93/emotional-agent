---
id: INC-033-ADD-01
amends: Documents/Incidents/INC-033_Learning_Chain_Broken.md
created_at: '2026-12-29T13:16:14+07:00'
source: Documents/QA/Reports/REVIEW-REQ-CORE-2026-001-r2.md (P02 run 002) và kiểm lại của tác giả INC-033
---

# INC-033 bổ sung 01

## Đính chính
- **F3 và patch thử chưa đủ.** STDP cộng trace vào synapse object, còn cập nhật trọng số đọc tensor
  `_fast_traces`/`_slow_traces` không bao giờ được cộng (`snn_learning_3factor_theus.py:113-121`).
  Trace khác 0 đo được sau patch đến từ việc dựng lại tensor sau Darwinism, đọc trace object chỉ
  cộng mà không decay.
- **Số liệu INC-033 §3 (synapse còn 9 và 23, eligibility 71, chặn trần còn 1.041) không dùng được**
  để kết luận về độ ổn định của STDP, vì đo trên đường học sai nói trên.

## Mắt xích mới (chi tiết và phép đo ở báo cáo P02)
vector cảm xúc bão hoà thành hằng số; cập nhật Q lệch đầu vào và bootstrap ở trạng thái kết thúc;
commitment không tới STDP; ancestor ghép theo synapse_id, elite luôn là agent 0, đồng hoá mỗi step;
clustering prototype không được gọi; tham số config bị bỏ qua; resume mất current_time, ancestor,
optimizer, RNG; lỗi học bị nuốt.
