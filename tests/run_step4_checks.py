"""Run Step 4 verification: OR-combined evaluation, Flask test_client latency, and 5 functional tests."""

import csv
import os
import platform
import sys
import time

import numpy as np
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix

PROJECT_ROOT = r"D:\scam-project"
sys.path.insert(0, PROJECT_ROOT)

from scanner.message_scanner import scan_message, AI_THRESHOLD, model_path  # noqa: E402
from app import app  # noqa: E402


def eval_split(rows, name):
    y_true = np.array([int(r["label"]) for r in rows])
    y_pred = []
    cats = {}
    for r in rows:
        res = scan_message(r["text"])
        pred = 0 if res["safe"] else 1
        y_pred.append(pred)
        cats[res["category"]] = cats.get(res["category"], 0) + 1
    y_pred = np.array(y_pred)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    p = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    print(
        f"{name} (n={len(rows)}, pos={int(sum(y_true))}, neg={len(rows)-int(sum(y_true))}): "
        f"P={p:.4f}, R={rec:.4f}, F1={f1:.4f}, TP={tp}, FP={fp}, FN={fn}, TN={tn}"
    )
    print(f"  Categories: {cats}")
    return {"n": len(rows), "pos": int(sum(y_true)), "neg": len(rows) - int(sum(y_true)), "p": p, "r": rec, "f1": f1, "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print("Loaded model_path:", model_path)
    print("Loaded AI_THRESHOLD:", AI_THRESHOLD)

    # 1. Combined (OR) evaluation on TEST_A, TEST_B, and test_d_dedup.csv
    with open(os.path.join(PROJECT_ROOT, "dataset_v1", "splits.csv"), newline="", encoding="utf-8-sig") as f:
        splits_rows = list(csv.DictReader(f))
    test_a = [r for r in splits_rows if r["split"] == "test_a"]
    test_b = [r for r in splits_rows if r["split"] == "test_b"]
    with open(os.path.join(PROJECT_ROOT, "reports", "test_d_dedup.csv"), newline="", encoding="utf-8-sig") as f:
        test_d_dedup = list(csv.DictReader(f))

    print("\n=== STEP 4.1: COMBINED OR EVALUATION ===")
    res_a = eval_split(test_a, "TEST_A")
    res_b = eval_split(test_b, "TEST_B")
    res_d = eval_split(test_d_dedup, "TEST_D_dedup")

    # 2. Flask test client latency (POST /analyze-content, 50 TEST_A messages, seed 42)
    rng = np.random.RandomState(42)
    sample_idx = rng.choice(len(test_a), size=50, replace=False)
    sample_texts = [test_a[i]["text"] for i in sample_idx]

    client = app.test_client()
    # Warm-up
    w_resp = client.post("/analyze-content", json={"message": sample_texts[0]})
    assert w_resp.status_code == 200

    lat_single = []
    for txt in sample_texts:
        t0 = time.perf_counter()
        resp = client.post("/analyze-content", json={"message": txt})
        t1 = time.perf_counter()
        assert resp.status_code == 200
        lat_single.append((t1 - t0) * 1000.0)

    lat_multi = []
    for _ in range(10):
        for txt in sample_texts:
            t0 = time.perf_counter()
            resp = client.post("/analyze-content", json={"message": txt})
            t1 = time.perf_counter()
            assert resp.status_code == 200
            lat_multi.append((t1 - t0) * 1000.0)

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

    print("\n=== STEP 4.2: FLASK ENDPOINT LATENCY (/analyze-content) ===")
    print("Python:", sys.version.split()[0], "Platform:", platform.platform(), "Processor:", platform.processor())
    print("Single pass (50 calls):", stats(lat_single))
    print("Multi pass (10 x 50 = 500 calls):", stats(lat_multi))

    # 3. 5 functional test cases via POST /analyze-content
    cases = [
        ("TC-01", "Bạn sống ở số nào?", 0),
        ("TC-02", "Mai đi học lúc 7 giờ nhé", 0),
        ("TC-03", "Trúng thưởng iPhone click ngay", 1),
        ("TC-04", "MB Bank tài khoản của bạn bị khóa nhập OTP để mở lại", 1),
        ("TC-05", "Đơn hàng của bạn chưa thanh toán phí ship", 1),
    ]
    print("\n=== STEP 4.3: 5 FUNCTIONAL CASES VIA POST /analyze-content ===")
    passed = 0
    for cid, txt, exp in cases:
        t0 = time.perf_counter()
        resp = client.post("/analyze-content", json={"message": txt})
        dt = (time.perf_counter() - t0) * 1000.0
        assert resp.status_code == 200
        data = resp.get_json()
        pred = 0 if data["safe"] else 1
        ok = (pred == exp)
        if ok:
            passed += 1
        print(
            f"{cid} | {'Đạt' if ok else 'Không đạt'} | HTTP {resp.status_code} | dt={dt:.3f}ms | "
            f"status={data['status']} | safe={data['safe']} | risk_score={data['risk_score']} | "
            f"category={data['category']} | matched_category={data.get('matched_category')} | risks={data.get('risks')}"
        )
    print(f"Endpoint functional summary: {passed}/{len(cases)} Đạt")


if __name__ == "__main__":
    main()
