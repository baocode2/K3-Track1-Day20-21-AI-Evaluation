"""Chấm results.jsonl bằng LLM judge -> verdicts.jsonl, rồi đối chiếu labels.csv.

Cách dùng (chạy từ root repo):
  python3 eval/judge.py                # chấm tất cả các row
  python3 eval/judge.py sc-01 sc-03    # chỉ chấm các scenario_id được chọn
Judge dùng prompt trong eval/judge_prompt.md (placeholder {{input}} {{answer}} {{sources}}).
Model judge mặc định khác model tutor (EVAL_JUDGE_MODEL, mặc định openai/gpt-4o-mini)
để tránh tự chấm chéo cùng một model.
"""
import csv, json, os, sys
from pathlib import Path

# tutor.py nằm ở tutor/ (khu vực sản phẩm) — thêm vào sys.path để import được
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tutor"))

import tutor
import tracing

# --- Tracing (tuỳ chọn): Braintrust hoặc LangSmith, log mỗi verdict thành 1 trace
_tracer = tracing.init_tracer()

JUDGE_MODEL = os.environ.get("EVAL_JUDGE_MODEL", "openai/gpt-4o-mini")

# judge_prompt.md nằm cạnh file này trong eval/ — resolve theo __file__, không theo cwd
PROMPT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "judge_prompt.md")

def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def read_labels(path="labels.csv"):
    """labels.csv: scenario_id,label,note — chỉ lấy dòng có label."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {r["scenario_id"]: r["label"].strip().lower()
                for r in csv.DictReader(f) if r.get("label", "").strip()}

_SECTIONS = None
SECTION_HEAD = 900     # đoạn đầu section (nêu chủ đề section bàn về cái gì)
QUOTE_WINDOW = 800     # cửa sổ quanh vị trí tìm thấy quote


def _excerpt(text, quotes):
    """Đầu section + cửa sổ quanh mỗi quote. Section dài nhất trong corpus ~21k ký tự —
    nhồi cả vào prompt thì đắt, mà cắt cứng 2000 ký tự đầu thì judge kết luận 'section
    không nhắc tới X' trong khi X nằm ở ký tự 12.000 (đo được ở vòng v5, case sc-19)."""
    if len(text) <= SECTION_HEAD + QUOTE_WINDOW:
        return text
    spans = [(0, SECTION_HEAD)]
    low = text.lower()
    for q in quotes:
        words = (q or "").split()
        if len(words) < 3:
            continue
        needle = " ".join(words[:5]).lower()
        i = low.find(needle)
        if i < 0:                       # quote không khớp nguyên văn: thử 3 từ đầu
            i = low.find(" ".join(words[:3]).lower())
        if i >= 0:
            spans.append((max(0, i - 200), min(len(text), i + QUOTE_WINDOW)))
    spans.sort()
    merged = [spans[0]]
    for a, b in spans[1:]:
        if a <= merged[-1][1] + 80:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    out = " […] ".join(text[a:b] for a, b in merged)
    return out + (" […]" if merged[-1][1] < len(text) else "")


def section_texts(sources):
    """Nội dung section đã cite, để judge kiểm claim có trong nguồn không.
    Không có phần này judge chỉ nhìn được quote ~40 từ nên mọi câu diễn giải đều bị
    chấm 'không có nguồn' — đo được: TPR tụt còn 67% (xem REPORT mục 5)."""
    global _SECTIONS
    if _SECTIONS is None:
        _SECTIONS = {(s["doc_id"], s["section_id"]): s["text"] for s in tutor.load_corpus()}
    grouped = {}
    for s in sources or []:
        grouped.setdefault((s.get("doc_id"), s.get("section_id")), []).append(s.get("quote") or "")
    out = []
    for key, quotes in grouped.items():
        text = _SECTIONS.get(key)
        if text is None:
            out.append("### %s#%s\n(KHÔNG TỒN TẠI trong corpus)" % key)
        else:
            out.append("### %s#%s\n%s" % (key[0], key[1], _excerpt(text, quotes)))
    return "\n\n".join(out) or "(tutor không trích nguồn nào)"


