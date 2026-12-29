# Phân tích System Dynamics: chuỗi học SNN–RL

Ngày 2026-12-29. Baseline `269597a`, `theus` `b3c7ebf`. Đây là tài liệu phân tích làm đầu vào cho
quyết định, chưa phải artifact SDD. Không sửa mã nguồn.

Nhãn mức chắc chắn: **[Đ]** đã đo bằng thí nghiệm; **[M]** đọc từ mã; **[GT]** giả thuyết chưa kiểm.

## 0. Kết luận chính

1. **Kênh SNN → RL không mang thông tin.** Từ vector trạng thái và cảm xúc không giải mã được vị trí
   hay tường xung quanh (R² ≤ 0), trong khi đối chứng cùng phương pháp đạt 0,93–0,95. Nối lại dây
   đứt không sửa được điều này. [Đ]
2. **Mạng bão hoà.** Vòng kích thích tái hồi đẩy đa số nơ-ron tới trần thời gian trơ, gấp gần 10 lần
   mục tiêu đang hiệu lực. [Đ]
3. **Luật học synapse không phụ thuộc hành vi một cách quan sát được.** Thay TD error bằng nhiễu
   ngẫu nhiên cho ra cùng kiểu sụp mạng. [Đ, 3 seed]
4. **Cấu hình phần lớn không tới được mạng**, nên mọi lần "chỉnh tham số" trước đây qua config có thể
   không có tác dụng. [M, một phần Đ]
5. **Gốc cao nhất:** không có phát biểu kiểm chứng được về việc SNN *phải làm gì* cho agent. [M]
6. REQ r4 nằm chủ yếu ở tầng nối dây và tham số. FR-08 của nó đạt được chỉ bằng nhiễu. **Không nên ký
   G1 trên r4.**

## 1. Thành phần và biến tích luỹ (stock)

| Khối | Stock | Dòng làm đổi | Thời hằng |
|---|---|---|---|
| Môi trường | vị trí, công tắc, cổng | hành động | 1 step |
| Nơ-ron | điện thế | đầu vào, xung tới, rò 0,9 | ~10 step |
| Nơ-ron | **ngưỡng** | 6 nguồn ghi (§3) | liên tục |
| Truyền xung | xung đang đi | bắn, trễ 1 tick | 1 step (1 tick = 1 step) |
| Synapse | trọng số | STDP × dopamine, suy giảm, đồng hoá | bán rã suy giảm ~23 episode |
| Synapse | **số lượng** | GC (xoá khi w ≤ 0,001), mọc mới | mỗi 100 step |
| Synapse | eligibility | đồng phát xung, rò 0,9 và 0,9998 | tới ~5.000 step |
| Đọc ra | firing trace (vector trạng thái) | rò 0,999, cập nhật 2 lần/step | ~500 step, dài hơn 1 episode (300) |
| Đọc ra | `fire_count` (chọn nơ-ron cho cảm xúc) | chỉ tăng, reset ở episode đầu | cả run |
| RL | trọng số mạng Q (Adam, từng mẫu, không replay, không target net) | TD error | 1 step |
| RL | tỉ lệ khám phá | lịch giảm theo episode | episode |
| Quần thể | commitment, ancestor, quarantine | cách mạng, học xã hội | 25–100 episode |

## 2. Quan hệ giữa các thành phần

```mermaid
flowchart LR
  ENV[Môi trường] -->|18 cảm biến| REC[20 nơ-ron nhận]
  ENV -->|18 cảm biến| Q[Mạng Q]
  REC --> NET[Nơ-ron SNN]
  NET -->|xung| SYN[Trọng số và topology]
  SYN -->|dòng vào| NET
  NET -->|vector trạng thái và cảm xúc| Q
  NET -->|novelty| RW[Reward tổng]
  Q -->|hành động| ENV
  ENV -->|reward ngoài| RW
  RW --> TD[TD error]
  TD -->|gradient| Q
  TD -->|dopamine: một số vô hướng cho mọi synapse| SYN
  Q -->|hành động: nhân ngưỡng| THR[Ngưỡng]
  HOM[Homeostasis, PID, restore] --> THR
  THR --> NET
```

