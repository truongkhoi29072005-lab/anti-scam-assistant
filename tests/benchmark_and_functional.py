"""Latency benchmark (TEST_A, n=50, seed=42) and 5 functional test cases for rules + model v1."""

import csv
import os
import platform
import sys
import time
from unittest.mock import patch

import joblib
import numpy as np

PROJECT_ROOT = r"D:\scam-project"
sys.path.insert(0, PROJECT_ROOT)

from scripts.text_normalize import norm  # noqa: E402

with patch("os.path.exists", return_value=False):
    import scanner.message_scanner as ms  # noqa: E402

ms.model = None
model_v1 = joblib.load(os.path.join(PROJECT_ROOT, "model", "v1", "model_v1.joblib"))


def analyze_message(text: str) -> dict:
    """Run rules-only scanner plus model_v1 at threshold 0.35 without modifying scanner/."""
    rule_res = ms.scan_message(text)
    ml_prob = float(model_v1.predict_proba([norm(text)])[0, 1])
    ml_flag = ml_prob >= 0.35
    is_scam = (not rule_res["safe"]) or ml_flag
    return {
        "is_scam": is_scam,
        "status": "DANGER" if not rule_res["safe"] else ("WARNING" if ml_flag else "SAFE"),
        "rule_safe": rule_res["safe"],
        "rule_score": rule_res["risk_score"],
        "rule_category": rule_res["category"],
        "ml_prob": ml_prob,
        "ml_flag": ml_flag,
    }


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")

    # 1. Latency benchmark on 50 random TEST_A messages (seed 42)
    splits_path = os.path.join(PROJECT_ROOT, "dataset_v1", "splits.csv")
    with open(splits_path, newline="", encoding="utf-8-sig") as f:
        all_rows = list(csv.DictReader(f))

    test_a_rows = [r for r in all_rows if r["split"] == "test_a"]
    rng = np.random.RandomState(42)
    sample_indices = rng.choice(len(test_a_rows), size=50, replace=False)
    sample_texts = [test_a_rows[i]["text"] for i in sample_indices]

    # 1 warm-up call (not timed)
    _ = analyze_message(sample_texts[0])

    # Run 1: single pass over 50 messages (50 calls)
    latencies_single_ms = []
    for txt in sample_texts:
        t0 = time.perf_counter()
        _ = analyze_message(txt)
        t1 = time.perf_counter()
        latencies_single_ms.append((t1 - t0) * 1000.0)

    # Run 2: 10 passes over 50 messages (500 calls) for stable distribution stats
    n_repeats = 10
    latencies_multi_ms = []
    rule_only_ms = []
    ml_only_ms = []
    for _ in range(n_repeats):
        for txt in sample_texts:
            t0 = time.perf_counter()
            r0 = ms.scan_message(txt)
            t1 = time.perf_counter()
            p0 = float(model_v1.predict_proba([norm(txt)])[0, 1])
            t2 = time.perf_counter()
            _ = (not r0["safe"]) or (p0 >= 0.35)
            t3 = time.perf_counter()
            rule_only_ms.append((t1 - t0) * 1000.0)
            ml_only_ms.append((t2 - t1) * 1000.0)
            latencies_multi_ms.append((t3 - t0) * 1000.0)

    def stats(arr):
        a = np.array(arr)
        return {
            "n": len(a),
            "mean": float(np.mean(a)),
            "median": float(np.median(a)),
            "p95": float(np.percentile(a, 95)),
            "min": float(np.min(a)),
            "max": float(np.max(a)),
        }

    print("=== ENVIRONMENT ===")
    print("Python:", sys.version.split()[0], f"({sys.version})")
    print("Platform:", platform.platform())
    print("Processor:", platform.processor())

    print("\n=== LATENCY STATS (ms) ===")
    print("Single pass (50 calls):", stats(latencies_single_ms))
    print("Multi pass (10 x 50 = 500 calls):", stats(latencies_multi_ms))
    print("  - Rules only (500 calls):", stats(rule_only_ms))
    print("  - ML model_v1 only (500 calls):", stats(ml_only_ms))

    # 2. Functional test cases (2 safe + 3 scam: prize, bank, delivery from splits.csv)
    test_cases = [
        {
            "id": "TC-01",
            "desc": "Tin bình thường tiếng Việt ngắn (TEST_A)",
            "split_src": "test_a / vi_dataset.csv",
            "input": "Bạn sống ở số nào?",
            "expected": "An toàn (is_scam=False)",
            "expected_label": 0,
        },
        {
            "id": "TC-02",
            "desc": "Tin bình thường giao tiếp hằng ngày (TEST_B)",
            "split_src": "test_b / social_media_scam.csv",
            "input": "Mai đi học lúc 7 giờ nhé",
            "expected": "An toàn (is_scam=False)",
            "expected_label": 0,
        },
        {
            "id": "TC-03",
            "desc": "Tin lừa đảo nhóm trúng thưởng (TEST_B)",
            "split_src": "test_b / facebook_scam.csv",
            "input": "Trúng thưởng iPhone click ngay",
            "expected": "Lừa đảo (is_scam=True)",
            "expected_label": 1,
        },
        {
            "id": "TC-04",
            "desc": "Tin lừa đảo nhóm ngân hàng giả (TEST_B)",
            "split_src": "test_b / final_vietnamese_scam_50k.csv",
            "input": "MB Bank tài khoản của bạn bị khóa nhập OTP để mở lại",
            "expected": "Lừa đảo (is_scam=True)",
            "expected_label": 1,
        },
        {
            "id": "TC-05",
            "desc": "Tin lừa đảo nhóm giao hàng giả (TEST_B)",
            "split_src": "test_b / final_vietnamese_scam_50k.csv",
            "input": "Đơn hàng của bạn chưa thanh toán phí ship",
            "expected": "Lừa đảo (is_scam=True)",
            "expected_label": 1,
        },
    ]

    # Verify every functional input actually exists verbatim in splits.csv with expected_label
    splits_lookup = {(r["text"], int(r["label"])) for r in all_rows}
    for tc in test_cases:
        assert (tc["input"], tc["expected_label"]) in splits_lookup, f"Missing in splits.csv: {tc['input']}"

    print("\n=== FUNCTIONAL TEST CASES ===")
    passed = 0
    for tc in test_cases:
        t0 = time.perf_counter()
        out = analyze_message(tc["input"])
        dt_ms = (time.perf_counter() - t0) * 1000.0
        ok = (1 if out["is_scam"] else 0) == tc["expected_label"]
        if ok:
            passed += 1
        status_str = "Đạt" if ok else "Không đạt"
        print(
            f"{tc['id']} | {status_str} | dt={dt_ms:.3f}ms | "
            f"status={out['status']} | rule_safe={out['rule_safe']} (score={out['rule_score']}, cat={out['rule_category']}) | "
            f"ml_prob={out['ml_prob']:.4f} (ml_flag={out['ml_flag']})"
        )
    print(f"Summary: {passed}/{len(test_cases)} Đạt, {len(test_cases) - passed}/{len(test_cases)} Không đạt")

    # 3. Also test direct ms.scan_message with ms.model = model_v1 to verify compatibility error
    ms.model = model_v1
    print("\n=== DIRECT ms.scan_message WITH ms.model = model_v1 CHECK ===")
    # Pick a TEST_A scam row where rules miss but model_v1 >= 0.35
    direct_check_txt = None
    for r in test_a_rows:
        if r["label"] == "1":
            ms.model = None
            r_only = ms.scan_message(r["text"])
            p_only = float(model_v1.predict_proba([norm(r["text"])])[0, 1])
            if r_only["safe"] and p_only >= 0.35:
                direct_check_txt = (r["text"], p_only)
                break
    if direct_check_txt:
        ms.model = model_v1
        res_direct = ms.scan_message(direct_check_txt[0])
        print(
            f"Sample TEST_A scam missed by rules (ml_prob={direct_check_txt[1]:.4f}): "
            f"direct ms.scan_message returned safe={res_direct['safe']}, status={res_direct['status']}"
        )


if __name__ == "__main__":
    main()
