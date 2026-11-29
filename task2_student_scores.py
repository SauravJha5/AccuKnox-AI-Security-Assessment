import requests
import matplotlib.pyplot as plt
from typing import List, Dict, Any

SCORES_API_URL = "https://api.example.com/v1/students/scores"


def fetch_student_scores(url: str) -> List[Dict[str, Any]]:
    """Fetch student test score records from REST API."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[Warning] Live API unreachable ({e}). Using fallback dataset.")
        return [
            {"student_name": "Aarav", "score": 88},
            {"student_name": "Diya", "score": 94},
            {"student_name": "Kabir", "score": 76},
            {"student_name": "Meera", "score": 85},
            {"student_name": "Rohan", "score": 91},
        ]


def process_and_visualize(records: List[Dict[str, Any]], output_file: str = "student_scores_chart.png") -> float:
    """Calculate mean score and plot a bar chart with an average threshold line."""
    valid_records = [
        (r["student_name"], float(r["score"]))
        for r in records
        if "student_name" in r and isinstance(r.get("score"), (int, float))
    ]

    if not valid_records:
        raise ValueError("No valid numeric student scores found in dataset.")

    names = [item[0] for item in valid_records]
    scores = [item[1] for item in valid_records]
    avg_score = sum(scores) / len(scores)

    print(f"Total Students: {len(scores)} | Average Score: {avg_score:.2f}")

    # Visualization
    plt.figure(figsize=(9, 5))
    bars = plt.bar(names, scores, color="#2b5c8f", edgecolor="black", width=0.55)
    plt.axhline(avg_score, color="#d9534f", linestyle="--", linewidth=1.5, label=f"Class Average ({avg_score:.2f})")

    # Annotate bar values
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2.0, height + 1, f"{height:.1f}", ha="center", va="bottom", fontsize=9)

    plt.title("Student Test Scores vs. Class Average", fontsize=13, fontweight="bold")
    plt.xlabel("Student Name")
    plt.ylabel("Score")
    plt.ylim(0, 110)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_file, dpi=150)
    plt.show()

    return avg_score


if __name__ == "__main__":
    data = fetch_student_scores(SCORES_API_URL)
    process_and_visualize(data)