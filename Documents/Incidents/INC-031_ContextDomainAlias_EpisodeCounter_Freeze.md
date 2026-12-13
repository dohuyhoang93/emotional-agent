---
id: INC-031
title: Context Domain Aliasing & Partial CAS Sync Masking — Episode Counter Freeze
area: orchestrator
severity: high
introduced_in: v2.0 (Theus V3 Context refactor)
fixed_in: v2.1.0
status: resolved
---

# INC-031: Context Domain Aliasing & Partial CAS Sync Masking — Episode Counter Freeze

## Summary

Trong quá trình chạy simulation đa tập (multi-episode) với `TheusEngine` và `orchestrator_flux.yaml`, biến đếm tập `active_experiment_episode_idx` và các signal liên quan luôn bị kẹt ở giá trị 0 hoặc không cập nhật được giữa các processes. Hậu quả là vòng lặp mô phỏng bị kẹt, hoặc các tiến trình đọc trạng thái (`getattr(ctx.domain, 'active_experiment_episode_idx', 0)`) luôn nhận giá trị mặc định `0`.

## Background

Hệ thống `Emotional-Agent` sử dụng mô hình 3 lớp Context kế thừa từ `Theus`:
- `OrchestratorGlobalContext(BaseGlobalContext)`: Cấu hình tĩnh, tham số CLI (Read-Only).
- `OrchestratorDomainContext(BaseDomainContext)`: Trạng thái tiến trình, bộ đếm tập, metrics (Mutable).
- `OrchestratorSystemContext(BaseSystemContext)`: Wrapper quản lý toàn bộ hệ thống.

Trong Theus Framework, `BaseSystemContext` định nghĩa trường `domain: Optional[BaseDomainContext] = None`. Tuy nhiên, trong code tầng ứng dụng của `emotional-agent`, `OrchestratorSystemContext` được khởi tạo thông qua `domain_ctx=...` thay vì `domain=...`.

## What Went Wrong

Có hai lỗi kết hợp (compound failure) dẫn đến hiện tượng này:

1. **Context Field Naming Discrepancy (Tầng Python)**:
   - `OrchestratorSystemContext` khởi tạo với `domain_ctx=domain_ctx`, để trống trường `domain`.
   - Kết quả: `ctx.domain` luôn bằng `None`. Mọi process đọc qua `ctx.domain.active_experiment_episode_idx` hoặc `getattr(ctx.domain, ...)` đều bị trả về `0` hoặc báo `AttributeError`.

2. **Partial CAS Proxy Enumeration Masking (Tầng Engine / Interop)**:
   - Khi một process thực hiện commit một partial dict chỉ chứa trường con (ví dụ: `{'active_experiment_episode_idx': 1}`), Rust state merge trường này vào key `domain`.
   - Tuy nhiên, phương thức `SupervisorProxy.items()` trên Python wrapper chỉ duyệt các keys đã có từ snapshot ban đầu. Các key mới được merge thông qua partial CAS bị ẩn khi dùng `.items()`, dù chúng vẫn truy xuất được qua direct key lookup (`proxy['key']`).
   - Hàm đồng bộ `_sync_registry_from_core()` trong `TheusEngine` ban đầu sử dụng `SupervisorProxy.items()`, làm mất các trường partial update khi đồng bộ ngược lại vào context.

## Impact

- Vòng lặp episode trong `orchestrator_flux.yaml` không nhận diện được bước tiến của simulation.
- Checkpoint định kỳ và social learning trigger (theo chu kỳ mỗi 25/50/100 episodes) không bao giờ kích hoạt đúng hạn.

## Root Cause

- **Micro (Code)**: Thiếu alias giữa `domain` và `domain_ctx` trên `OrchestratorSystemContext`.
- **Macro (Contract Boundary)**: Giao diện giữa Base SDK (`Theus`) và ứng dụng người dùng (`emotional-agent`) có quy ước đặt tên chưa đồng bộ (`domain` vs `domain_ctx`).

## Resolution

Đã triển khai bản sửa lỗi 2 tầng:

1. **Tại `emotional-agent/src/orchestrator/context.py`**:
   Bổ sung `@property domain` và setter để alias trực tiếp tới `self.domain_ctx`:
   ```python
   @property
   def domain(self) -> Optional[OrchestratorDomainContext]:
       return self.domain_ctx

   @domain.setter
   def domain(self, value: Optional[OrchestratorDomainContext]) -> None:
       self.domain_ctx = value
   ```

2. **Tại `theus/theus/engine.py` (`_sync_registry_from_core`)**:
   Dùng `dict(native_proxy)` để ép kiểu toàn bộ keys từ Rust proxy thay vì chỉ duyệt qua `SupervisorProxy.items()`:
   ```python
   try:
       full_proxy = dict(native_proxy)
   except Exception:
       full_proxy = {k: v for k, v in native_proxy.items()}
   ```

## Lessons Learned

1. Cần có integration smoke-test tối thiểu (chạy 2-3 episodes) trong CI để phát hiện ngay các lỗi mismatch giữa SDK wrapper và Application Context.
2. Với các cấu trúc bọc (wrappers / proxies) qua ranh giới FFI (Rust-Python), cần bảo đảm các magic methods (`__iter__`, `keys()`, `items()`, `__getitem__`) phản ánh nhất quán 100% dữ liệu.