Trên mã gốc, các cạnh "vector → Q", "TD → Q" và "dopamine → synapse" đứt (INC-032, INC-033).
Sơ đồ trên là **thiết kế dự định**; các phép đo dưới đây chạy trên bản sao đã nối các cạnh đó.

## 3. Các vòng phản hồi

R = tăng cường (dương), B = cân bằng (âm).

| Vòng | Đường đi | Trạng thái đo được |
|---|---|---|
| **R1** kích thích tái hồi | xung → synapse → điện thế → xung | **Chi phối.** Cắt synapse: 2,3 xung/step; có synapse: 18,7. [Đ] |
| **B1** thời gian trơ | xung → cấm bắn 5 tick | **Phanh duy nhất còn tác dụng.** Trần 0,2; trung vị nơ-ron = 0,2 khi trọng số còn nguyên. [Đ] |
| **B2** homeostasis (local + global) | tỉ lệ bắn → ngưỡng | Không đạt mục tiêu 2% (thực tế ~19%). Chạy 2 lần mỗi step. [Đ] |
| **B3** PID meta-homeostasis | tỉ lệ bắn → ngưỡng | Cùng stock, cùng mục tiêu với B2. Chạy 2 lần mỗi step. [Đ] |
| **B4** restore attention | ngưỡng → baseline | Cùng stock, **mục tiêu khác** (ngưỡng cố định, không phải tỉ lệ bắn). [M] |
| (ngoài vòng) điều biến attention | hành động → nhân ngưỡng | Lực đẩy xuống lớn cỡ tổng cả B2 và B3. [Đ] |
| **B5** độ nhạy đầu vào | tỉ lệ bắn → hệ số khuếch đại (kẹp 0,1–10) | Ở gần đáy kẹp khi tỉ lệ ~19%. [GT, suy từ công thức] |
| **B6** ức chế bên (WTA) | xung → ức chế | Không hoạt động: đọc hàng đợi rỗng. [M, Đ] |
| **R2** Hebb × dopamine | w → xung → eligibility → Δw → w | Eligibility không chọn lọc khi mạng bão hoà; Δw như bước ngẫu nhiên. [Đ/GT] |
| **R3** bẫy hấp thụ | w → 0 → GC xoá → mất đường → ít đồng phát | ~1.000 synapse xuống 18–71 và không hồi phục. Mọc mới không bù kịp. [Đ] |
| **B7** học RL | Q → hành động → reward → TD → Q | Vòng chính sinh hành vi. Chất lượng học **chưa đo**. |
| **R4** SNN ↔ critic | TD → synapse → vector → Q → TD | **Hở về thông tin**: vector gần như hằng số. [Đ] |
| **R5** thưởng tò mò | \|TD\| → reward → target → TD | Yếu: 0,03–0,05 so với reward ngoài ~0,17. [Đ] |
| **R6** commitment | chuỗi thành công → SOLID → được bảo vệ | Không tới STDP. [M] |
| **R7, R8** học xã hội, cách mạng | elite → trọng số người khác | Ghép sai định danh, elite luôn là agent 0. [M, báo cáo P02]; chưa đo trong pipeline. |

## 4. Thí nghiệm cắt vòng

8 episode, 1 agent, config sanity, 3 seed, bản sao đã nối dây (trừ `stock`).
Script `probe_loops.py` và JSON: `Documents/QA/evidence/SDD-2026-001/SYSDYN/`.

| Arm | Cắt gì | Xung/step | Synapse cuối (3 seed) |
|---|---|---|---|
| stock | (mã gốc, chỉ vá `edit`) | 18,7–19,1 | 1065 / 1067 / 1074 |
| wired | không cắt | 4,8–8,7 (do mạng sụp) | 71 / 18 / 35 |
| no_dopamine | TD → synapse | 18,3–18,9 | 1072 / 1088 / 1071 |
| random_dopamine | TD thật → nhiễu cùng cỡ | 6,9–8,8 | 22 / 18 / 34 |
| no_input | cảm biến → SNN | 0,9–2,1 | 239 / 64 / 32 |
| no_recurrence | synapse → điện thế | 2,2–2,3 | 1003 / 1001 / 1001 |

