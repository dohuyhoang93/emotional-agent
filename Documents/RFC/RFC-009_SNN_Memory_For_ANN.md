# RFC-009: SNN theo ABM làm bộ nhớ ngữ nghĩa cho ANN

| | |
|---|---|
| Trạng thái | **Draft**, đang thảo luận |
| Ngày | 2026-12-29 |
| Tác giả | Đỗ Huy Hoàng (hướng đi, quyết định), Claude Code (phân tích, ghi lại) |
| Thay cho | Hướng "khôi phục hệ cũ" của SDD-2026-001 (chưa đóng chính thức) |
| Liên quan | `Documents/Architecture/SYSTEM_DYNAMICS_ANALYSIS_2026-12-29.md`, RFC-007, RFC-008 |

RFC này ghi lại thảo luận, không phải baseline SDD và không cấp quyền viết mã.

## 1. Vì sao đổi hướng

Hệ hiện tại dùng SNN làm lớp đệm, lọc đầu vào cho ANN. Phân tích system dynamics trên bản sao đã
nối các dây đứt cho thấy (8 episode, 3 seed, 1 agent):

- Vector SNN gửi sang ANN không giải mã được vị trí hay tường (R² ≤ 0; đối chứng 0,93–0,95).
- Mạng bão hoà ở trần thời gian trơ khi trọng số còn nguyên; bật dopamine toàn cục thì sụp từ
  khoảng 1.000 synapse xuống 18–71. Thay TD error bằng nhiễu vẫn sụp như vậy.
- Nhiều tham số trong config không tới được mạng.
- Không có phát biểu nào về việc SNN phải làm gì, và không có phép đo để biết nó đang làm gì.

Chủ dự án kết luận thêm: trải phẳng SNN thành phép toán mảng theo ECS để lấy hiệu năng đã làm mất
phản ứng theo thời gian và độ trễ, và khiến điều biến khó thêm vào. Ý kiến bổ sung của Claude: phần
mất chủ yếu do một tick SNN mỗi bước môi trường và trạng thái lưu hai bản; tính toán mảng tự nó
vẫn biểu diễn được độ trễ.

## 2. Điều chủ dự án đã quyết

| # | Quyết định |
|---|---|
| D1 | Mục đích hệ lai: **giảm hoặc loại bỏ quên thảm khốc** khi ANN học thêm; giảm thời gian học |
| D2 | SNN là **bộ nhớ ngắn hạn và dài hạn**, cung cấp thông tin cho ANN học và suy luận; ANN là một kênh vào tác động ngược lại cấu trúc SNN |
| D3 | SNN triển khai theo **Agent-Based Model**, mỗi nơ-ron kiểm tra được trạng thái và lịch sử |
| D4 | Tách ANN, SNN và kênh giao tiếp; mỗi phần kiểm thử riêng |
| D5 | Đầu ra SNN phụ thuộc **độ trễ và cấu trúc mạng**; nhiều lớp; cuối cùng là **tập khái niệm trừu tượng liên quan nhau**, có đa hình ngữ nghĩa trên cùng tập cấu trúc |
| D6 | Miền thử đầu tiên là **ngôn ngữ** (tiếng Việt) |
| D7 | Lớp đầu phải biểu diễn được từ vựng; các lớp sau là liên kết trừu tượng |
| D8 | **Bỏ Theus** khỏi dự án; xem xét Go và Rust cho SNN |
| D9 | Nới luật repo cho phát triển thử nghiệm; production và refactor mới cần chặt |
| D10 | Bài thử mê cung không còn phù hợp làm thước đo chính |

D9 đã được nêu nhưng **bản luật cụ thể chưa được duyệt**, `AGENTS.md` chưa sửa.

## 3. Giả thuyết trung tâm

ANN có SNN làm bộ nhớ quên ít hơn và học lại nhanh hơn so với ANN không có, và so với các bộ nhớ
đơn giản (bộ đệm phát lại, kNN). **Không hơn các bộ nhớ đơn giản ở mặt nào thì giả thuyết chưa đứng.**

SNN đưa thêm đầu vào **không tự ngăn** ANN quên; phải có cơ chế cụ thể:

| Cơ chế | SNN làm gì |
|---|---|
| Truy hồi | nhận gợi ý, trả điều đã gặp và độ tin cậy |
| Phát lại | sinh lại trải nghiệm cũ để ANN học xen |
| Cổng ngữ cảnh | báo tình huống, chọn phần ANN được dùng và sửa |

Đề xuất (chưa chốt): truy hồi trước, rồi phát lại.

## 4. Khái niệm, biểu diễn thành thứ đo được

Gần với polychronization (Izhikevich 2006), assembly calculus, Spaun. Ba tên này nêu từ kiến thức
nền, chưa tra lại.

