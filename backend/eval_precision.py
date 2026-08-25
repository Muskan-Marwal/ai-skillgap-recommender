"""
Offline Evaluation Script: Precision@K and Mean Average Precision (MAP@K)
Evaluates recommendation quality against ground-truth relevance or positive user feedback (thumbs up / applied).
"""

import sys
import json
import sqlite3
from typing import List, Dict, Any, Optional

def compute_precision_at_k(recommended_ids: List[str], ground_truth_relevant_ids: List[str], k: int = 5) -> float:
    """Computes Precision@K for a single recommendation query."""
    if not recommended_ids or k <= 0:
        return 0.0
    
    top_k = recommended_ids[:k]
    relevant_set = set(ground_truth_relevant_ids)
    hits = sum(1 for item in top_k if item in relevant_set)
    return hits / float(k)

def compute_recall_at_k(recommended_ids: List[str], ground_truth_relevant_ids: List[str], k: int = 5) -> float:
    """Computes Recall@K for a single recommendation query."""
    if not ground_truth_relevant_ids:
        return 1.0
    top_k = recommended_ids[:k]
    relevant_set = set(ground_truth_relevant_ids)
    hits = sum(1 for item in top_k if item in relevant_set)
    return hits / float(len(relevant_set))

def compute_map_at_k(queries_recommendations: List[List[str]], queries_ground_truth: List[List[str]], k: int = 5) -> float:
    """Computes Mean Average Precision at K across all queries."""
    ap_scores = []
    for recs, truths in zip(queries_recommendations, queries_ground_truth):
        if not truths:
            continue
        hits = 0
        sum_precisions = 0.0
        relevant_set = set(truths)
        for i, rec in enumerate(recs[:k]):
            if rec in relevant_set:
                hits += 1
                sum_precisions += hits / float(i + 1)
        ap_scores.append(sum_precisions / min(len(relevant_set), k) if hits > 0 else 0.0)
    
    return sum(ap_scores) / len(ap_scores) if ap_scores else 0.0

def evaluate_from_sqlite(db_path: str = "ai_skillgap.db", k: int = 5):
    """Computes metrics from actual user feedback logged in the database."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Fetch positive feedback (thumbs_up = 1 or applied = 1)
    cursor.execute("""
    SELECT profile_id, job_id FROM feedback_logs 
    WHERE thumbs_up = 1 OR applied = 1
    """)
    rows = cursor.fetchall()
    
    user_positives: Dict[str, List[str]] = {}
    for r in rows:
        pid = r["profile_id"]
        jid = r["job_id"]
        user_positives.setdefault(pid, []).append(jid)

    # Fetch match history
    cursor.execute("""
    SELECT profile_id, results_data FROM match_history
    """)
    hist_rows = cursor.fetchall()

    queries_recs = []
    queries_truths = []

    for r in hist_rows:
        pid = r["profile_id"]
        if pid in user_positives and r["results_data"]:
            results = json.loads(r["results_data"])
            rec_ids = [res["job_id"] for res in results]
            queries_recs.append(rec_ids)
            queries_truths.append(user_positives[pid])

    if not queries_recs:
        print(f"[Offline Eval] No feedback-labeled ground-truth sessions found in {db_path}.")
        print("[Offline Eval] Running simulated benchmark test suite:")
        # Benchmark synthetic test
        synthetic_recs = [["job1", "job2", "job3", "job4", "job5"], ["jobA", "jobB", "jobC", "jobD"]]
        synthetic_truth = [["job1", "job3"], ["jobA", "jobD", "jobE"]]
        p5 = [compute_precision_at_k(r, t, 5) for r, t in zip(synthetic_recs, synthetic_truth)]
        map5 = compute_map_at_k(synthetic_recs, synthetic_truth, 5)
        print(f"  Benchmark Mean Precision@5: {sum(p5)/len(p5):.4f}")
        print(f"  Benchmark MAP@5: {map5:.4f}")
        return

    p_scores = [compute_precision_at_k(r, t, k) for r, t in zip(queries_recs, queries_truths)]
    r_scores = [compute_recall_at_k(r, t, k) for r, t in zip(queries_recs, queries_truths)]
    map_score = compute_map_at_k(queries_recs, queries_truths, k)

    print(f"=== OFFLINE RECOMMENDATION EVALUATION RESULTS (K={k}) ===")
    print(f"Total Evaluated Sessions: {len(queries_recs)}")
    print(f"Mean Precision@{k}: {sum(p_scores)/len(p_scores):.4f}")
    print(f"Mean Recall@{k}:    {sum(r_scores)/len(r_scores):.4f}")
    print(f"Mean MAP@{k}:       {map_score:.4f}")
    print("=========================================================")

if __name__ == "__main__":
    k_val = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    db_file = sys.argv[2] if len(sys.argv) > 2 else "ai_skillgap.db"
    evaluate_from_sqlite(db_file, k_val)