Đọc kết quả:
- **Sụp mạng do cạnh dopamine** (cắt thì không sụp).
- **Không do TD error lệch âm.** Đây là giả thuyết ban đầu của tôi và nó **bị bác bỏ**: tỉ lệ TD âm
  là 0,51–0,53, trung bình xấp xỉ 0.
- **Nội dung của TD error không quan trọng** đối với việc sụp. [GT về cơ chế] mọi synapse đều có
  eligibility lớn (đo được tới 94 ở phép đo trước), cùng nhận một cú đẩy ±, biên 0 là hấp thụ.

**Thông tin trong vector SNN** (ridge, học 70% đầu, đo 30% cuối):

| Nguồn | R² vị trí | R² 8 tường xung quanh | cosine cách 50 step |
|---|---|---|---|
| Đối chứng: chiếu ngẫu nhiên của quan sát | 0,93–0,95 | 0,66–0,68 | — |
| Vector trạng thái SNN | ≤ 0 | ≤ 0 | 0,998–0,999 |
| Vector cảm xúc | ≤ 0 | ≤ 0 | ≥ 0,999 |

R² ≤ 0 ở **mọi** arm, kể cả `no_recurrence` (mạng không bão hoà). Vậy có **hai nguyên nhân độc lập**:
bão hoà, và bản thân bộ đọc ra (tích luỹ cả run, trung bình 500 step) xoá thông tin.

Novelty trung bình theo seed là 0,217 / 0,322 / 0,373, trùng nhau giữa stock, wired,
random_dopamine: nó do prototype khởi tạo ngẫu nhiên quyết định, không do hành vi. [Đ]

## 5. Độ trễ và lệch thang thời gian

- Một tick SNN mỗi step môi trường: xung đi một chặng mỗi step, nên "suy nghĩ" về quan sát hiện tại
  chưa tới nơi khi phải chọn hành động. [M]
- Bộ đọc ra có thời hằng dài hơn episode; eligibility chậm kéo qua nhiều episode. [M]
- Dopamine dùng TD của bước trước. [M]

## 6. Điểm đòn bẩy theo Donella Meadows

Số nhỏ là đòn bẩy cao.

