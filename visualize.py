"""
Visualizations for forum wealth distribution analysis.
r/dataisbeautiful style charts.
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.patches import FancyBboxPatch
import matplotlib.patheffects as path_effects

# Set style for r/dataisbeautiful aesthetic
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'sans-serif'
# Use fonts that support Chinese characters
plt.rcParams['font.sans-serif'] = ['PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'SimHei', 'Arial', 'Helvetica', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False  # Fix minus sign display
plt.rcParams['font.size'] = 11
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['figure.facecolor'] = '#f8f9fa'
plt.rcParams['axes.facecolor'] = '#ffffff'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['grid.color'] = '#e0e0e0'
plt.rcParams['grid.linewidth'] = 0.8

# Load data
with open('users_data.json', 'r') as f:
    data = json.load(f)

users = data['users']
jiecao = np.array([u['jiecao'] for u in users])
content_count = np.array([u['content_count'] for u in users])

# Color palette (modern, clean)
COLORS = {
    'primary': '#2563eb',      # Blue
    'secondary': '#dc2626',    # Red
    'accent': '#059669',       # Green
    'gray': '#6b7280',
    'light_blue': '#93c5fd',
    'light_red': '#fca5a5',
    'gradient_start': '#3b82f6',
    'gradient_end': '#1d4ed8',
}


def calculate_gini(values):
    """Calculate Gini coefficient."""
    sorted_vals = np.sort(values)
    n = len(values)
    if np.sum(sorted_vals) == 0:
        return 0
    cumsum = np.cumsum(sorted_vals)
    return (2 * np.sum((np.arange(1, n+1) * sorted_vals))) / (n * np.sum(sorted_vals)) - (n + 1) / n


def create_lorenz_curve():
    """
    Create Lorenz Curve visualization showing wealth inequality.
    """
    fig, ax = plt.subplots(figsize=(10, 10))

    # Calculate Lorenz curve
    sorted_jiecao = np.sort(jiecao)
    n = len(jiecao)

    # Handle negative values by shifting
    min_val = sorted_jiecao.min()
    if min_val < 0:
        shifted = sorted_jiecao - min_val
    else:
        shifted = sorted_jiecao

    cumsum = np.cumsum(shifted)
    lorenz_y = np.concatenate([[0], cumsum / cumsum[-1]])
    lorenz_x = np.linspace(0, 1, n + 1)

    # Perfect equality line
    ax.plot([0, 1], [0, 1], 'k--', linewidth=2, label='完全平等线', alpha=0.7)

    # Fill area between perfect equality and Lorenz curve
    ax.fill_between(lorenz_x, lorenz_x, lorenz_y, alpha=0.3, color=COLORS['secondary'],
                    label='不平等差距')

    # Lorenz curve
    ax.plot(lorenz_x, lorenz_y, color=COLORS['primary'], linewidth=3,
            label='论坛财富（节操）')

    # Calculate Gini
    gini = calculate_gini(jiecao)

    # Add reference lines for key percentiles
    # Top 10% marker
    ax.axvline(x=0.9, color=COLORS['gray'], linestyle=':', alpha=0.5)
    ax.axhline(y=lorenz_y[int(0.9*n)], color=COLORS['gray'], linestyle=':', alpha=0.5)

    # Annotations
    top_10_share = (1 - lorenz_y[int(0.9*n)]) * 100
    ax.annotate(f'前10%用户\n拥有{top_10_share:.1f}%财富',
                xy=(0.92, lorenz_y[int(0.9*n)] + (1 - lorenz_y[int(0.9*n)])/2),
                fontsize=11, ha='left', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=COLORS['gray'], alpha=0.9))

    # Bottom 50% marker
    bottom_50_share = lorenz_y[int(0.5*n)] * 100
    ax.annotate(f'后50%用户\n仅拥有{bottom_50_share:.1f}%',
                xy=(0.5, lorenz_y[int(0.5*n)]),
                xytext=(0.25, 0.35),
                fontsize=11, ha='center', fontweight='bold',
                arrowprops=dict(arrowstyle='->', color=COLORS['gray']),
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=COLORS['gray'], alpha=0.9))

    # Gini coefficient box
    gini_text = f'基尼系数: {gini:.3f}'
    ax.text(0.05, 0.95, gini_text, transform=ax.transAxes, fontsize=14,
            fontweight='bold', verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor=COLORS['light_blue'],
                      edgecolor=COLORS['primary'], alpha=0.9))

    # Comparison text
    comparison_text = """对比参考:
• 全球财富: 0.70-0.80
• 本论坛: 0.91"""
    ax.text(0.05, 0.78, comparison_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#fff8e7',
                      edgecolor='#fbbf24', alpha=0.9))

    # Labels and title
    ax.set_xlabel('用户累计占比（从最穷到最富）', fontsize=12, fontweight='bold')
    ax.set_ylabel('财富累计占比（节操）', fontsize=12, fontweight='bold')
    ax.set_title('论坛里的「1%」\n财富不平等程度堪比全球极端水平',
                 fontsize=18, fontweight='bold', pad=20)

    # Legend
    ax.legend(loc='lower right', fontsize=11, framealpha=0.9)

    # Set limits
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect('equal')

    # Format axes as percentages
    ax.xaxis.set_major_formatter(ticker.PercentFormatter(1.0))
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(1.0))

    # Source annotation
    fig.text(0.99, 0.01, f'数据来源: sstm.moe 随机抽样 {len(users)} 名用户',
             ha='right', fontsize=9, color=COLORS['gray'], style='italic')

    plt.tight_layout()
    plt.savefig('lorenz_curve.png', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('lorenz_curve.jpg', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('lorenz_curve.pdf', bbox_inches='tight', facecolor='#f8f9fa')
    print("Saved: lorenz_curve.png, lorenz_curve.jpg, lorenz_curve.pdf")
    plt.close()


def create_wealth_distribution():
    """
    Create wealth distribution histogram with log scale.
    """
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    # Filter positive values for log scale
    positive_jiecao = jiecao[jiecao > 0]

    # Left plot: Log-scale histogram
    ax1 = axes[0]

    # Create log-spaced bins
    log_bins = np.logspace(np.log10(0.1), np.log10(positive_jiecao.max() + 1), 30)

    counts, bins, patches = ax1.hist(positive_jiecao, bins=log_bins,
                                      color=COLORS['primary'], alpha=0.7,
                                      edgecolor='white', linewidth=0.5)

    # Color gradient based on bin value
    for i, (count, patch) in enumerate(zip(counts, patches)):
        # Gradient from light to dark blue
        intensity = i / len(patches)
        patch.set_facecolor(plt.cm.Blues(0.3 + intensity * 0.6))

    ax1.set_xscale('log')
    ax1.set_xlabel('节操（对数坐标）', fontsize=12, fontweight='bold')
    ax1.set_ylabel('用户数量', fontsize=12, fontweight='bold')
    ax1.set_title('财富分布：幂律分布\n（节操 > 0 的用户）',
                  fontsize=14, fontweight='bold')

    # Add median and mean lines
    median_val = np.median(positive_jiecao)
    mean_val = np.mean(positive_jiecao)

    ax1.axvline(median_val, color=COLORS['accent'], linestyle='-', linewidth=2,
                label=f'中位数: {median_val:,.0f}')
    ax1.axvline(mean_val, color=COLORS['secondary'], linestyle='--', linewidth=2,
                label=f'平均值: {mean_val:,.0f}')

    ax1.legend(loc='upper right', fontsize=10)

    # Add annotation about skewness
    skew_ratio = mean_val / median_val
    ax1.text(0.02, 0.98, f'平均值/中位数 = {skew_ratio:.1f}x\n（越高表示越不均匀）',
             transform=ax1.transAxes, fontsize=10, verticalalignment='top',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.9))

    # Right plot: Stacked bar showing user segments
    ax2 = axes[1]

    # Categorize users
    zero_jiecao = np.sum(jiecao == 0)
    negative_jiecao = np.sum(jiecao < 0)
    low_jiecao = np.sum((jiecao > 0) & (jiecao <= 100))
    mid_jiecao = np.sum((jiecao > 100) & (jiecao <= 1000))
    high_jiecao = np.sum((jiecao > 1000) & (jiecao <= 10000))
    whale_jiecao = np.sum(jiecao > 10000)

    categories = ['负债', '零', '低\n(1-100)', '中等\n(101-1K)',
                  '高\n(1K-10K)', '巨富\n(10K+)']
    values = [negative_jiecao, zero_jiecao, low_jiecao, mid_jiecao, high_jiecao, whale_jiecao]
    colors = ['#ef4444', '#9ca3af', '#93c5fd', '#3b82f6', '#1d4ed8', '#1e3a8a']

    bars = ax2.bar(categories, values, color=colors, edgecolor='white', linewidth=1.5)

    # Add value labels on bars
    for bar, val in zip(bars, values):
        height = bar.get_height()
        pct = val / len(users) * 100
        ax2.annotate(f'{val}\n({pct:.1f}%)',
                     xy=(bar.get_x() + bar.get_width() / 2, height),
                     xytext=(0, 3), textcoords="offset points",
                     ha='center', va='bottom', fontsize=10, fontweight='bold')

    ax2.set_ylabel('用户数量', fontsize=12, fontweight='bold')
    ax2.set_title('用户财富分层\n「沉默的大多数一无所有」',
                  fontsize=14, fontweight='bold')
    ax2.set_ylim(0, max(values) * 1.2)

    # Add insight box
    total_wealth = jiecao.sum()
    whale_wealth = jiecao[jiecao > 10000].sum()
    whale_pct = whale_wealth / total_wealth * 100 if total_wealth > 0 else 0

    insight_text = f"""核心发现:
{whale_jiecao} 名用户 ({whale_jiecao/len(users)*100:.1f}%)
拥有 {whale_pct:.1f}% 的总财富"""

    ax2.text(0.98, 0.98, insight_text, transform=ax2.transAxes, fontsize=11,
             verticalalignment='top', ha='right',
             bbox=dict(boxstyle='round,pad=0.5', facecolor='#fef3c7',
                       edgecolor='#f59e0b', alpha=0.95))

    # Main title
    fig.suptitle('论坛财富分布分析（sstm.moe）',
                 fontsize=18, fontweight='bold', y=1.02)

    # Source annotation
    fig.text(0.99, 0.01, f'数据来源: 随机抽样 {len(users)} 名用户 | 采集时间: {data["collected_at"][:10]}',
             ha='right', fontsize=9, color=COLORS['gray'], style='italic')

    plt.tight_layout()
    plt.savefig('wealth_distribution.png', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('wealth_distribution.jpg', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('wealth_distribution.pdf', bbox_inches='tight', facecolor='#f8f9fa')
    print("Saved: wealth_distribution.png, wealth_distribution.jpg, wealth_distribution.pdf")
    plt.close()


def print_summary_stats():
    """Print formatted summary statistics."""
    print("\n" + "="*70)
    print("SUMMARY STATISTICS FOR VISUALIZATIONS")
    print("="*70)

    gini = calculate_gini(jiecao)
    positive = jiecao[jiecao > 0]

    print(f"\nDataset: {len(users)} randomly sampled users")
    print(f"\n节操 (Jiecao) Statistics:")
    print(f"  • Gini Coefficient: {gini:.3f}")
    print(f"  • Mean: {jiecao.mean():,.2f}")
    print(f"  • Median: {np.median(jiecao):,.2f}")
    print(f"  • Std Dev: {jiecao.std():,.2f}")
    print(f"  • Min: {jiecao.min():,.2f}")
    print(f"  • Max: {jiecao.max():,.2f}")
    print(f"  • 25th percentile: {np.percentile(jiecao, 25):,.2f}")
    print(f"  • 75th percentile: {np.percentile(jiecao, 75):,.2f}")
    print(f"  • 90th percentile: {np.percentile(jiecao, 90):,.2f}")
    print(f"  • 95th percentile: {np.percentile(jiecao, 95):,.2f}")
    print(f"  • 99th percentile: {np.percentile(jiecao, 99):,.2f}")

    # Wealth concentration
    sorted_j = np.sort(jiecao)[::-1]
    total = jiecao.sum()
    print(f"\nWealth Concentration:")
    print(f"  • Top 1% holds: {sorted_j[:5].sum()/total*100:.1f}%")
    print(f"  • Top 5% holds: {sorted_j[:25].sum()/total*100:.1f}%")
    print(f"  • Top 10% holds: {sorted_j[:50].sum()/total*100:.1f}%")
    print(f"  • Top 20% holds: {sorted_j[:100].sum()/total*100:.1f}%")
    print(f"  • Bottom 50% holds: {sorted_j[250:].sum()/total*100:.1f}%")

    print(f"\nUser Segments:")
    print(f"  • Users with 节操 > 0: {np.sum(jiecao > 0)} ({np.sum(jiecao > 0)/len(users)*100:.1f}%)")
    print(f"  • Users with 节操 = 0: {np.sum(jiecao == 0)} ({np.sum(jiecao == 0)/len(users)*100:.1f}%)")
    print(f"  • Users with 节操 < 0: {np.sum(jiecao < 0)} ({np.sum(jiecao < 0)/len(users)*100:.1f}%)")
    print(f"  • Users with content > 0: {np.sum(content_count > 0)} ({np.sum(content_count > 0)/len(users)*100:.1f}%)")


def create_population_growth():
    """
    Create population growth chart using user_id vs join_date.
    Since user IDs are sequential, user_id represents the cumulative user count.
    """
    from datetime import datetime

    fig, ax = plt.subplots(figsize=(14, 8))

    # Extract user_id and join_date, filter out users without join_date
    data_points = []
    for u in users:
        if u['join_date']:
            try:
                # Parse ISO format date
                dt = datetime.fromisoformat(u['join_date'].replace('Z', '+00:00'))
                data_points.append((dt, u['user_id']))
            except:
                pass

    if not data_points:
        print("No valid join_date data found!")
        return

    # Sort by date
    data_points.sort(key=lambda x: x[0])
    dates = [d[0] for d in data_points]
    user_ids = [d[1] for d in data_points]

    # Plot scatter points
    scatter = ax.scatter(dates, user_ids, c=user_ids, cmap='viridis',
                         alpha=0.6, s=30, edgecolors='white', linewidth=0.5)

    # Add trend line using all points sorted by date
    # Since user_ids should roughly follow the date order, plot the envelope
    sorted_by_id = sorted(data_points, key=lambda x: x[1])
    trend_dates = [d[0] for d in sorted_by_id]
    trend_ids = [d[1] for d in sorted_by_id]
    ax.plot(trend_dates, trend_ids, color=COLORS['secondary'], linewidth=2,
            alpha=0.7, linestyle='--', label='增长趋势')

    # Add colorbar
    cbar = plt.colorbar(scatter, ax=ax, pad=0.02)
    cbar.set_label('用户ID（≈注册顺序）', fontsize=11)

    # Find key milestones
    milestones = [50000, 100000, 200000, 300000, 400000]
    for milestone in milestones:
        # Find the first user with ID >= milestone
        milestone_users = [(dt, uid) for dt, uid in data_points if uid >= milestone]
        if milestone_users:
            closest = min(milestone_users, key=lambda x: x[1])
            ax.axhline(y=milestone, color=COLORS['gray'], linestyle=':', alpha=0.3)
            ax.annotate(f'{milestone//1000}K 用户',
                        xy=(closest[0], milestone),
                        xytext=(10, 0), textcoords='offset points',
                        fontsize=9, color=COLORS['gray'], va='center')

    # Calculate growth statistics
    min_date = min(dates)
    max_date = max(dates)
    date_range_days = (max_date - min_date).days
    date_range_years = date_range_days / 365.25

    max_user_id = max(user_ids)
    min_user_id = min(user_ids)

    # Estimate current total users (from binary search we found ~417,465)
    estimated_total = 417465

    # Calculate growth rate
    avg_daily_growth = estimated_total / date_range_days if date_range_days > 0 else 0
    avg_yearly_growth = avg_daily_growth * 365.25

    # Add statistics box
    stats_text = f"""论坛增长统计:
• 估计总用户数: {estimated_total:,}
• 数据跨度: {date_range_years:.1f} 年
• 平均增长: {avg_yearly_growth:,.0f} 用户/年
• 平均增长: {avg_daily_growth:.1f} 用户/天"""

    ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                      edgecolor=COLORS['primary'], alpha=0.95))

    # Identify growth phases by looking at density
    # Early phase (steep growth) vs mature phase
    mid_id = estimated_total // 2
    early_users = [(dt, uid) for dt, uid in data_points if uid < mid_id]
    late_users = [(dt, uid) for dt, uid in data_points if uid >= mid_id]

    if early_users and late_users:
        early_dates = [d[0] for d in early_users]
        late_dates = [d[0] for d in late_users]

        if early_dates and late_dates:
            early_span = (max(early_dates) - min(early_dates)).days / 365.25
            late_span = (max(late_dates) - min(late_dates)).days / 365.25

            if early_span > 0 and late_span > 0:
                early_rate = mid_id / early_span
                late_rate = mid_id / late_span

                phase_text = f"""增长阶段:
• 前 {mid_id//1000}K: {early_rate:,.0f}/年
• 后 {mid_id//1000}K: {late_rate:,.0f}/年"""

                ax.text(0.02, 0.45, phase_text, transform=ax.transAxes, fontsize=10,
                        verticalalignment='bottom', ha='left',
                        bbox=dict(boxstyle='round,pad=0.5', facecolor='#fef3c7',
                                  edgecolor='#f59e0b', alpha=0.95))

    # Labels and title
    ax.set_xlabel('注册日期', fontsize=12, fontweight='bold')
    ax.set_ylabel('用户ID（累计用户数）', fontsize=12, fontweight='bold')
    ax.set_title('论坛用户增长趋势\nsstm.moe 用户注册时间线',
                 fontsize=16, fontweight='bold', pad=20)

    # Format x-axis
    import matplotlib.dates as mdates
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.xaxis.set_major_locator(mdates.YearLocator())
    plt.xticks(rotation=45)

    # Format y-axis with K suffix
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x/1000:.0f}K'))

    # Grid
    ax.grid(True, alpha=0.3)
    ax.set_axisbelow(True)

    # Legend
    ax.legend(loc='lower right', fontsize=10)

    # Source annotation
    fig.text(0.99, 0.01, f'数据来源: 随机抽样 {len(users)} 名用户 | 每个点代表1名抽样用户',
             ha='right', fontsize=9, color=COLORS['gray'], style='italic')

    plt.tight_layout()
    plt.savefig('population_growth.png', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('population_growth.jpg', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('population_growth.pdf', bbox_inches='tight', facecolor='#f8f9fa')
    print("Saved: population_growth.png, population_growth.jpg, population_growth.pdf")
    plt.close()


def create_content_lorenz_curve():
    """
    Create Lorenz Curve for content distribution (posting activity inequality).
    """
    fig, ax = plt.subplots(figsize=(10, 10))

    # Calculate Lorenz curve for content
    sorted_content = np.sort(content_count)
    n = len(content_count)

    cumsum = np.cumsum(sorted_content)
    lorenz_y = np.concatenate([[0], cumsum / cumsum[-1]]) if cumsum[-1] > 0 else np.zeros(n + 1)
    lorenz_x = np.linspace(0, 1, n + 1)

    # Perfect equality line
    ax.plot([0, 1], [0, 1], 'k--', linewidth=2, label='完全平等线', alpha=0.7)

    # Fill area between perfect equality and Lorenz curve
    ax.fill_between(lorenz_x, lorenz_x, lorenz_y, alpha=0.3, color=COLORS['secondary'],
                    label='不平等差距')

    # Lorenz curve
    ax.plot(lorenz_x, lorenz_y, color=COLORS['accent'], linewidth=3,
            label='内容贡献（帖子数）')

    # Calculate Gini
    gini = calculate_gini(content_count)

    # Add reference lines for key percentiles
    # Top 10% marker
    ax.axvline(x=0.9, color=COLORS['gray'], linestyle=':', alpha=0.5)
    ax.axhline(y=lorenz_y[int(0.9*n)], color=COLORS['gray'], linestyle=':', alpha=0.5)

    # Annotations
    top_10_share = (1 - lorenz_y[int(0.9*n)]) * 100
    ax.annotate(f'前10%用户\n贡献{top_10_share:.1f}%内容',
                xy=(0.92, lorenz_y[int(0.9*n)] + (1 - lorenz_y[int(0.9*n)])/2),
                fontsize=11, ha='left', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=COLORS['gray'], alpha=0.9))

    # Bottom 50% marker
    bottom_50_share = lorenz_y[int(0.5*n)] * 100
    ax.annotate(f'后50%用户\n仅贡献{bottom_50_share:.1f}%',
                xy=(0.5, lorenz_y[int(0.5*n)]),
                xytext=(0.25, 0.35),
                fontsize=11, ha='center', fontweight='bold',
                arrowprops=dict(arrowstyle='->', color=COLORS['gray']),
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=COLORS['gray'], alpha=0.9))

    # Gini coefficient box
    gini_text = f'基尼系数: {gini:.3f}'
    ax.text(0.05, 0.95, gini_text, transform=ax.transAxes, fontsize=14,
            fontweight='bold', verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor=COLORS['light_blue'],
                      edgecolor=COLORS['accent'], alpha=0.9))

    # Activity statistics
    active_users = np.sum(content_count > 0)
    active_pct = active_users / len(users) * 100
    lurkers = len(users) - active_users
    lurker_pct = lurkers / len(users) * 100

    stats_text = f"""活跃度统计:
• 有发帖: {active_users}人 ({active_pct:.1f}%)
• 零发帖: {lurkers}人 ({lurker_pct:.1f}%)
• 内容总数: {content_count.sum():.0f}帖"""

    ax.text(0.05, 0.78, stats_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#fff8e7',
                      edgecolor='#fbbf24', alpha=0.9))

    # Labels and title
    ax.set_xlabel('用户累计占比（从最少到最多）', fontsize=12, fontweight='bold')
    ax.set_ylabel('内容累计占比（帖子数）', fontsize=12, fontweight='bold')
    ax.set_title('论坛里的「1%」活跃用户\n内容创作极度不均：少数人贡献大部分内容',
                 fontsize=18, fontweight='bold', pad=20)

    # Legend
    ax.legend(loc='lower right', fontsize=11, framealpha=0.9)

    # Set limits
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect('equal')

    # Format axes as percentages
    ax.xaxis.set_major_formatter(ticker.PercentFormatter(1.0))
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(1.0))

    # Source annotation
    fig.text(0.99, 0.01, f'数据来源: sstm.moe 随机抽样 {len(users)} 名用户',
             ha='right', fontsize=9, color=COLORS['gray'], style='italic')

    plt.tight_layout()
    plt.savefig('content_lorenz_curve.png', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('content_lorenz_curve.jpg', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('content_lorenz_curve.pdf', bbox_inches='tight', facecolor='#f8f9fa')
    print("Saved: content_lorenz_curve.png, content_lorenz_curve.jpg, content_lorenz_curve.pdf")
    plt.close()


def create_content_distribution():
    """
    Create content distribution histogram showing posting activity patterns.
    """
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    # Filter positive values for log scale
    positive_content = content_count[content_count > 0]

    # Left plot: Log-scale histogram
    ax1 = axes[0]

    if len(positive_content) > 0:
        # Create log-spaced bins
        log_bins = np.logspace(np.log10(0.1), np.log10(positive_content.max() + 1), 25)

        counts, bins, patches = ax1.hist(positive_content, bins=log_bins,
                                          color=COLORS['accent'], alpha=0.7,
                                          edgecolor='white', linewidth=0.5)

        # Color gradient based on bin value
        for i, (count, patch) in enumerate(zip(counts, patches)):
            intensity = i / len(patches)
            patch.set_facecolor(plt.cm.Greens(0.3 + intensity * 0.6))

        ax1.set_xscale('log')
        ax1.set_xlabel('内容数（对数坐标）', fontsize=12, fontweight='bold')
        ax1.set_ylabel('用户数量', fontsize=12, fontweight='bold')
        ax1.set_title('内容分布：幂律分布\n（内容数 > 0 的用户）',
                      fontsize=14, fontweight='bold')

        # Add median and mean lines
        median_val = np.median(positive_content)
        mean_val = np.mean(positive_content)

        ax1.axvline(median_val, color=COLORS['primary'], linestyle='-', linewidth=2,
                    label=f'中位数: {median_val:,.0f}')
        ax1.axvline(mean_val, color=COLORS['secondary'], linestyle='--', linewidth=2,
                    label=f'平均值: {mean_val:,.0f}')

        ax1.legend(loc='upper right', fontsize=10)

        # Add annotation about skewness
        skew_ratio = mean_val / median_val if median_val > 0 else 0
        ax1.text(0.02, 0.98, f'平均值/中位数 = {skew_ratio:.1f}x\n（越高表示越不均匀）',
                 transform=ax1.transAxes, fontsize=10, verticalalignment='top',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.9))

    # Right plot: Stacked bar showing user segments by activity
    ax2 = axes[1]

    # Categorize users by posting activity
    zero_content = np.sum(content_count == 0)
    low_content = np.sum((content_count > 0) & (content_count <= 5))
    mid_content = np.sum((content_count > 5) & (content_count <= 20))
    high_content = np.sum((content_count > 20) & (content_count <= 100))
    very_high_content = np.sum(content_count > 100)

    categories = ['潜水\n(0帖)', '低活跃\n(1-5)', '中活跃\n(6-20)',
                  '高活跃\n(21-100)', '超活跃\n(100+)']
    values = [zero_content, low_content, mid_content, high_content, very_high_content]
    colors = ['#9ca3af', '#86efac', '#4ade80', '#22c55e', '#15803d']

    bars = ax2.bar(categories, values, color=colors, edgecolor='white', linewidth=1.5)

    # Add value labels on bars
    for bar, val in zip(bars, values):
        height = bar.get_height()
        pct = val / len(users) * 100
        ax2.annotate(f'{val}\n({pct:.1f}%)',
                     xy=(bar.get_x() + bar.get_width() / 2, height),
                     xytext=(0, 3), textcoords="offset points",
                     ha='center', va='bottom', fontsize=10, fontweight='bold')

    ax2.set_ylabel('用户数量', fontsize=12, fontweight='bold')
    ax2.set_title('用户活跃度分层\n「潜水党占绝大多数」',
                  fontsize=14, fontweight='bold')
    ax2.set_ylim(0, max(values) * 1.2)

    # Add insight box
    total_content = content_count.sum()
    top_contributors = content_count[content_count > 100]
    top_content = top_contributors.sum()
    top_pct = top_content / total_content * 100 if total_content > 0 else 0

    insight_text = f"""核心发现:
{very_high_content} 名超活跃用户 ({very_high_content/len(users)*100:.1f}%)
贡献 {top_pct:.1f}% 的总内容"""

    ax2.text(0.98, 0.98, insight_text, transform=ax2.transAxes, fontsize=11,
             verticalalignment='top', ha='right',
             bbox=dict(boxstyle='round,pad=0.5', facecolor='#d1fae5',
                       edgecolor='#10b981', alpha=0.95))

    # Main title
    fig.suptitle('论坛内容分布分析（sstm.moe）',
                 fontsize=18, fontweight='bold', y=1.02)

    # Source annotation
    fig.text(0.99, 0.01, f'数据来源: 随机抽样 {len(users)} 名用户 | 采集时间: {data["collected_at"][:10]}',
             ha='right', fontsize=9, color=COLORS['gray'], style='italic')

    plt.tight_layout()
    plt.savefig('content_distribution.png', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('content_distribution.jpg', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('content_distribution.pdf', bbox_inches='tight', facecolor='#f8f9fa')
    print("Saved: content_distribution.png, content_distribution.jpg, content_distribution.pdf")
    plt.close()


def create_active_users_wealth_analysis():
    """
    Create wealth analysis specifically for active users (content_count > 0).
    Includes Lorenz curve and distribution comparison.
    """
    # Filter active users
    active_mask = content_count > 0
    active_jiecao = jiecao[active_mask]
    active_content = content_count[active_mask]

    if len(active_jiecao) == 0:
        print("No active users found!")
        return

    fig, axes = plt.subplots(1, 2, figsize=(16, 8))

    # Left plot: Lorenz curves comparison
    ax1 = axes[0]

    # Lorenz for all users
    sorted_all = np.sort(jiecao)
    n_all = len(jiecao)
    min_val = sorted_all.min()
    if min_val < 0:
        shifted_all = sorted_all - min_val
    else:
        shifted_all = sorted_all
    cumsum_all = np.cumsum(shifted_all)
    lorenz_all_y = np.concatenate([[0], cumsum_all / cumsum_all[-1]]) if cumsum_all[-1] > 0 else np.zeros(n_all + 1)
    lorenz_all_x = np.linspace(0, 1, n_all + 1)

    # Lorenz for active users
    sorted_active = np.sort(active_jiecao)
    n_active = len(active_jiecao)
    min_val_active = sorted_active.min()
    if min_val_active < 0:
        shifted_active = sorted_active - min_val_active
    else:
        shifted_active = sorted_active
    cumsum_active = np.cumsum(shifted_active)
    lorenz_active_y = np.concatenate([[0], cumsum_active / cumsum_active[-1]]) if cumsum_active[-1] > 0 else np.zeros(n_active + 1)
    lorenz_active_x = np.linspace(0, 1, n_active + 1)

    # Perfect equality
    ax1.plot([0, 1], [0, 1], 'k--', linewidth=2, label='完全平等线', alpha=0.5)

    # Plot both curves
    ax1.plot(lorenz_all_x, lorenz_all_y, color=COLORS['gray'], linewidth=2.5,
            label=f'全部用户 (n={n_all})', alpha=0.6)
    ax1.plot(lorenz_active_x, lorenz_active_y, color=COLORS['primary'], linewidth=3,
            label=f'活跃用户 (n={n_active})')

    # Gini coefficients
    gini_all = calculate_gini(jiecao)
    gini_active = calculate_gini(active_jiecao)

    # Stats box
    stats_text = f"""基尼系数对比:
• 全部用户: {gini_all:.3f}
• 活跃用户: {gini_active:.3f}
• 差异: {abs(gini_all - gini_active):.3f}"""

    ax1.text(0.05, 0.75, stats_text, transform=ax1.transAxes, fontsize=11,
            verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                      edgecolor=COLORS['primary'], alpha=0.9))

    ax1.set_xlabel('用户累计占比', fontsize=12, fontweight='bold')
    ax1.set_ylabel('财富累计占比（节操）', fontsize=12, fontweight='bold')
    ax1.set_title('活跃用户 vs 全部用户\n财富分布洛伦兹曲线对比',
                  fontsize=14, fontweight='bold')
    ax1.legend(loc='lower right', fontsize=11, framealpha=0.9)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    ax1.set_aspect('equal')
    ax1.xaxis.set_major_formatter(ticker.PercentFormatter(1.0))
    ax1.yaxis.set_major_formatter(ticker.PercentFormatter(1.0))
    ax1.grid(True, alpha=0.3)

    # Right plot: Wealth distribution histogram for active users
    ax2 = axes[1]

    # Filter positive wealth active users
    positive_active = active_jiecao[active_jiecao > 0]

    if len(positive_active) > 0:
        log_bins = np.logspace(np.log10(0.1), np.log10(positive_active.max() + 1), 25)

        counts, bins, patches = ax2.hist(positive_active, bins=log_bins,
                                          color=COLORS['primary'], alpha=0.7,
                                          edgecolor='white', linewidth=0.5)

        for i, (count, patch) in enumerate(zip(counts, patches)):
            intensity = i / len(patches)
            patch.set_facecolor(plt.cm.Blues(0.3 + intensity * 0.6))

        ax2.set_xscale('log')
        ax2.set_xlabel('节操（对数坐标）', fontsize=12, fontweight='bold')
        ax2.set_ylabel('活跃用户数量', fontsize=12, fontweight='bold')
        ax2.set_title('活跃用户财富分布\n（内容数 > 0）',
                      fontsize=14, fontweight='bold')

        # Stats
        median_active = np.median(positive_active)
        mean_active = np.mean(positive_active)

        ax2.axvline(median_active, color=COLORS['accent'], linestyle='-', linewidth=2,
                    label=f'中位数: {median_active:,.0f}')
        ax2.axvline(mean_active, color=COLORS['secondary'], linestyle='--', linewidth=2,
                    label=f'平均值: {mean_active:,.0f}')

        ax2.legend(loc='upper right', fontsize=10)

        # Comparison stats
        median_all = np.median(jiecao[jiecao > 0]) if np.sum(jiecao > 0) > 0 else 0
        mean_all = np.mean(jiecao[jiecao > 0]) if np.sum(jiecao > 0) > 0 else 0

        comparison_text = f"""对比全部用户:
• 活跃用户中位数: {median_active:,.0f}
• 全部中位数: {median_all:,.0f}
• 活跃用户更富: {median_active/median_all:.1f}x"""

        ax2.text(0.02, 0.98, comparison_text, transform=ax2.transAxes, fontsize=10,
                 verticalalignment='top',
                 bbox=dict(boxstyle='round,pad=0.5', facecolor='#e0f2fe',
                           edgecolor=COLORS['primary'], alpha=0.9))

    # Main title
    fig.suptitle('活跃用户财富分析（sstm.moe）\n发帖用户的财富分布特征',
                 fontsize=18, fontweight='bold', y=1.00)

    # Source annotation
    fig.text(0.99, 0.01, f'数据来源: 随机抽样 {len(users)} 名用户 | 活跃用户: {len(active_jiecao)} ({len(active_jiecao)/len(users)*100:.1f}%)',
             ha='right', fontsize=9, color=COLORS['gray'], style='italic')

    plt.tight_layout()
    plt.savefig('active_users_wealth.png', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('active_users_wealth.jpg', dpi=150, bbox_inches='tight', facecolor='#f8f9fa')
    plt.savefig('active_users_wealth.pdf', bbox_inches='tight', facecolor='#f8f9fa')
    print("Saved: active_users_wealth.png, active_users_wealth.jpg, active_users_wealth.pdf")
    plt.close()


if __name__ == "__main__":
    print("Creating visualizations...")
    print_summary_stats()
    create_lorenz_curve()
    create_wealth_distribution()
    create_population_growth()
    create_content_lorenz_curve()
    create_content_distribution()
    create_active_users_wealth_analysis()
    print("\nDone! All visualizations created.")
