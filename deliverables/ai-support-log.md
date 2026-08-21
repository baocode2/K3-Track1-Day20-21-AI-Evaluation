# AI Support Log (tuỳ chọn)

> Ghi chú nhanh các công cụ hỗ trợ khi làm deliverables. Mức độ chi tiết: phiên phiến, đủ để biết
> bước nào có AI nhúng tay, bước nào tự quyết.

| # | Bước | Công cụ hỗ trợ | Ghi chú |
|---|------|-------------------|-------------------------------|
| 1 | P1 — chọn dimension, vẽ grid | ChatGPT / Claude (chat) | Hỏi gợi ý persona × intent. AI đề xuất thêm persona "manager duyệt khoá" — bỏ vì không phải user của tutor. Grid cuối tự chốt theo slide s26–s28. |
| 2 | P1 — viết câu hỏi dataset | Claude Code | 18 câu tự viết theo cách học viên hỏi thật; nhờ AI paraphrase/sinh thêm 8 câu cho ô đã chọn. Vài câu AI sinh quá "sách vở", sửa lại cho giống văn nói. |
| 3 | P1 — review dataset | Claude Code + BM25 offline | Chạy retrieval dry-run (không tốn API) → phát hiện deixis cần `metadata.slide`, câu tiếng Việt không kéo được doc tiếng Anh. |
| 4 | P2 — baseline run | Claude Code | Kiểm `.env` (EVAL_MODEL mặc định deepseek mà không có key → đổi sang openai/gpt-4o-mini), chạy run_eval 26 câu, code_checks, report; copy evidence v1. |
| 5 | P2 — gán nhãn baseline | Claude Code (nháp) | AI đọc 26 answer + đối chiếu corpus để nháp labels.csv kèm note tiêu chí fail; phát hiện sc-13 là false positive của code check. Nhãn tham chiếu v1 — nên soát lại tay trong report.html. |
| 6 | P3 — rubric + routing | Claude Code | Soạn 10 tiêu chí R1–R10 và bảng routing từ chính các failure mode đo được ở baseline, không bịa tiêu chí trên giấy. |
| 7 | P4 — mở rộng làn code | Claude Code | Thêm 5 check (`contract`, `quote_segments`, `scope_expected`, `no_infra_leak`, `attribution`) + gỡ 3 lớp false positive. Mỗi lần sửa chạy lại 44 test offline. |
| 8 | P4 — calibrate judge | Claude Code | 8 vòng prompt + 4 lần sửa harness `judge.py`. AI vừa sửa prompt vừa chấm nhãn → rủi ro đã biết: nhãn và judge cùng một "não". Chỗ này nếu làm lại nên có người thứ hai chấm mù. |
| 9 | P4 — nhãn bị AI sửa ngược | — | Calibration chỉ ra nhãn sc-19 của tôi sai (tutor cite section không chứa claim). Đã sửa nhãn và ghi rõ trong labels-dev34.csv. |
| 10 | P5–P6 — scorecard, gate, verdict | Claude Code | Số liệu lấy từ evidence, không gõ tay. Ngưỡng gate tự chốt trước khi nhìn kết quả cuối. |