| LP | Loại | Sai lệch mô hình | Can thiệp cần phân tích | Hiệu ứng bậc hai |
|---|---|---|---|---|
| **2** | Paradigm | "Ghép đủ cơ chế sinh học thì cảm xúc và trí thông minh sẽ nổi lên." Không có điều kiện bác bỏ; "chạy exit 0" được coi là hoạt động. | Đổi sang: mỗi cơ chế là một giả thuyết, có phép thử cắt bỏ. | Một số cơ chế có thể phải bỏ. |
| **3** | Mục tiêu | SNN không có mục tiêu riêng; chỉ nhận dopamine của critic. "Emotion" không được định nghĩa bằng chức năng. | Giao một việc cụ thể mà mạng Q không tự làm được. Ứng viên [GT]: **nhớ trạng thái công tắc/cổng**, thứ cảm biến chỉ thấy cục bộ hoặc đúng lúc sự kiện. | Cần môi trường đo được khoảng cách giữa có và không có trí nhớ. |
| **4** | Tự tổ chức | Mọc và xoá synapse không gắn với chức năng; xoá là một chiều. | Chỉ xét sau khi có mục tiêu: tiêu chí sống còn theo đóng góp. | Thêm một vòng R, cần phanh. |
| **5** | Luật | (a) một số vô hướng dạy mọi synapse; (b) nhiều nơi cùng ghi một stock; (c) lỗi bị nuốt; (d) config bị lọc im lặng. | Luật học có chọn lọc (ai góp vào hành động mới được thưởng) hoặc bỏ dopamine, dùng học không giám sát; **một stock một chủ ghi**; fail-fast. | Học không giám sát làm mất câu chuyện "3 yếu tố". |
| **6** | Thông tin | Không đại lượng nào cho biết SNN có mang thông tin, có bão hoà, có ảnh hưởng tới hành động không. Vì vậy mọi lỗi đều im lặng. | Metric cố định: R² giải mã, phân bố tỉ lệ bắn, độ đổi Q khi cắt kênh SNN. **Rẻ nhất, làm trước.** | Không đổi hành vi hệ thống. |
| **7** | Độ khuếch đại vòng R | R1 đẩy mạng tới trần; R3 hấp thụ. | Cân bằng kích thích/ức chế (nơ-ron ức chế hoặc chuẩn hoá trọng số vào); bỏ bẫy w = 0. | Giảm R1 quá mức thì mạng im; hiện đã có "cứu hộ" ngẫu nhiên. |
| **8** | Sức mạnh vòng B | B2, B3, B4 và attention tranh nhau ngưỡng; B6 chết. | Giữ **một** bộ điều khiển tỉ lệ bắn; sửa WTA; attention không ghi vào cùng biến. | Lộ ra mất ổn định mà hiện các bộ che cho nhau. |
| **9** | Độ trễ | §5 | Nhiều tick mỗi step; thời hằng đọc ra ngắn hơn episode. | Tốn thời gian chạy. |
| **10** | Cấu trúc stock–flow | Trạng thái lưu hai bản (object và tensor) đồng bộ một phần: nguồn sinh các dây đứt. Chỉ 20 nơ-ron nhận, mỗi nơ-ron nhận cả vector. | Một nguồn sự thật (tensor); mã hoá đầu vào phân biệt được. | Refactor lớn, chạm checkpoint. |
| **11** | Bộ đệm | Trọng số kẹp [0, 1], ngưỡng kẹp, trần synapse. | Để sau. | |
| **12** | Tham số | Tỉ lệ học, ngưỡng, hệ số; config không tới mạng. | Chỉ tinh chỉnh sau các tầng trên. Riêng việc **config tới được mạng** là luật (LP5), phải sửa sớm. | |

### Tham số thực chạy khác khai báo

`multi_agent_coordinator.py` tạo context mỗi agent chỉ với 7 tham số; phần còn lại dùng mặc định.
Đo lúc chạy sanity: `homeostasis_rate` là 0,005 thay vì 0,00001 (500 lần). Theo mã, ở
`experiments.json` có `target_fire_rate` 0,02 thay vì 0,13, `input_amplification_factor` 5 thay vì
20, các hệ số PID nhỏ hơn 50–100 lần. **Các kết quả thí nghiệm cũ không phản ánh cấu hình đã ghi.**

## 7. Trình tự đề xuất

1. **LP6:** đưa 3 metric thông tin/bão hoà vào pipeline, và cho config tới được mạng.
2. **LP2, LP3:** bạn chốt giả thuyết về việc của SNN, kèm điều kiện bác bỏ.
3. **Thí nghiệm quyết định, trước khi sửa SNN:** mạng Q một mình so với mạng Q cộng một bộ nhớ đơn
   giản, trên tác vụ có trạng thái ẩn. Nếu không có khoảng cách thì tác vụ không cần SNN.
4. **LP5, LP10, LP7, LP8** cho riêng phần mạng phục vụ giả thuyết. Cơ chế không phục vụ thì tắt.
5. **Tiêu chí đạt:** SNN hơn đối chứng (bộ nhớ đơn giản, hoặc vector ngẫu nhiên) qua nhiều seed.

## 8. Giới hạn

8 episode, 3 seed, 1 agent; khám phá còn cao nên quỹ đạo gần ngẫu nhiên. Đo trên bản sao có ba bản vá
(`edit`, nối dây, trace STDP). R² là phép giải mã tuyến tính: không loại trừ thông tin phi tuyến.
Không đo: hiệu quả học của mạng Q, các vòng đa agent, ngủ, commitment trong pipeline.
