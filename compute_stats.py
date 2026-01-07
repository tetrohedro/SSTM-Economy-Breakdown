"""
Compute summary statistics for forum user data.
"""

import json
import numpy as np


def load_data(filename: str = "users_data.json") -> dict:
    """Load user data from JSON file."""
    with open(filename, 'r') as f:
        return json.load(f)


def calculate_gini(values: np.ndarray) -> float:
    """Calculate Gini coefficient for an array of values."""
    sorted_vals = np.sort(values)
    n = len(values)
    if np.sum(sorted_vals) == 0:
        return 0.0
    return (2 * np.sum((np.arange(1, n+1) * sorted_vals))) / (n * np.sum(sorted_vals)) - (n + 1) / n


def compute_field_stats(name: str, values: list) -> dict:
    """Compute comprehensive statistics for a single field."""
    arr = np.array(values)
    non_zero = arr[arr > 0]

    stats = {
        "name": name,
        "count": len(arr),
        "non_zero_count": len(non_zero),
        "non_zero_pct": len(non_zero) / len(arr) * 100,
        "sum": float(arr.sum()),
        "mean": float(arr.mean()),
        "median": float(np.median(arr)),
        "std_dev": float(arr.std()),
        "min": float(arr.min()),
        "max": float(arr.max()),
        "percentile_25": float(np.percentile(arr, 25)),
        "percentile_50": float(np.percentile(arr, 50)),
        "percentile_75": float(np.percentile(arr, 75)),
        "percentile_90": float(np.percentile(arr, 90)),
        "percentile_95": float(np.percentile(arr, 95)),
        "percentile_99": float(np.percentile(arr, 99)),
        "gini": calculate_gini(arr),
    }
    return stats


def print_field_stats(stats: dict):
    """Pretty print statistics for a field."""
    print(f"\n{'='*60}")
    print(f"{stats['name']}")
    print(f"{'='*60}")
    print(f"  Count: {stats['count']}")
    print(f"  Non-zero count: {stats['non_zero_count']} ({stats['non_zero_pct']:.1f}%)")
    print(f"  Sum: {stats['sum']:,.2f}")
    print(f"  Mean: {stats['mean']:,.2f}")
    print(f"  Median: {stats['median']:,.2f}")
    print(f"  Std Dev: {stats['std_dev']:,.2f}")
    print(f"  Min: {stats['min']:,.2f}")
    print(f"  Max: {stats['max']:,.2f}")
    print(f"  25th percentile: {stats['percentile_25']:,.2f}")
    print(f"  50th percentile: {stats['percentile_50']:,.2f}")
    print(f"  75th percentile: {stats['percentile_75']:,.2f}")
    print(f"  90th percentile: {stats['percentile_90']:,.2f}")
    print(f"  95th percentile: {stats['percentile_95']:,.2f}")
    print(f"  99th percentile: {stats['percentile_99']:,.2f}")
    print(f"  Gini coefficient: {stats['gini']:.3f}")


