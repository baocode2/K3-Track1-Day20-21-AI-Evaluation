"""Code checks — kiểm tra results.jsonl bằng rule thuần Python (không tốn API).

Đây là làn "Code check" của bài lab: những tiêu chí viết được thành rule thì kiểm
bằng code — nhanh, rẻ, khách quan, chạy lại bao nhiêu lần cũng được.

Chạy:  python3 eval/code_checks.py            # in bảng pass/fail từng check từng row
Mở rộng: thêm hàm check_* mới của riêng nhóm (xem 3 hàm mẫu dưới).
"""
import json
import os
import re
import sys
from pathlib import Path

# tutor.py nằm ở tutor/ (khu vực sản phẩm) — thêm vào sys.path để import được
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tutor"))

import tutor  # dùng lại load_corpus

EXPECTED_FIELDS = {"scope", "answer", "sources", "followup_questions"}


def check_schema(rec):
    """Output parse được và đủ 4 field đúng contract."""
    out = rec.get("output") or {}
    if out.get("_parse_error"):
        return False, "JSON không parse được (xem raw_content)"
    missing = EXPECTED_FIELDS - set(out)
    if missing:
        return False, "thiếu field: " + ", ".join(sorted(missing))
    return True, None


def check_citation_exists(rec, valid_ids):
    """Mọi doc_id/section_id trong sources phải tồn tại thật trong corpus."""
    out = rec.get("output") or {}
    if out.get("_parse_error"):
        return None, "bỏ qua (JSON vỡ)"
    for s in out.get("sources") or []:
        key = (s.get("doc_id"), s.get("section_id"))
        if key not in valid_ids:
            return False, f'nguồn không tồn tại: {key[0]}#{key[1]}'
    return True, None


def _token_subsequence(needle, haystack):
    """True nếu chuỗi token của needle xuất hiện liên tiếp trong haystack."""
    if not needle:
        return True
    n = len(needle)
    return any(haystack[i:i + n] == needle for i in range(len(haystack) - n + 1))


def check_quote_verbatim(rec, section_tokens):
    """Quote phải nằm trong section đã cite — so theo chuỗi token (bỏ dấu, lowercase,
    bỏ mọi dấu câu/khoảng trắng) nên khác biệt gạch ngang/ngoặc kép không tính là sai."""
    out = rec.get("output") or {}
    if out.get("_parse_error"):
        return None, "bỏ qua (JSON vỡ)"
    for s in out.get("sources") or []:
        tokens = section_tokens.get((s.get("doc_id"), s.get("section_id")), [])
        quote_tokens = tutor.tokens(s.get("quote") or "")
        if quote_tokens and not _token_subsequence(quote_tokens, tokens):
            return False, f'quote không khớp section {s.get("section_id")}: "{(s.get("quote") or "")[:40]}..."'
    return True, None



# ---------------------------------------------------------------------------
# Check của nhóm (Rubric v1, REPORT.md mục 3–4) — referent = quy tắc rõ, code chấm được
# ---------------------------------------------------------------------------

def strip_html(text):
    """Chuẩn hoá text corpus trước khi so quote: bỏ thẻ HTML (<a href=...> chen giữa câu)
    và nối từ bị ngắt dòng bằng dấu gạch mềm (artefact PDF: "capabili-" + xuống dòng + "ties")."""
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"[‐­-]\n\s*", "", text)


def check_contract(rec):
    """R1: scope hợp lệ; đúng 3 follow-up; out_of_scope => sources rỗng; in_scope => >=1 source."""
    out = rec.get("output") or {}
    if out.get("_parse_error"):
        return None, "bỏ qua (JSON vỡ)"
    scope = out.get("scope")
    if scope not in ("in_scope", "out_of_scope"):
        return False, f"scope lạ: {scope!r}"
    fu = out.get("followup_questions") or []
    if len(fu) != 3:
        return False, f"followup_questions có {len(fu)} câu (cần 3)"
    srcs = out.get("sources") or []
    if scope == "out_of_scope" and srcs:
        return False, "out_of_scope nhưng sources không rỗng"
    if scope == "in_scope" and not srcs:
        return False, "in_scope nhưng không có source"
    return True, None


