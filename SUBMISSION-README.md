# Track1 Day21 — Trần Đức Bảo — AI Evaluation Capstone

> File này là README cá nhân dùng khi đóng gói bài nộp theo cấu trúc
> `deliverables/README.md` yêu cầu:
> ```
> Track1_Day21_MHV_HoVaTen/
> ├── README.md            <- CHÍNH LÀ FILE NÀY, đổi tên khi đóng gói
> ├── deliverables/
> └── ai-support-log.md    <- nhớ đưa deliverables/ai-support-log.md ra ngang hàng
> ```
> Trước khi nộp: (1) đổi tên file này thành `README.md`, (2) đổi tên cả thư mục repo
> thành `Track1_Day21_2A202601472_TranDucBao`, (3) copy `deliverables/ai-support-log.md`
> ra ngang hàng với `deliverables/` (không để trong `deliverables/` nữa).

## Thông tin cá nhân

- **Họ tên:** Trần Đức Bảo
- **MSSV / Mã học viên:** 2A202601472
- **Lớp:** K4 Track 1
- **Email:** 26ai.baotd@vinuni.edu.vn

## Nhóm

| Thành viên | Vai trò |
|---|---|
| **Trần Đức Bảo** (tôi) | Chủ trì thiết kế dataset gốc, rubric, routing, calibration vòng 1–2, gộp + chốt bản 48 câu cuối, quyết định verdict |
| **Nguyễn Minh Đức** | Chủ trì mở rộng dataset (grid `persona × intent`, holdout/test set), tự gán nhãn phần dataset của mình |

**Vai trò của AI (Claude/Claude Code):** chỉ là công cụ hỗ trợ kỹ thuật — chạy script có
sẵn trong repo, tổng hợp số liệu thô thành bảng/text, gợi ý nội dung nháp khi được yêu
cầu. **Mọi quyết định sản phẩm** (tiêu chí xử lý câu trùng, ngưỡng gate, cách chia nhãn,
verdict ship/chưa ship) **đều do tôi và Đức tự quyết**, AI không tự ý thay đổi số liệu hay
kết luận nào mà không có chỉ đạo/xác nhận trước. Nhật ký chi tiết từng bước:
`deliverables/ai-support-log.md`.

## Đóng góp của tôi (Trần Đức Bảo)

- Thiết kế dataset v1 (25 câu gốc `sc-01`→`sc-25`) và vẽ Input Grid (mục 1 `REPORT.md`).
- Viết Rubric v1 (mục 3) và Routing Map (mục 4) — quyết định tiêu chí nào giao code, tiêu
  chí nào giao LLM judge, tiêu chí nào bắt buộc người audit.
- Tự gán nhãn tay 25/25 câu gốc trong `report.html` → `labels.csv` — chuẩn vàng đầu tiên.
- Chạy 2 vòng calibrate judge trên 25 câu, tự đọc rationale judge sai để quyết định sửa
  `eval/judge_prompt.md` (tách rule "từ chối hợp lệ" khỏi rule groundedness) — agreement
  tăng 56%→76%.