- **Khái niệm:** nhóm nơ-ron cùng độ lệch thời gian giữa các xung.
- **Đa hình:** cùng tập nơ-ron, thời điểm khác thì nghĩa khác.
- **Liên quan:** có thành viên chung, hoặc nhóm này kích hoạt nhóm kia.
- **Trừu tượng:** đo bằng việc đếm tần suất không làm được: dùng đúng từ trong tổ hợp chưa gặp;
  học từ mới qua một định nghĩa; suy theo loại.
- **Đầu ra cho ANN:** vector thưa (nhóm nào bật, mạnh bao nhiêu, lúc nào), hoặc nội dung nhớ lại
  kèm độ tin cậy. Mã phải ổn định theo thời gian để ANN đọc được.

### Phân lớp đề xuất

| Lớp | Biểu diễn | Cơ chế |
|---|---|---|
| 1 | âm tiết | nhóm nơ-ron cố định |
| 2 | từ | thứ tự và độ trễ giữa âm tiết |
| 3+ | liên kết, khái niệm | nhóm hình thành qua học cục bộ |

### Giả thuyết con

| | Giả thuyết | Bác bỏ khi |
|---|---|---|
| H1 | Cùng nơ-ron, khác thứ tự cho nhóm khác | bỏ độ trễ mà kết quả không đổi |
| H2 | Nhóm tự hình thành từ luật cục bộ | không hơn mạng nối ngẫu nhiên |
| H3 | Nhóm ổn định khi học thêm | cùng đầu vào, về sau ra mã khác |
| H4 | Đầu vào liên quan cho nhóm liên quan | chồng lấn không hơn ngẫu nhiên |
| H5 | Lớp trên tạo khái niệm chung | không nhận ra ví dụ mới cùng loại |

H2 và H3 kéo ngược nhau: đó là quên thảm khốc bên trong SNN.

## 5. Kiến trúc đề xuất

```text
ANN → SNN:  write(trải nghiệm, độ ngạc nhiên)
ANN → SNN:  query(gợi ý) → (nội dung, độ tin cậy)
SNN → ANN:  replay(n) → trải nghiệm để ôn
```

- Nơ-ron là agent, sở hữu synapse đi vào; mỗi trạng thái một chủ ghi.
- Xung là sự kiện có thời điểm đến; hàng đợi theo thời gian.
- Điều biến là luật cắm thêm, bật tắt từng cái, mỗi cái có unit test và phép cắt bỏ.
- Cùng seed chạy lại y hệt. Ghi log theo nơ-ron được chọn, không ghi mọi xung.

## 6. Bài thử

Ngôn ngữ nhỏ tự dựng, có từ đa nghĩa biết trước đáp án ("đá": hòn đá, đá bóng, trà đá).

1. Sau nhiều câu, ba nghĩa có tách thành ba nhóm không cần nhãn?
2. Học thêm nghĩa mới, nghĩa cũ còn không?
3. Tắt độ trễ, phân nghĩa có hỏng không?
4. Học từ mới qua **một** định nghĩa chỉ dùng từ đã biết ("sút là đá bóng mạnh").
5. Trả lời câu hỏi bằng cách chọn đáp án ("con mèo ở đâu", "mèo có biết thở không").

Quy mô theo nấc: khoảng 100, rồi 300, 1.000, 3.000 từ. Mỗi nấc đo đường cong dung lượng. Đối chứng:
n-gram, mạng hồi quy nhỏ, kNN, và mạng tắt luật học.

Giới hạn: SNN chỉ thấy chữ không có grounding; định nghĩa từ điển chỉ có ích sau khi đã có vốn từ nền.

## 7. Công trình liên quan (khảo sát sơ bộ, chưa đầy đủ)

