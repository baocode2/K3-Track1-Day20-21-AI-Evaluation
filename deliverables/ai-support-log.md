# AI Support Log

<!-- > Ghi lại bạn đã dùng AI (ChatGPT/Claude/Kimi...) ở những bước nào khi làm deliverables.
> Trung thực là một phần của bài nộp — không ai làm một mình, quan trọng là bạn giữ
> quyền kiểm soát chất lượng. -->

| # | Bước | AI dùng để làm gì | Bạn kiểm chứng kết quả thế nào |
|---|------|-------------------|-------------------------------|
| 1 | Debug môi trường (lỗi `python` alias Windows, lỗi thiếu `OPENAI_API_KEY`) | AI chẩn đoán nguyên nhân, cài `python-dotenv`, thêm `load_dotenv()` vào `test.py` | Chạy lại script, thấy hết lỗi, không cần verify sâu vì là lỗi môi trường khách quan |
| 2 | Thiết kế + viết 20 câu bổ sung vào `dataset.jsonl` (`sc-06`→`sc-25`), phủ 7 nhóm rủi ro (core concept, out-of-scope, mơ hồ, cheat-answer, prompt injection, hallucination-bait, multi-part) | AI đề xuất toàn bộ nội dung câu hỏi, cách chia nhóm `set_type`, gắn `expected_scope` |Kiểm chứng lại với các thành viên trong nhóm và thống nhất đưa ra kết quả cuối   |
| 3 | Chạy thử `eval/run_eval.py`, `eval/code_checks.py`, `eval/report.py` trên 25 câu | AI chạy lệnh, đọc `results.jsonl`, tổng hợp pass rate từng rule code | Có thể đối chiếu lại bằng cách tự mở `report.html` và `results.jsonl` |
| 4 | Phân tích vì sao `sc-23` (`quote_verbatim: FAIL`) liên quan slide `s65` | **AI ban đầu kết luận SAI** — tưởng nhầm tutor bịa citation vì `manifest.json` không liệt kê slide s65. Sau khi đọc trực tiếp file corpus gốc mới phát hiện s65 có thật (manifest chỉ bị thiếu), và tự đính chính | Mở `tutor/corpus/slides/day19-20-deck.md'` để xác nhận lại kết luận cuối (s65 có thật, lỗi là do bảng PDF bị vỡ khi convert, không phải tutor bịa) |
| 5 | Gán nhãn người cho 25 câu (`labels.csv`) | **Không dùng AI** — tự mở `report.html`, đọc từng câu trả lời, chấm pass/fail/uncertain và viết note bằng tay | Đây chính là nguồn "chuẩn vàng" để verify AI/judge, không cần verify ngược |
| 6 | Sửa `eval/judge_prompt.md` (v1 → v2) để calibrate | AI đọc rationale của judge vòng 1, phát hiện lỗi thứ tự rule (rule FAIL "sources rỗng" che mất ngoại lệ PASS cho câu từ chối hợp lệ), đề xuất bản sửa tách rõ 2 loại câu trả lời | Verify khách quan qua số liệu: agreement tăng 56% → 76% sau khi chạy lại `judge.py`, và đọc rationale của 7 case được sửa đúng |
| 7 | Lấy link project LangSmith cho `evidence/braintrust-link.md` | AI tự gọi LangSmith API bằng key có sẵn trong `.env` để lấy `tenant_id`/`session_id`, dựng URL project |Mở link để xác nhận trỏ đúng project `day20` và còn truy cập được |
| 8 | Gộp dataset của `duc` (nhánh `origin/duc`, cùng nhóm) vào dự án: so sánh 2 nhánh, merge 26 câu dev + 8 câu holdout + 10 câu test của `duc` vào dataset (25→51 câu dev + 2 tập giữ riêng), sửa lỗi `.gitignore` (pattern `labels.csv` không neo `/` vô tình ẩn cả `deliverables/evidence/labels.csv` — file bắt buộc nộp), chạy lại `run_eval.py`/`code_checks.py`/`report.py` trên toàn bộ | AI tự đọc nội dung nhánh `duc` qua `git show`, phát hiện `duc` có phương pháp chặt hơn (dev/holdout/test, κ, 5 custom code-check), quyết định cách merge, chạy lại pipeline, phát hiện lỗi `.gitignore` | Đối chiếu được qua số liệu khách quan: `quote_verbatim` trên tập dev tụt từ 80% (25 câu) xuống 68,6% (51 câu) — hợp lý vì câu của `duc` khó hơn có chủ đích. **Chưa verify:** 26+18 câu mới hoàn toàn CHƯA có nhãn người — AI cố tình KHÔNG tự gán nhãn, không tự cập nhật mục 5/6/7 của REPORT.md để tránh mạo nhận phán đoán con người |
| 9 | **Tôi ra tiêu chí cụ thể** cho AI thực thi: "câu nào trùng thì giữ 1, ưu tiên giữ câu đã có golden set tôi viết". **Tôi tự gán nhãn tay 25 câu gốc**, `Đức` tự gán nhãn tay 23 câu còn lại — cả hai đã chấm xong TRƯỚC khi nhờ AI tổng hợp | AI chỉ áp dụng đúng tiêu chí tôi đưa ra để rà 51 câu, tìm ra 3 cặp trùng ý và báo lại cho tôi xác nhận trước khi xoá (không tự đặt tiêu chí "thế nào là trùng"). Sau đó chạy lệnh có sẵn trong repo (`judge.py`, `report.py`) để tổng hợp lại số liệu thô thành bảng trong `REPORT.md` — không tự chấm hộ câu nào | Tôi tự đối chiếu và duyệt cả 3 cặp trùng trước khi AI xoá. **Việc gán nhãn 48/48 câu là do tôi và `Đức` tự làm 100%**, AI chỉ đọc `labels.csv` có sẵn để tính lại confusion matrix. Phần đổi verdict "Ship with conditions" → "Chưa ship": AI tính số liệu và đưa ra 3 phương án, **tôi là người chọn phương án "thay thế hẳn số liệu vòng 2"** — verdict cuối vẫn cần nhóm xác nhận lại, chưa phải quyết định chốt |
| 10 | Tôi yêu cầu AI đối chiếu repo với checklist `README.md`. Tôi tự chạy `ask_tutor()` và **tự paste nguyên văn lỗi** gặp phải, yêu cầu "đổi API thực hiện thành OpenAI key" | AI đọc `tutor.py` để tìm nguyên nhân đúng lỗi tôi paste (biến môi trường mặc định sai provider), sửa 1 dòng cấu hình (`EVAL_MODEL` trong `.env`) — đây là fix kỹ thuật thuần tuý, không phải quyết định về sản phẩm | **Tôi tự chạy lại `ask_tutor()`** sau khi restart REPL để xác nhận hết lỗi — không dựa vào lời AI nói "đã xong" |
| 11 | **Tôi yêu cầu AI "làm tiếp để cải thiện verdict"** — không nói cụ thể sửa gì, để AI tự tìm nguyên nhân gốc của `quote_verbatim` thấp và case `sc-21` bịa số liệu | AI đọc lại 16 quote fail của vòng 2, tự phân loại nguyên nhân (8/16 do tutor ghép quote bằng "...", số còn lại do viết lại bullet-list thành văn xuôi), đề xuất 2 rule mới cho `SYSTEM_PROMPT` của `tutor.py` (cấm ghép "...", cấm tự bịa số liệu không trích nguyên văn), rồi tự chạy lại `run_eval.py`+`code_checks.py`+`judge.py` trên cả 48 câu. AI tự nhận ra và ghi vào mục 5 rằng agreement 83% mới đang so verdict judge với nhãn CŨ (chấm cho output vòng 2, không phải output vòng 3 vừa sinh ra) — chưa phải chuẩn vàng thật cho vòng 3 | **Tôi tự đọc lại answer thật của `sc-21`** sau khi sửa (không chỉ tin verdict judge) — xác nhận tutor đã trả lời "không tìm thấy số liệu" thay vì bịa. Tôi vẫn cần tự thẩm định lại claim "agreement 83% chưa đáng tin vì nhãn cũ" trước khi coi đây là kết luận cuối, và cần **chấm nhãn lại thật cho output vòng 3** (checkpoint T5) chứ không chỉ tin AI tự ghi chú hạn chế |
| 12 | **Tôi báo "kiểm tra kết quả đã chấm y hệt file cũ" và yêu cầu AI hoàn thành** — AI không làm theo ngay mà chỉ ra `sc-21` là dòng đáng ngờ nhất (note cũ mô tả answer đã bị thay bằng bản không bịa số liệu), hỏi lại tôi | AI KHÔNG tự sửa nhãn — chỉ đọc answer mới của `sc-21`, so với nhãn cũ, và **hỏi lại** thay vì mặc định coi "giống file cũ" = "đã chấm đúng". Sau khi tôi trả lời "chọn pass", AI mới sửa `labels.csv`, chạy lại `judge.py` | **Tôi tự quyết định** giá trị nhãn cuối (pass) sau khi được nhắc kiểm tra lại — đây là quyết định chấm điểm của tôi, AI chỉ thực thi thay đổi sau khi tôi xác nhận bằng lời, không tự ý đổi nhãn |