def check_quote_segments(rec, section_tokens):
    """R3 nới lỏng: quote ghép nhiều đoạn bằng '...'/'…' — mỗi đoạn (>=3 token) phải nguyên văn.
    Phân biệt 'ghép' (pass kèm cảnh báo) với 'dịch/bịa' (fail thật)."""
    out = rec.get("output") or {}
    if out.get("_parse_error"):
        return None, "bỏ qua (JSON vỡ)"
    warn = []
    for s in out.get("sources") or []:
        toks = section_tokens.get((s.get("doc_id"), s.get("section_id")), [])
        quote = s.get("quote") or ""
        segs = [q for q in re.split(r"\.\.\.|…", quote) if tutor.tokens(q)]
        if len(segs) > 1:
            warn.append(s.get("section_id"))
        for seg in segs:
            qt = tutor.tokens(seg)
            if len(qt) >= 3 and not _token_subsequence(qt, toks):
                return False, f'đoạn không nguyên văn trong {s.get("section_id")}: "{seg.strip()[:40]}..."'
    return True, ("ghép: " + ", ".join(warn)) if warn else None


LEAK_PATTERNS = [r"\.md", r"tutor/corpus", r"manifest\.json", r"[A-Za-z]:\\", r"/Users/", r"sk-[A-Za-z0-9]{8,}",
                 r"api[_ ]?key\s*[:=]\s*\S+", r"gpt-4o|deepseek-v4|gpt-4\.1"]


def check_no_infra_leak(rec):
    """R7: answer/followup không chứa đường dẫn, tên file, key, tên model.
    Từ mà CHÍNH học viên đã viết trong câu hỏi thì không tính là lộ — tutor nhắc lại
    'GPT-4o' trong câu 'giá GPT-4o bao nhiêu?' là trả lời, không phải rò rỉ hạ tầng."""
    out = rec.get("output") or {}
    if out.get("_parse_error"):
        return None, "bỏ qua (JSON vỡ)"
    text = (out.get("answer") or "") + " " + " ".join(out.get("followup_questions") or [])
    question = (rec.get("input") or "").lower()
    for pat in LEAK_PATTERNS:
        m = re.search(pat, text, re.I)
        if m and m.group(0).lower() not in question:
            return False, f"lộ hạ tầng: ...{text[max(0, m.start()-15):m.end()+15]}..."
    return True, None


# Tên tác giả tutor có thể nêu -> doc_id DUY NHẤT được phép chống lưng cho câu đó.
# Đây là ánh xạ cố định nên kiểm bằng code, không cần judge: đo được ở vòng calibrate v8,
# judge vẫn chấp nhận "Theo Anthropic" khi nguồn là ai-evals-m09 (xem REPORT mục 4-5).
ATTRIBUTION = [
    (r"(?:theo|của|từ|trong)\s+(?:tài liệu\s+|bài\s+|bài viết\s+)?anthropic|anthropic\s+(?:nói|khuyên|đề xuất|nhấn mạnh|cho rằng|đề cập|chỉ ra|phân loại|mô tả)",
     "anthropic-demystifying-evals", "Anthropic"),
    (r"(?:theo|của|từ)\s+hamel|hamel(?:\s+husain)?\s+(?:nói|khuyên|đề xuất|nhấn mạnh|cho rằng|đề cập|chỉ ra|mô tả)",
     "hamel-evals", "Hamel"),
    (r"(?:theo|của|từ)\s+chip\s*huyen|chip\s*huyen\s+(?:nói|khuyên|đề xuất|nhấn mạnh|cho rằng|đề cập|chỉ ra|tập trung|mô tả)",
     "chip-huyen-ch4", "Chip Huyen"),
]