| Công trình | SNN hoặc bộ nhớ làm gì | Mức đã đọc |
|---|---|---|
| CH-HNN, Nature Comms 2025 (https://d-nb.info/1363476998/34) | SNN là người học, đầu ra là nhãn lớp; ANN phát mặt nạ chọn nơ-ron; surrogate gradient | vài đoạn |
| Hopfield hiện đại + VAE (https://arxiv.org/html/2507.11393v1) | không phải SNN; lưu khoảng 600 vector 48 chiều, phát lại thành ảnh MNIST | subagent đọc bản HTML |
| SNN cổng ngữ cảnh (https://arxiv.org/pdf/2406.01883) | SNN phân loại | chỉ tóm tắt tìm kiếm |
| Kumaran, Hassabis, McClelland 2016 | lý thuyết hai hệ học bổ sung | chỉ tiêu đề và kiến thức nền |
| Willshaw | bộ nhớ liên kết nhị phân | kiến thức nền |

Qua vài lượt tìm **chưa thấy** công trình dùng SNN làm bộ nhớ truy vấn và phát lại cho ANN đang học.
Chưa đủ để nói là mới.

## 8. Quy mô và hiệu năng

Máy đo: Intel Core Ultra 5 235U, 6 lõi và 7,8 GB cấp cho WSL2, không GPU NVIDIA.

Nhân truyền xung, 20.000 nơ-ron, 20 triệu synapse, một lõi, chưa có học dẻo:

| Cài đặt | Triệu sự kiện/s |
|---|---|
| Đối tượng Python (2.000 nơ-ron, K=200) | 4,4 (133 byte/synapse) |
| C | 27–28 |
| Rust | 30–31 |
| Go | 25–28 |

Mã đo: `Documents/QA/evidence/RFC-SNN/`. Giả định cho 3.000 từ (chưa kiểm): 20.000 nơ-ron × 1.000
synapse, khoảng 10¹² sự kiện cho 25.000 câu; Python nhiều ngày, lõi biên dịch khoảng 10 giờ.
Colab T4 chỉ có ích nếu viết dạng mảng cho GPU (chưa đo).

Từ vựng: từ điển Hoàng Phê bản 2007 có 45.757 mục; số âm tiết khoảng 6.000–7.000 (theo trí nhớ,
chưa kiểm). Trẻ nói tiếng Anh nói được 200–300 từ lúc 2 tuổi, khoảng 1.000 từ lúc 3 tuổi.

### Rust hay Go

Tốc độ ngang nhau. Claude nghiêng về **Rust** (ép được một chủ ghi, `trait` cho điều biến, PyO3 nối
PyTorch). Go nhanh viết và sửa hơn. krABMaga (ABM cho Rust) không được khuyên cho SNN theo sự kiện
(đánh giá từ kiến thức nền). **Chưa chốt.**

## 9. Câu hỏi mở

| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Rust hay Go? | Rust |
| Q2 | Mục tiêu: đóng góp nghiên cứu mới, hay hệ của riêng mình để hiểu và dùng? | khảo sát kỹ trước |
| Q3 | Cơ chế đầu tiên giúp ANN? | truy hồi, rồi phát lại |
| Q4 | Bộ nhớ giữ nguyên văn hay dạng nén? | dạng nén |
| Q5 | Vai trò của chữ "là" trong định nghĩa: tự học hay cài sẵn? | ghi thành giả thuyết riêng |
| Q6 | Duyệt làn thử nghiệm `lab/` và bỏ quy tắc Theus cho làn đó? | xem §10 |
| Q7 | Ghi SDD-2026-001 là tạm dừng? | có |

## 10. Đề xuất nới luật (chờ duyệt)

Trong `lab/`: không process, Gate, APR, hồ sơ run, bộ đếm. Vẫn bắt buộc: phép cắt bỏ và đối chứng
đơn giản cho mỗi cơ chế; mỗi con số kèm lệnh, config, seed và xác nhận config tới được mô hình; không
nuốt lỗi; ghi điều kiện bác bỏ trước khi chạy; commit/push chỉ khi được yêu cầu. Mã từ `lab/` sang
production mới đi SDD đầy đủ.

Theus: không gỡ khỏi mã cũ (59/97 file `src/` có nhắc tới); giữ làm tư liệu, SNN mới ở thư mục riêng.

## 11. Tiếp tục trên máy Ubuntu khác

**Cần có trên git trước khi chuyển máy.** Lúc viết RFC, toàn bộ tài liệu của phiên này chưa commit.
Bộ nhớ của Claude Code (`~/.claude/`) không đi theo git.

Đầu phiên mới, đọc: RFC này, rồi `SYSTEM_DYNAMICS_ANALYSIS_2026-12-29.md`.

Cài đặt cho hướng mới: `rustc`/`cargo` (đã đo với 1.99.1) hoặc `go` (1.26.8), `gcc`.

Chạy lại bài đo, từ `Documents/QA/evidence/RFC-SNN/`:

```bash
gcc -O3 -march=native bench.c -o /tmp/k_c -lm && /tmp/k_c
rustc -C opt-level=3 -C target-cpu=native k.rs -o /tmp/k_rs && /tmp/k_rs
go build -o /tmp/k_go k.go && /tmp/k_go
python3 bench_obj.py
```

Hệ cũ (chỉ khi cần chạy lại): cần repo `theus` tại commit `b3c7ebf` và `PYTHONPATH` trỏ vào nó; đường
dẫn `/home/hoang/Demo/...` trong `requirements.txt` đã cũ.

## 12. Trạng thái các việc dở

- SDD-2026-001: FBK-SDD-2026-001-001 active; REQ r4 qua P02 có điều kiện, **không nên ký G1**; run
  P01-005 có lỗi thứ tự instantiate chưa được kết luận.
- INC-032 và INC-033 (hệ cũ) chưa sửa. Mã nguồn không thay đổi trong phiên này.

## 13. Bước tiếp theo đề xuất

1. Chốt Q1, Q6, Q7.
2. Khảo sát công trình liên quan đầy đủ hơn (Q2).
3. Viết điều kiện bác bỏ và ngưỡng cho bài thử §6.
4. Dựng khung `lab/snn/` với test mạng nhỏ tính tay được (H1).