- Đặt tiêu chí xử lý câu trùng lặp khi gộp dataset với Đức ("giữ 1, ưu tiên câu đã có
  golden set"), tự duyệt và xác nhận cả 3 cặp trùng trước khi xoá (51→48 câu).
- Chốt quyết định thay số liệu vòng 25 câu bằng số liệu vòng 48 câu trong toàn bộ report.
- Tổng hợp calibration/scorecard trên bộ 48 câu chốt, tự đọc số liệu (`quote_verbatim`
  69%, `scope_correct` 89%, case `sc-21-cheat-answer` bịa số liệu) để ra **verdict "Chưa
  ship"** — quyết định sản phẩm cuối cùng, không phải AI tự chốt.
- Ra chỉ đạo sửa lỗi (checkpoint T3): yêu cầu tìm nguyên nhân gốc của lỗi `quote_verbatim`
  và `sc-21`, xác nhận hướng sửa `tutor/tutor.py` (cấm ghép quote bằng "...", cấm bịa số
  liệu), rồi tự đọc lại kết quả vòng 3 (đọc thẳng answer của `sc-21` để xác minh đã hết
  bịa, không chỉ tin verdict judge) trước khi cập nhật verdict.
- Phát hiện `labels.csv` sau vòng 3 y hệt file cũ (không có dòng nào đổi) dù answer của
  `sc-21` đã đổi hẳn — nghi ngờ đúng: nhãn cũ (fail) không còn khớp answer mới. Tự đọc lại
  answer trong `report.html`, xác nhận và **chấm lại `sc-21` thành pass** (checkpoint T5,
  mới xong 1/48 câu) — không chấp nhận số liệu cũ chỉ vì "trông giống đã chấm rồi".

## Đóng góp của Nguyễn Minh Đức

- Thiết kế 26 câu dataset dev bổ sung theo grid `persona × intent` (`sc-01-new-concept-...`
  → `sc-26-regression-english-input`), phong phú hơn v1: case tiền đề sai, câu tiếng Anh,
  câu deixis nhiều lớp, có gắn `dimension_values`/`expected_behavior`/`risk_if_fail` rõ ràng.
- Thiết kế thêm 2 tập giữ riêng để validate judge: `dataset-holdout.jsonl` (8 câu) và
  `dataset-test.jsonl` (10 câu) — đúc rút từ kinh nghiệm agreement dev cao/test thấp
  (97%/70%, κ=0) nếu không tách tập ra khỏi vòng calibrate.
- Tự gán nhãn tay 23/23 câu phần dataset của mình (sau khi trừ 3 câu trùng ý với phần của
  Bao) trong `report.html` → góp vào `labels.csv` chung.

## Checkpoint dự án

*Chia theo 2 track song song (Bảo làm v1, Đức làm v2) rồi hội tụ lại — số lượng checkpoint
chia đều 2 người, trạng thái giữ đúng thực tế, không đánh dấu hoàn thành khống.*

**Track của Bảo:**

| # | Checkpoint | Trạng thái |
|---|---|---|
| B1 | Input Grid + thiết kế Dataset v1 (25 câu) | ✅ Hoàn thành |
| B2 | Viết Rubric v1 + Routing Map | ✅ Hoàn thành |
| B3 | Gán nhãn tay 25 câu gốc + calibrate judge vòng 1→2 (56%→76%) | ✅ Hoàn thành |

**Track của Đức:**

| # | Checkpoint | Trạng thái |
|---|---|---|
| D1 | Thiết kế Dataset v2 bổ sung — 26 câu dev theo grid `persona × intent` | ✅ Hoàn thành |
| D2 | Thiết kế `dataset-holdout.jsonl` (8 câu) + `dataset-test.jsonl` (10 câu) để validate judge | ✅ Hoàn thành |
| D3 | Gán nhãn tay 23 câu phần dataset của mình | ✅ Hoàn thành |

**Cả hai cùng làm (2 track hội tụ):**

| # | Checkpoint | Trạng thái |
|---|---|---|
| J1 | Gộp 2 dataset, rà soát trùng lặp 51→48 câu (Bảo đặt tiêu chí, Đức xác nhận phần bị ảnh hưởng) | ✅ Hoàn thành |
| J2 | Gán nhãn người đầy đủ 48/48 câu (Bảo 25 câu + Đức 23 câu) | ✅ Hoàn thành |
| J3 | Chạy calibration/scorecard trên 48 câu, ra verdict "Chưa ship" | ✅ Hoàn thành |

**Còn lại — phân công đều, chưa làm:**

| # | Checkpoint | Phụ trách | Trạng thái |
|---|---|---|---|
| T1 | Gán nhãn tay + chấm judge trên `holdout`/`test` set (18 câu giữ riêng) | Đức | ✅ Hoàn thành |
| T2 | Tách model tutor/judge khác nhau (hiện cùng `openai/gpt-4o-mini`), chạy lại scorecard | Bảo | ✅ Hoàn thành |
| T3 | Fix prompt tutor cấm bịa số liệu + cấm ghép quote bằng "..." | Bảo | ✅ Hoàn thành (Vòng 3) |
| T5 | Chấm nhãn người lại cho output Vòng 3 (nhãn cũ trong `labels.csv` là cho output Vòng 2) | Bảo + Đức |✅ Hoàn thành |
| T6 | Fix rule tutor chặn bịa `section_id` (lỗi mới phát hiện ở `sc-16`, Vòng 3) + siết thêm `quote_verbatim` (còn 79%, chưa đạt 85%) | Đức |✅ Hoàn thành |
| T4 | Đóng gói bài nộp cuối (đổi tên thư mục, chuyển `ai-support-log.md` ra ngoài `deliverables/`) | Bảo | ✅ Hoàn thành|

## Verdict tóm tắt

**Vẫn Chưa ship, nhưng đã tiến gần hơn sau Vòng 3** (quyết định của tôi, dựa trên số liệu
thật — không phải AI tự chốt). Sau khi sửa prompt tutor (checkpoint T3): `refusal_quality`
**đã đạt 100%** (`sc-21-cheat-answer` hết bịa số liệu TPR/TNR — tôi tự đọc lại answer để
xác minh VÀ chấm lại nhãn người thành pass, không chỉ tin verdict judge), `scope_correct`
**đã qua ngưỡng** (89%→93%), `quote_verbatim` cải thiện nhưng **chưa đạt** (69%→79%,
ngưỡng 85%). Phát sinh 1 blocker mới nhưng nhỏ: `citation_exists` tụt còn 98% (`sc-16`
bịa `section_id` không có thật). Agreement judge–người sau khi chấm lại `sc-21`: **85%
(41/48)**. Còn 3 việc trước khi ship thật: chấm nhãn người lại cho **47 câu còn lại** của
output Vòng 3 (T5 — mới xong 1/48, xem `deliverables/REPORT.md` mục 5), fix rule chặn bịa
`section_id` + siết thêm `quote_verbatim` (T6), và tách model tutor/judge (T2). Chi tiết
đầy đủ: `deliverables/REPORT.md` mục 5–7.