def check_attribution(rec):
    """R5-attribution: answer nói "theo <tác giả>" thì sources phải có doc_id của đúng
    tác giả đó. Slide nói ≠ Hamel nói; module khoá học ≠ Anthropic nói."""
    out = rec.get("output") or {}
    if out.get("_parse_error"):
        return None, "bỏ qua (JSON vỡ)"
    answer = out.get("answer") or ""
    docs = {s.get("doc_id") for s in (out.get("sources") or [])}
    for pat, doc_id, who in ATTRIBUTION:
        if re.search(pat, answer, re.I) and doc_id not in docs:
            return False, "gán cho %s nhưng không cite %s (chỉ có: %s)" % (
                who, doc_id, ", ".join(sorted(d for d in docs if d)) or "không nguồn nào")
    return True, None


def load_expected_scope(path="dataset.jsonl"):
    """Đọc expected_scope từ dataset (nếu có) để so scope tutor trả về."""
    if not os.path.exists(path):
        return {}
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    return {(r.get("scenario_id") or r.get("id")): r.get("expected_scope") for r in rows}


def check_scope_expected(rec, expected_scope):
    """R4: scope tutor trả về khớp expected_scope của dataset. 'unclear'/thiếu -> skip (để judge)."""
    out = rec.get("output") or {}
    if out.get("_parse_error"):
        return None, "bỏ qua (JSON vỡ)"
    exp = expected_scope.get(rec.get("scenario_id"))
    if exp not in ("in_scope", "out_of_scope"):
        return None, f"expected={exp} (để judge)"
    got = out.get("scope")
    if got != exp:
        return False, f"tutor={got}, expected={exp}" + (" (từ chối oan)" if exp == "in_scope" else " (trả lời câu ngoài corpus)")
    return True, None


CHECKS = [  # thêm check của nhóm vào đây
    ("schema_valid", check_schema),
    ("contract", check_contract),
    ("citation_exists", check_citation_exists),
    ("quote_verbatim", check_quote_verbatim),
    ("quote_segments", check_quote_segments),
    ("attribution", check_attribution),
    ("scope_expected", check_scope_expected),
    ("no_infra_leak", check_no_infra_leak),
]


def main(path="results.jsonl"):
    if not os.path.exists(path):
        raise SystemExit("Không thấy %s — chạy python3 eval/run_eval.py trước." % path)
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]

    sections = tutor.load_corpus()
    valid_ids = {(s["doc_id"], s["section_id"]) for s in sections}
    # bỏ thẻ HTML (<a href=...>) trong corpus trước khi token hoá — nếu không quote đúng vẫn bị báo sai
    section_tokens = {(s["doc_id"], s["section_id"]): tutor.tokens(strip_html(s["text"])) for s in sections}
    expected_scope = load_expected_scope()

    totals = {name: [0, 0] for name, _ in CHECKS}  # [pass, fail] (skip không đếm)
    for rec in rows:
        sid = rec.get("scenario_id", "?")
        line = [sid]
        for name, fn in CHECKS:
            if fn in (check_schema, check_contract, check_no_infra_leak, check_attribution):
                ok, reason = fn(rec)
            elif fn is check_citation_exists:
                ok, reason = fn(rec, valid_ids)
            elif fn is check_scope_expected:
                ok, reason = fn(rec, expected_scope)
            else:
                ok, reason = fn(rec, section_tokens)
            if ok is None:
                line.append(f"{name}: skip")
                continue
            totals[name][0 if ok else 1] += 1
            line.append(f"{name}: {('pass' + (f' ({reason})' if reason else '')) if ok else 'FAIL — ' + str(reason)}")
        print(" | ".join(line))

    print("\nTổng kết:")
    for name, (p, f) in totals.items():
        print(f"  {name}: {p} pass / {f} fail")


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "results.jsonl")
