# AI Support Log

> Ghi lại bạn đã dùng AI (ChatGPT/Claude/Kimi...) ở những bước nào khi làm deliverables.
> Trung thực là một phần của bài nộp — không ai làm một mình, quan trọng là bạn giữ
> quyền kiểm soát chất lượng.

| # | Bước | AI dùng để làm gì | Bạn kiểm chứng kết quả thế nào |
|---|------|-------------------|-------------------------------|
| 1 | P1 — chọn dimension, vẽ grid | ChatGPT / Claude (chat) gợi ý persona × intent | Đối chiếu slide s26–s28; bỏ persona "manager duyệt khoá" vì không phải user của tutor. Grid cuối được chốt theo phạm vi tutor. |
| 2 | P1 — viết câu hỏi dataset | Claude Code paraphrase/sinh thêm 8 câu cho các ô đã chọn | 18 câu `source: human` tự viết; đọc lại toàn bộ câu AI sinh và sửa các câu quá "sách vở" cho giống văn nói. |
| 3 | P1 — review dataset | Claude Code hỗ trợ chạy BM25 retrieval dry-run offline | Kiểm tra kết quả dry-run: phát hiện deixis cần `metadata.slide` và câu tiếng Việt không kéo được doc tiếng Anh; ghi lại trong evidence. |
| 4 | P2 — baseline run | Claude Code hỗ trợ kiểm `.env`, chạy `run_eval`, `code_checks` và report | Đối chiếu output 26 câu, kiểm tra các file evidence v1 và kết quả test; đổi model khi deepseek không có key. |
| 5 | P2 — gán nhãn baseline | Claude Code đọc answer, đối chiếu corpus và nháp `labels.csv` kèm note fail | Đọc lại answer/citation trong report.html; phát hiện sc-13 là false positive của code check. Nhãn v1 vẫn cần người thứ hai soát mù. |
| 6 | P3 — rubric + routing | Claude Code hỗ trợ soạn 10 tiêu chí R1–R10 và bảng routing | Đối chiếu từng tiêu chí với failure mode đo được ở baseline; không giữ tiêu chí không có bằng chứng. |
| 7 | P4 — mở rộng làn code | Claude Code thêm 5 check (`contract`, `quote_segments`, `scope_expected`, `no_infra_leak`, `attribution`) và sửa false positive | Chạy lại toàn bộ 44 test offline sau mỗi lần sửa; lưu output từng vòng trong evidence. |
| 8 | P4 — calibrate judge | Claude Code hỗ trợ sửa prompt theo ý người qua 8 vòng và sửa harness `judge.py` 4 lần | So sánh confusion matrix/agreement qua từng vòng. Ghi rõ rủi ro AI vừa sửa prompt vừa chấm nhãn; chưa có người thứ hai chấm mù. |
| 9 | P4 — nhãn bị AI sửa ngược | Không dùng AI trực tiếp ở bước sửa nhãn | Đối chiếu sc-19 với section được tutor cite; xác nhận claim không nằm trong section đó rồi sửa `labels-dev34.csv`. |
| 10 | P5–P6 — scorecard, gate, verdict | Claude Code hỗ trợ tổng hợp số liệu từ evidence | Đối chiếu số liệu với file evidence, không gõ tay; ngưỡng gate được chốt trước khi xem kết quả cuối. |

- Phần AI gợi ý bị bác bỏ: persona "manager duyệt khoá" và các câu hỏi AI sinh quá "sách vở"; ngoài ra sc-13 bị loại như false positive của code check.
- Phần hoàn toàn tự làm: 18 câu `source: human`, việc chốt grid theo slide, và quyết định sửa nhãn sc-19 sau khi đối chiếu section nguồn.