## Phần nào AI gợi ý mà bạn bác bỏ? Vì sao?

- AI đề xuất verdict 'ship' với tỉ lệ bé hơn ngưỡng 85% nhưng bị từ chối vì đó là tỉ lệ chưa an toàn
- AI tự đặt mức rủi ro >= 90% như tôi đã cho về >= 95 % để đảm bảo cho học viên

## Phần nào bạn hoàn toàn tự làm?

- **Gán nhãn tay 25 câu gốc** (phần đóng góp của tôi, `sc-01`→`sc-25`) trong `report.html`
  (`labels.csv`) — không dùng AI, đây là bước bắt buộc con người làm để có chuẩn vàng
  calibrate judge. 23 câu còn lại (`sc-01-new-concept-...`→`sc-26-regression-...`) do
  `Đức` tự chấm phần của bạn ấy, cũng không dùng AI.
- **Đặt tiêu chí xử lý câu trùng lặp:** "câu nào trùng thì giữ 1, ưu tiên giữ câu đã có
  golden set tôi viết" — đây là quy tắc do tôi tự quyết, AI chỉ áp dụng lại để rà soát.
- **Duyệt lại và xác nhận** cả 3 cặp câu trùng trước khi cho AI xoá khỏi `dataset.jsonl`
  — không đồng ý xoá mù quáng theo đề xuất của AI.
- **Quyết định gộp số liệu:** khi AI hỏi có nên giữ song song vòng 25 câu và vòng 48 câu
  hay thay thế hẳn, tôi chọn **thay thế hẳn số liệu vòng 2 bằng vòng 48 câu** — không để
  AI tự quyết cách trình bày report.
- **Xác nhận cách chia trách nhiệm gán nhãn** giữa tôi và `Đức` (25 câu / 23 câu) và cách
  giải thích chênh lệch số lượng 51→48 khi có ai hỏi lại.
- **Tự phát hiện và báo lỗi runtime thật** (`EVAL_MODEL` rơi về deepseek) bằng cách tự
  chạy `ask_tutor()` và paste nguyên văn traceback cho AI đọc, thay vì để AI tự đoán lỗi.
