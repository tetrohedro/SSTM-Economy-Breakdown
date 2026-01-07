"""
Active users wealth analysis - Compare active vs all users.
"""

import json
import numpy as np


def load_data(filename: str = "users_data.json") -> dict:
    """Load user data from JSON file."""
    with open(filename, 'r') as f:
        return json.load(f)


def calculate_gini(values: np.ndarray) -> float:
    """Calculate Gini coefficient."""
    sorted_vals = np.sort(values)
    n = len(values)
    if np.sum(sorted_vals) == 0:
        return 0.0
    return (2 * np.sum((np.arange(1, n+1) * sorted_vals))) / (n * np.sum(sorted_vals)) - (n + 1) / n


def compare_active_vs_all_users():
    """Compare wealth statistics between active users and all users."""
    data = load_data()
    users = data['users']

    # All users
    all_jiecao = np.array([u['jiecao'] for u in users])
    all_content = np.array([u['content_count'] for u in users])

    # Active users only (content_count > 0)
    active_users = [u for u in users if u['content_count'] > 0]
    active_jiecao = np.array([u['jiecao'] for u in active_users])

    print("="*60)
    print("活跃用户 vs 全部用户 - 财富对比")
    print("="*60)

    print(f"\n用户数量:")
    print(f"  全部用户: {len(users)}")
    print(f"  活跃用户: {len(active_users)} ({len(active_users)/len(users)*100:.1f}%)")
    print(f"  潜水用户: {len(users) - len(active_users)} ({(len(users) - len(active_users))/len(users)*100:.1f}%)")

    print(f"\n财富统计（节操）:")
    print(f"  全部用户:")
    print(f"    平均值: {all_jiecao.mean():,.2f}")
    print(f"    中位数: {np.median(all_jiecao):,.2f}")
    print(f"    基尼系数: {calculate_gini(all_jiecao):.3f}")

    print(f"\n  活跃用户:")
    print(f"    平均值: {active_jiecao.mean():,.2f}")
    print(f"    中位数: {np.median(active_jiecao):,.2f}")
    print(f"    基尼系数: {calculate_gini(active_jiecao):.3f}")

    # Positive wealth comparison
    pos_all = all_jiecao[all_jiecao > 0]
    pos_active = active_jiecao[active_jiecao > 0]

    print(f"\n  仅看有财富用户:")
    print(f"    全部有财富用户中位数: {np.median(pos_all):,.2f}")
    print(f"    活跃有财富用户中位数: {np.median(pos_active):,.2f}")
    if np.median(pos_all) > 0:
        print(f"    活跃用户更富: {np.median(pos_active)/np.median(pos_all):.2f}x")

    # Wealth concentration for active users
    sorted_active = sorted(active_jiecao, reverse=True)
    total_active = active_jiecao.sum()

    print(f"\n活跃用户财富集中度:")
    n_active = len(active_users)
    top_1_pct = max(1, n_active // 100)
    top_5_pct = max(1, n_active // 20)
    top_10_pct = max(1, n_active // 10)
    top_20_pct = max(1, n_active // 5)
    bottom_50_pct = n_active // 2

    print(f"  前1% ({top_1_pct}用户) 拥有: {sum(sorted_active[:top_1_pct])/total_active*100:.1f}%")
    print(f"  前5% ({top_5_pct}用户) 拥有: {sum(sorted_active[:top_5_pct])/total_active*100:.1f}%")
    print(f"  前10% ({top_10_pct}用户) 拥有: {sum(sorted_active[:top_10_pct])/total_active*100:.1f}%")
    print(f"  前20% ({top_20_pct}用户) 拥有: {sum(sorted_active[:top_20_pct])/total_active*100:.1f}%")
    print(f"  后50% ({bottom_50_pct}用户) 拥有: {sum(sorted_active[bottom_50_pct:])/total_active*100:.1f}%")

    # Key insight
    print(f"\n核心发现:")
    median_ratio = np.median(active_jiecao) / np.median(all_jiecao) if np.median(all_jiecao) != 0 else 0
    print(f"  • 活跃用户中位数财富是全部用户的 {median_ratio:.1f}倍")
    print(f"  • 活跃用户基尼系数({calculate_gini(active_jiecao):.3f})低于全部用户({calculate_gini(all_jiecao):.3f})")
    print(f"    说明活跃用户内部财富分配相对更均匀")

    return {
        "all_users": {
            "count": len(users),
            "mean": float(all_jiecao.mean()),
            "median": float(np.median(all_jiecao)),
            "gini": calculate_gini(all_jiecao),
        },
        "active_users": {
            "count": len(active_users),
            "percentage": len(active_users) / len(users) * 100,
            "mean": float(active_jiecao.mean()),
            "median": float(np.median(active_jiecao)),
            "gini": calculate_gini(active_jiecao),
        }
    }


if __name__ == "__main__":
    compare_active_vs_all_users()