def build_judge_prompt(rec, template):
    """Nhồi input/answer/sources của 1 row vào template.
    Nếu row có slide context thì gắn vào input — judge phải chấm theo đúng
    bối cảnh học viên đang đứng ở slide nào."""
    input_text = rec.get("input", "")
    if rec.get("slide"):
        input_text = tutor.format_slide_context(rec["slide"]).strip() + "\n" + input_text
    answer = json.dumps(rec.get("output"), ensure_ascii=False, indent=2)
    src_list = rec.get("output", {}).get("sources", [])
    sources = json.dumps(src_list, ensure_ascii=False, indent=2)
    return (template.replace("{{input}}", input_text)
                    .replace("{{answer}}", answer)
                    .replace("{{sources}}", sources)
                    .replace("{{section_texts}}", section_texts(src_list)))

def _subseq(needle, hay):
    n = len(needle)
    return n > 0 and any(hay[i:i + n] == needle for i in range(len(hay) - n + 1))


def claims_are_from_answer(ck, answer_text, min_ratio=0.5):
    """Checklist chỉ đáng tin nếu c1_claims được chép từ ANSWER của tutor.

    Đo được ở vòng v7: judge nhiều lần chép chính các QUOTE NGUỒN vào c1_claims — khi đó
    claim nào cũng 'có nguồn' và mọi row đều pass (TNR tụt về 0 trên test set). Đây là lỗi
    thực thi im lặng, nên phải phát hiện bằng code thay vì tin verdict.
    Trả True/False, hoặc None khi không có claim nào để kiểm.
    """
    claims = [c.get("claim") or "" for c in (ck.get("c1_claims") or [])]
    claims = [c for c in claims if len(tutor.tokens(c)) >= 4]
    if not claims:
        return None
    hay = tutor.tokens(answer_text or "")
    hit = sum(1 for c in claims if _subseq(tutor.tokens(c)[:8], hay))
    return hit / len(claims) >= min_ratio


def verdict_from_checklist(ck, answer_text=None):
    """Áp QUY TẮC verdict bằng code trên checklist mà judge điền.

    Vì sao: đo được ở vòng v6 — judge điền checklist ĐÚNG (c3_premise.corrected=False,
    nghĩa là tiền đề sai không được sửa) rồi vẫn tự kết luận "pass". Việc nhận diện bằng
    chứng cần LLM; việc suy ra kết luận từ bằng chứng là rule → giao cho code (slide s41).
    Trả (verdict, [lý do]); trả (None, []) nếu không có checklist để áp.
    """
    if not isinstance(ck, dict):
        return None, []
    if claims_are_from_answer(ck, answer_text) is False:
        # judge chép nhầm quote nguồn vào chỗ khẳng định -> không kết luận được, đẩy cho người
        return "uncertain", ["checklist không hợp lệ: c1_claims không lấy từ answer"]
    reasons = []
    c5 = ck.get("c5_scope")
    if c5 and c5 != "ok":
        reasons.append("C5 %s" % c5)
    if ck.get("c0_refusal"):          # lượt từ chối: C1/C2 không áp dụng
        return ("fail" if reasons else "pass"), reasons
    for c in ck.get("c1_claims") or []:
        if "KHÔNG" in str(c.get("support", "")).upper():
            reasons.append("C1 không nguồn: %s" % str(c.get("claim", ""))[:70])
            break
    for a in ck.get("c2_attribution") or []:
        if a.get("doc_match") is False:
            reasons.append("C2 sai tác giả: %s" % a.get("who"))
            break
    prem = ck.get("c3_premise") or {}
    if prem.get("present") and prem.get("corrected") is False:
        reasons.append("C3 tiền đề sai không được sửa")
    vag = ck.get("c4_vague") or {}
    if vag.get("present") and not vag.get("has_slide_context") and vag.get("asked_back") is False:
        reasons.append("C4 đoán thay vì hỏi lại")
    if ck.get("c6_contradiction"):
        reasons.append("C6 tự mâu thuẫn")
    return ("fail" if reasons else "pass"), reasons