def compute_wealth_concentration(jiecao: list) -> dict:
    """Compute wealth concentration metrics."""
    sorted_jiecao = sorted(jiecao, reverse=True)
    total = sum(jiecao)
    n = len(jiecao)

    if total == 0:
        return {
            "top_1_user_pct": 0,
            "top_1_pct_share": 0,
            "top_5_pct_share": 0,
            "top_10_pct_share": 0,
            "top_20_pct_share": 0,
            "bottom_50_pct_share": 0,
        }

    return {
        "top_1_user_pct": sorted_jiecao[0] / total * 100,
        "top_1_pct_share": sum(sorted_jiecao[:max(1, n//100)]) / total * 100,
        "top_5_pct_share": sum(sorted_jiecao[:max(1, n//20)]) / total * 100,
        "top_10_pct_share": sum(sorted_jiecao[:max(1, n//10)]) / total * 100,
        "top_20_pct_share": sum(sorted_jiecao[:max(1, n//5)]) / total * 100,
        "bottom_50_pct_share": sum(sorted_jiecao[n//2:]) / total * 100,
    }


def compute_content_concentration(content_count: list) -> dict:
    """Compute content concentration metrics (posting activity inequality)."""
    sorted_content = sorted(content_count, reverse=True)
    total = sum(content_count)
    n = len(content_count)

    if total == 0:
        return {
            "top_1_user_pct": 0,
            "top_1_pct_share": 0,
            "top_5_pct_share": 0,
            "top_10_pct_share": 0,
            "top_20_pct_share": 0,
            "bottom_50_pct_share": 0,
        }

    return {
        "top_1_user_pct": sorted_content[0] / total * 100,
        "top_1_pct_share": sum(sorted_content[:max(1, n//100)]) / total * 100,
        "top_5_pct_share": sum(sorted_content[:max(1, n//20)]) / total * 100,
        "top_10_pct_share": sum(sorted_content[:max(1, n//10)]) / total * 100,
        "top_20_pct_share": sum(sorted_content[:max(1, n//5)]) / total * 100,
        "bottom_50_pct_share": sum(sorted_content[n//2:]) / total * 100,
    }


def compute_user_segments(users: list) -> dict:
    """Compute user segment breakdown."""
    jiecao = [u['jiecao'] for u in users]
    content = [u['content_count'] for u in users]
    n = len(users)

    return {
        "total_users": n,
        "with_jiecao_positive": sum(1 for j in jiecao if j > 0),
        "with_jiecao_zero": sum(1 for j in jiecao if j == 0),
        "with_jiecao_negative": sum(1 for j in jiecao if j < 0),
        "with_content": sum(1 for c in content if c > 0),
        "jiecao_segments": {
            "negative": sum(1 for j in jiecao if j < 0),
            "zero": sum(1 for j in jiecao if j == 0),
            "low_1_100": sum(1 for j in jiecao if 0 < j <= 100),
            "medium_101_1000": sum(1 for j in jiecao if 100 < j <= 1000),
            "high_1001_10000": sum(1 for j in jiecao if 1000 < j <= 10000),
            "whale_10000_plus": sum(1 for j in jiecao if j > 10000),
        }
    }


def get_top_users(users: list, field: str, n: int = 5) -> list:
    """Get top N users by a specific field."""
    sorted_users = sorted(users, key=lambda x: x[field], reverse=True)
    return [
        {
            "rank": i + 1,
            "username": u['username'],
            "user_id": u['user_id'],
            "value": u[field],
        }
        for i, u in enumerate(sorted_users[:n])
    ]


def get_negative_jiecao_users(users: list) -> list:
    """Get users with negative jiecao."""
    return [
        {
            "username": u['username'],
            "user_id": u['user_id'],
            "jiecao": u['jiecao'],
        }
        for u in users if u['jiecao'] < 0
    ]


def compute_active_users_stats(users: list) -> dict:
    """Compute wealth statistics for active users only (content_count > 0)."""
    active_users = [u for u in users if u['content_count'] > 0]

    if not active_users:
        return {
            "count": 0,
            "jiecao_stats": {},
            "wealth_concentration": {},
        }

    active_jiecao = [u['jiecao'] for u in active_users]

    return {
        "count": len(active_users),
        "percentage": len(active_users) / len(users) * 100,
        "jiecao_stats": compute_field_stats("节操 (Active Users Only)", active_jiecao),
        "wealth_concentration": compute_wealth_concentration(active_jiecao),
    }


def compute_all_stats(data: dict) -> dict:
    """Compute all statistics and return as a dictionary."""
    users = data['users']

    # Extract fields
    fields = {
        "jiecao": ("节操 (Jiecao - Main Currency)", [u['jiecao'] for u in users]),
        "content_count": ("内容数 (Content Count)", [u['content_count'] for u in users]),
        "fuyuan": ("福缘 (Fuyuan - Fortune)", [u['fuyuan'] for u in users]),
        "feathers": ("羽毛 (Feathers)", [u['feathers'] for u in users]),
        "jiecao_bank": ("节操值 (Jiecao Bank)", [u['jiecao_bank'] for u in users]),
        "days_won": ("赢得天数 (Days Won)", [u['days_won'] for u in users]),
    }

    # Compute stats for each field
    field_stats = {
        key: compute_field_stats(name, values)
        for key, (name, values) in fields.items()
    }

    # Compute additional insights
    jiecao = [u['jiecao'] for u in users]
    content_count = [u['content_count'] for u in users]

    return {
        "metadata": {
            "total_users": len(users),
            "collected_at": data.get('collected_at', 'unknown'),
        },
        "field_stats": field_stats,
        "wealth_concentration": compute_wealth_concentration(jiecao),
        "content_concentration": compute_content_concentration(content_count),
        "active_users_wealth": compute_active_users_stats(users),
        "user_segments": compute_user_segments(users),
        "top_users": {
            "by_jiecao": get_top_users(users, 'jiecao', 5),
            "by_content": get_top_users(users, 'content_count', 5),
        },
        "negative_jiecao_users": get_negative_jiecao_users(users),
    }


def print_all_stats(all_stats: dict):
    """Pretty print all statistics."""
    print(f"Total users in dataset: {all_stats['metadata']['total_users']}")

    # Print field stats
    for key, stats in all_stats['field_stats'].items():
        print_field_stats(stats)

    # Print key insights
    print(f"\n{'='*60}")
    print("KEY INSIGHTS")
    print(f"{'='*60}")

    segments = all_stats['user_segments']
    n = segments['total_users']
    print(f"  Users with jiecao > 0: {segments['with_jiecao_positive']} ({segments['with_jiecao_positive']/n*100:.1f}%)")
    print(f"  Users with content > 0: {segments['with_content']} ({segments['with_content']/n*100:.1f}%)")

    # Print wealth concentration
    wc = all_stats['wealth_concentration']
    print(f"\n  Wealth Concentration (节操):")
    print(f"    Top 1 user holds: {wc['top_1_user_pct']:.1f}% of total jiecao")
    print(f"    Top 1% hold: {wc['top_1_pct_share']:.1f}% of total jiecao")
    print(f"    Top 5% hold: {wc['top_5_pct_share']:.1f}% of total jiecao")
    print(f"    Top 10% hold: {wc['top_10_pct_share']:.1f}% of total jiecao")
    print(f"    Top 20% hold: {wc['top_20_pct_share']:.1f}% of total jiecao")
    print(f"    Bottom 50% hold: {wc['bottom_50_pct_share']:.1f}% of total jiecao")

    # Print content concentration
    cc = all_stats['content_concentration']
    print(f"\n  Content Concentration (内容数):")
    print(f"    Top 1 user contributes: {cc['top_1_user_pct']:.1f}% of total content")
    print(f"    Top 1% contribute: {cc['top_1_pct_share']:.1f}% of total content")
    print(f"    Top 5% contribute: {cc['top_5_pct_share']:.1f}% of total content")
    print(f"    Top 10% contribute: {cc['top_10_pct_share']:.1f}% of total content")
    print(f"    Top 20% contribute: {cc['top_20_pct_share']:.1f}% of total content")
    print(f"    Bottom 50% contribute: {cc['bottom_50_pct_share']:.1f}% of total content")

    # Print active users wealth
    au = all_stats['active_users_wealth']
    print(f"\n  Active Users Wealth (content > 0):")
    print(f"    Active users: {au['count']} ({au['percentage']:.1f}%)")
    if au['jiecao_stats']:
        print(f"    Mean 节操: {au['jiecao_stats']['mean']:,.2f}")
        print(f"    Median 节操: {au['jiecao_stats']['median']:,.2f}")
        print(f"    Gini: {au['jiecao_stats']['gini']:.3f}")
        auw = au['wealth_concentration']
        print(f"    Top 1% hold: {auw['top_1_pct_share']:.1f}% of active users' wealth")
        print(f"    Top 5% hold: {auw['top_5_pct_share']:.1f}% of active users' wealth")
        print(f"    Top 10% hold: {auw['top_10_pct_share']:.1f}% of active users' wealth")

    # Top users
    print(f"\n  Top 5 Richest Users:")
    for u in all_stats['top_users']['by_jiecao']:
        print(f"    {u['rank']}. {u['username']}: {u['value']:,.2f} 节操 (ID: {u['user_id']})")

    print(f"\n  Top 5 Most Active Users:")
    for u in all_stats['top_users']['by_content']:
        print(f"    {u['rank']}. {u['username']}: {u['value']:,} posts (ID: {u['user_id']})")

    # Negative jiecao users
    neg_users = all_stats['negative_jiecao_users']
    print(f"\n  Users with negative jiecao: {len(neg_users)}")
    for u in neg_users[:5]:
        print(f"    - {u['username']}: {u['jiecao']:,.2f} 节操")


def save_stats_to_json(all_stats: dict, filename: str = "stats_summary.json"):
    """Save computed statistics to a JSON file."""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(all_stats, f, ensure_ascii=False, indent=2)
    print(f"\nStatistics saved to {filename}")


def main():
    """Main function to compute and display all statistics."""
    # Load data
    data = load_data("users_data.json")

    # Compute all statistics
    all_stats = compute_all_stats(data)

    # Print to console
    print_all_stats(all_stats)

    # Save to JSON
    save_stats_to_json(all_stats)

    return all_stats


if __name__ == "__main__":
    main()
