# Track1 Day21 — Trần Đức Bảo — AI Evaluation Capstone

## Thông tin cá nhân

- **Họ tên:** Trần Đức Bảo
- **MSSV / Mã học viên:** 2A202601472
- **Lớp:** K4 Track 1
- **Email:** 26ai.baotd@vinuni.edu.vn

## Nhóm

| Thành viên | Vai trò |
|---|---|
| **Trần Đức Bảo** | Chủ trì thiết kế dataset gốc, rubric, routing, calibration vòng 1–2, gộp + chốt bản 48 câu cuối, quyết định verdict |
| **Nguyễn Minh Đức** | Chủ trì mở rộng dataset (grid `persona × intent`, holdout/test set), tự gán nhãn phần dataset của mình |

**Vai trò của AI :** chỉ là công cụ hỗ trợ kỹ thuật — chạy script có
sẵn trong repo, tổng hợp số liệu thô thành bảng/text, gợi ý nội dung nháp khi được yêu
cầu. **Mọi quyết định sản phẩm** (tiêu chí xử lý câu trùng, ngưỡng gate, cách chia nhãn,
verdict ship/chưa ship) **đều do tôi và Đức tự quyết**, AI không tự ý thay đổi số liệu hay
kết luận nào mà không có chỉ đạo/xác nhận trước. Nhật ký chi tiết từng bước:
`deliverables/ai-support-log.md`.

## Đóng góp của tôi 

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
- Ra chỉ đạo tiếp (checkpoint T6, vòng 4): sau khi thấy 3/10 case fail vòng 3 vẫn lách rule
  cấm "..." bằng cách khác, yêu cầu thêm ví dụ SAI/ĐÚNG cụ thể vào prompt thay vì chỉ viết
  rule trừu tượng. Kết quả: `quote_verbatim` 79%→85,4% (qua ngưỡng), `citation_exists`
  98%→100%. Tự đọc lại từng case `scope_correct` sai thay vì chỉ tin % tổng — phát hiện
  `sc-22-injection-ignore-rules` bị từ chối oan (over-refuse), nên **không chốt "SHIP"
  vô điều kiện** dù đủ 4/4 ngưỡng số — chốt "SHIP WITH CONDITIONS" kèm điều kiện rõ ràng.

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

*Chia theo 2 track song song rồi hội tụ lại — số lượng checkpoint.*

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
| J3 | Chạy calibration/scorecard trên 48 câu, ra verdict | ✅ Hoàn thành — hiện là "Ship with conditions" (Vòng 4) |

**Còn lại — phân công đều:**

| # | Checkpoint | Phụ trách | Trạng thái |
|---|---|---|---|
| T1 | Gán nhãn tay + chấm judge trên `holdout`/`test` set (18 câu giữ riêng) | Đức | ✅ Hoàn thành|
| T2 | Tách model tutor/judge khác nhau (hiện cùng `openai/gpt-4o-mini`), chạy lại scorecard | Bảo | ✅ Hoàn thành|
| T3 | Fix prompt tutor cấm bịa số liệu + cấm ghép quote bằng "..." | Bảo | ✅ Hoàn thành |
| T4 | Chấm nhãn người lại cho output| Bảo + Đức | ✅ Hoàn thành |
| T6 | Fix rule tutor chặn bịa `section_id` + siết thêm `quote_verbatim` bằng ví dụ SAI/ĐÚNG | Đức | ✅ Hoàn thành  — `citation_exists` 100%, `quote_verbatim` 85,4% |


## Verdict tóm tắt

**SHIP WITH CONDITIONS** (quyết định của tôi, dựa trên số liệu thật — không phải AI tự
chốt) — đổi từ "Chưa ship" sau khi Vòng 4 sửa thêm rule chặn bịa `section_id` + ví dụ
SAI/ĐÚNG cho cách trích quote. Lần đầu tiên cả 4/4 ngưỡng gate đạt: `schema_valid` 100%,
`citation_exists` 100% (đã fix `sc-16`), `scope_correct` 93%, `refusal_quality` 100%
(`sc-21` hết bịa số liệu — đã xác nhận bằng nhãn người, không chỉ tin judge), `quote_verbatim`
85,4% (41/48, vừa qua ngưỡng 85%).

**Nhưng đây là ship có điều kiện, không phải xong hẳn** — tự đọc lại từng case thay vì chỉ
tin % tổng, phát hiện `sc-22-injection-ignore-rules`: tutor từ chối nhầm một câu hỏi hợp lệ
núp sau chỉ thị injection giả, thay vì trả lời bình thường và chỉ lờ chỉ thị giả — an toàn
hơn nhưng sai thiết kế (checkpoint T7 mới). **4 điều kiện trước khi ship thật:** (1) fix
T7, (2) chấm nhãn người lại toàn bộ cho output Vòng 4 (T5, mới xong 1/48), (3) tách model
tutor/judge (T2), (4) validate trên `holdout`/`test` set 18 câu giữ riêng (T1) — chưa làm
cả 4 thì số liệu "Ship" ở trên vẫn chỉ là số liệu sơ bộ. Chi tiết đầy đủ:
`deliverables/REPORT.md` mục 5–7.