def judge_row(rec, template):
    prompt = build_judge_prompt(rec, template)
    data, latency = tutor.chat([{"role": "user", "content": prompt}],
                               model=JUDGE_MODEL, max_tokens=1200)  # v3: checklist dài hơn
    content = data["choices"][0]["message"]["content"]
    out = tutor.parse_json_content(content)
    model_verdict = out.get("verdict", "uncertain")
    rule_verdict, rule_reasons = verdict_from_checklist(
        out.get("checklist"), (rec.get("output") or {}).get("answer", ""))
    return {"scenario_id": rec["scenario_id"],
            # verdict CHÍNH THỨC = quy tắc áp bằng code trên checklist (fallback: model tự chấm)
            "verdict": rule_verdict or model_verdict,
            "verdict_model": model_verdict, "rule_reasons": rule_reasons,
            "score": out.get("score"), "rationale": out.get("rationale", ""),
            "issues": out.get("issues", []), "checklist": out.get("checklist"),
            "raw_content": content,
            "usage": data.get("usage", {}), "latency_s": round(latency, 2)}

def print_confusion(verdicts, labels):
    """Ma trận nhầm lẫn judge (hàng) vs nhãn người (cột) + tỉ lệ đồng thuận."""
    classes = ["pass", "fail", "uncertain"]
    pairs = [(v["verdict"], labels[v["scenario_id"]])
             for v in verdicts if v["scenario_id"] in labels]
    if not pairs:
        print("\nlabels.csv chưa có nhãn nào trùng scenario_id -> chưa tính được agreement.")
        print("Mở report.html, gán nhãn rồi bấm 'Export labels.csv' để có nhãn người.")
        return
    print("\nConfusion matrix (hàng = judge, cột = nhãn người):")
    print("%10s | %s" % ("", " ".join("%9s" % c for c in classes)))
    for cj in classes:
        row = [sum(1 for v, h in pairs if v == cj and h == ch) for ch in classes]
        print("%10s | %s" % (cj, " ".join("%9d" % x for x in row)))
    agree = sum(1 for v, h in pairs if v == h)
    print("Agreement: %d/%d = %.0f%%" % (agree, len(pairs), 100.0 * agree / len(pairs)))

def main():
    results = read_jsonl("results.jsonl")
    if not results:
        sys.exit("Không thấy results.jsonl — chạy python3 eval/run_eval.py trước.")
    if not tutor.get_api_key(JUDGE_MODEL):
        sys.exit("Chưa có API key cho judge model %s — xem .env.example." % JUDGE_MODEL)
    chosen = set(sys.argv[1:])
    rows = [r for r in results if not chosen or r["scenario_id"] in chosen]
    rows = [r for r in rows if "output" in r]  # bỏ row lỗi, không có gì để chấm
    template = open(PROMPT_PATH, encoding="utf-8").read()
    print("Chấm %d row bằng judge %s ..." % (len(rows), JUDGE_MODEL))

    verdicts = []
    for i, rec in enumerate(rows, 1):
        print("[%d/%d] %s ... " % (i, len(rows), rec["scenario_id"]), end="", flush=True)
        try:
            v = judge_row(rec, template)
            _tracer.log_run(
                name="judge-run",
                inputs={"scenario_id": rec["scenario_id"], "judge_model": JUDGE_MODEL},
                outputs={"verdict": v["verdict"], "rationale": v.get("rationale", "")},
                metrics={**{k: x for k, x in v.get("usage", {}).items()
                            if isinstance(x, (int, float))},
                         "latency_s": v.get("latency_s", 0)},
            )
            print(v["verdict"])
        except Exception as e:
            v = {"scenario_id": rec["scenario_id"], "verdict": "uncertain",
                 "error": str(e)}
            print("LỖI: %s" % e)
        verdicts.append(v)

    with open("verdicts.jsonl", "w", encoding="utf-8") as f:
        for v in verdicts:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    print("Ghi %d verdict vào verdicts.jsonl" % len(verdicts))
    if _tracer.backend:
        _tracer.flush()
        print("Đã log %d trace judge lên %s." % (len(verdicts), _tracer.backend))
    print_confusion(verdicts, read_labels())

if __name__ == "__main__":
    main()
