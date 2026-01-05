"""
RISK MANAGEMENT PROOF: Visualization Suite
==========================================
Generate compelling visual evidence of risk management power.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from typing import List, Dict, Tuple
from simulation_engine import TradingCareer, TradingSimulator, calculate_drawdown_recovery


# Set style
plt.style.use('dark_background')
COLORS = {
    'green': '#00ff88',
    'red': '#ff4444',
    'blue': '#4488ff',
    'yellow': '#ffff44',
    'purple': '#aa44ff',
    'orange': '#ff8844',
    'cyan': '#44ffff',
    'white': '#ffffff',
    'gray': '#888888'
}


def plot_equity_curves_comparison(careers_dict: Dict[str, List[TradingCareer]], save_path: str = None):
    """
    Plot equity curves for different risk levels side by side.
    Shows how the same edge produces wildly different outcomes.
    """
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('THE DIVERGENCE: Same Edge, Different Position Sizing', fontsize=18, fontweight='bold', color=COLORS['white'])

    risk_levels = list(careers_dict.keys())
    colors = [COLORS['green'], COLORS['blue'], COLORS['yellow'], COLORS['red']]

    for idx, (risk_label, careers) in enumerate(careers_dict.items()):
        ax = axes[idx // 2, idx % 2]

        # Plot all equity curves with transparency
        for career in careers[:100]:  # Limit for clarity
            curve = career.equity_curve
            alpha = 0.1 if not career.blown_up else 0.3
            color = colors[idx] if not career.blown_up else COLORS['red']
            ax.plot(curve, alpha=alpha, color=color, linewidth=0.5)

        # Plot median path
        max_len = max(len(c.equity_curve) for c in careers)
        padded = []
        for c in careers:
            curve = c.equity_curve
            if len(curve) < max_len:
                curve = curve + [curve[-1]] * (max_len - len(curve))
            padded.append(curve[:max_len])

        median_curve = np.median(padded, axis=0)
        ax.plot(median_curve, color=COLORS['white'], linewidth=2, label='Median Path')

        # Stats
        blown_up_count = sum(1 for c in careers if c.blown_up)
        profitable = sum(1 for c in careers if c.final_balance > 10000)
        median_final = np.median([c.final_balance for c in careers])

        ax.axhline(y=10000, color=COLORS['gray'], linestyle='--', alpha=0.5)
        ax.set_title(f'{risk_label}\nBlown Up: {blown_up_count}/{len(careers)} | Profitable: {profitable}/{len(careers)}\nMedian Final: ${median_final:,.0f}',
                     fontsize=12, color=colors[idx])
        ax.set_xlabel('Trade #')
        ax.set_ylabel('Account Balance ($)')
        ax.set_yscale('log')
        ax.set_ylim(100, max(500000, median_final * 2))
        ax.grid(True, alpha=0.2)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
    return fig


def plot_drawdown_recovery_table(save_path: str = None):
    """
    Visualize the asymmetry of losses - the mathematical trap.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    fig.suptitle('THE ASYMMETRY TRAP: Why Losses Hurt More Than Wins Help',
                 fontsize=18, fontweight='bold', color=COLORS['white'])

    # Table data
    losses = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 95]
    recoveries = [calculate_drawdown_recovery(l) for l in losses]

    # Bar chart
    x = range(len(losses))
    bars1 = ax1.bar([i - 0.2 for i in x], losses, 0.4, label='Loss %', color=COLORS['red'], alpha=0.8)
    bars2 = ax1.bar([i + 0.2 for i in x], recoveries, 0.4, label='Recovery Needed %', color=COLORS['green'], alpha=0.8)

    ax1.set_xlabel('Scenario', fontsize=12)
    ax1.set_ylabel('Percentage (%)', fontsize=12)
    ax1.set_title('Loss vs Required Recovery', fontsize=14, color=COLORS['yellow'])
    ax1.set_xticks(x)
    ax1.set_xticklabels([f'{l}%' for l in losses], rotation=45)
    ax1.legend()
    ax1.grid(True, alpha=0.2, axis='y')

    # Highlight the extreme cases
    for i, (loss, rec) in enumerate(zip(losses, recoveries)):
        if loss >= 50:
            ax1.annotate(f'{rec:.0f}%', xy=(i + 0.2, rec), ha='center', va='bottom',
                        fontsize=9, color=COLORS['yellow'], fontweight='bold')

    # Exponential curve showing the relationship
    loss_range = np.linspace(0, 99, 100)
    recovery_range = [(100 * l / (100 - l)) if l < 100 else 0 for l in loss_range]

    ax2.fill_between(loss_range, recovery_range, alpha=0.3, color=COLORS['red'])
    ax2.plot(loss_range, recovery_range, color=COLORS['red'], linewidth=3)
    ax2.plot(loss_range, loss_range, color=COLORS['gray'], linestyle='--', label='1:1 Line (if losses were symmetric)')

    # Key points
    key_points = [(50, 100), (75, 300), (90, 900)]
    for loss, rec in key_points:
        ax2.scatter([loss], [rec], color=COLORS['yellow'], s=100, zorder=5)
        ax2.annotate(f'Lose {loss}%\nNeed {rec}%', xy=(loss, rec), xytext=(loss-15, rec+50),
                    fontsize=10, color=COLORS['yellow'],
                    arrowprops=dict(arrowstyle='->', color=COLORS['yellow']))

    ax2.set_xlabel('Loss Percentage (%)', fontsize=12)
    ax2.set_ylabel('Recovery Needed (%)', fontsize=12)
    ax2.set_title('The Exponential Recovery Curve\n"The deeper the hole, the harder to climb out"',
                  fontsize=14, color=COLORS['red'])
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 1000)
    ax2.legend()
    ax2.grid(True, alpha=0.2)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
    return fig


def plot_risk_of_ruin_surface(save_path: str = None):
    """
    3D surface plot showing risk of ruin across different parameters.
    """
    fig = plt.figure(figsize=(16, 6))

    # Create grid of win rates and risk percentages
    win_rates = np.linspace(0.40, 0.65, 30)
    risk_pcts = np.linspace(1, 25, 30)
    W, R = np.meshgrid(win_rates, risk_pcts)

    # Calculate risk of ruin for each combination (RR = 2)
    def ror_approx(win_rate, risk_pct, rr=2.0):
        """Approximate risk of ruin using simulation-derived formula"""
        edge = (win_rate * rr) - (1 - win_rate)
        if edge <= 0:
            return 1.0
        # Simplified approximation based on edge and risk
        # Higher risk + lower edge = higher RoR
        ror = np.exp(-2 * edge * 100 / risk_pct)
        return min(1.0, ror)

    Z = np.vectorize(ror_approx)(W, R)

    # 3D Surface
    ax1 = fig.add_subplot(121, projection='3d')
    surf = ax1.plot_surface(W * 100, R, Z * 100, cmap='RdYlGn_r', alpha=0.8)
    ax1.set_xlabel('Win Rate (%)')
    ax1.set_ylabel('Risk Per Trade (%)')
    ax1.set_zlabel('Risk of Ruin (%)')
    ax1.set_title('Risk of Ruin Surface (2:1 R:R)', fontsize=14, color=COLORS['white'])
    ax1.view_init(elev=25, azim=45)

    # Contour plot (top-down view)
    ax2 = fig.add_subplot(122)
    contour = ax2.contourf(W * 100, R, Z * 100, levels=20, cmap='RdYlGn_r')
    plt.colorbar(contour, ax=ax2, label='Risk of Ruin (%)')

    # Add danger zones
    ax2.axhline(y=10, color=COLORS['yellow'], linestyle='--', linewidth=2, label='10% Risk Line')
    ax2.axhline(y=5, color=COLORS['green'], linestyle='--', linewidth=2, label='5% Risk Line')
    ax2.axhline(y=2, color=COLORS['cyan'], linestyle='--', linewidth=2, label='2% Risk Line (Professional)')

    ax2.set_xlabel('Win Rate (%)', fontsize=12)
    ax2.set_ylabel('Risk Per Trade (%)', fontsize=12)
    ax2.set_title('Risk of Ruin Contour Map\nGreen = Safe, Red = Dangerous', fontsize=14, color=COLORS['white'])
    ax2.legend(loc='upper right')

    fig.suptitle('RISK OF RUIN: The Hidden Killer', fontsize=18, fontweight='bold', color=COLORS['white'])
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
    return fig


def plot_kelly_criterion_analysis(save_path: str = None):
    """
    Visualize Kelly Criterion and its implications.
    """
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('THE KELLY CRITERION: Mathematical Optimal Sizing',
                 fontsize=18, fontweight='bold', color=COLORS['white'])

    # Plot 1: Kelly surface for different win rates and RR ratios
    ax1 = axes[0, 0]
    win_rates = np.linspace(0.3, 0.7, 100)
    rr_ratios = [1.0, 1.5, 2.0, 2.5, 3.0]
    colors_rr = [COLORS['red'], COLORS['orange'], COLORS['yellow'], COLORS['green'], COLORS['cyan']]

    for rr, color in zip(rr_ratios, colors_rr):
        kelly_values = []
        for wr in win_rates:
            kelly = (wr * rr - (1 - wr)) / rr
            kelly_values.append(max(0, kelly) * 100)
        ax1.plot(win_rates * 100, kelly_values, color=color, linewidth=2, label=f'R:R = {rr}')

    ax1.axhline(y=25, color=COLORS['gray'], linestyle=':', alpha=0.5, label='Quarter Kelly')
    ax1.axvline(x=50, color=COLORS['gray'], linestyle='--', alpha=0.5)
    ax1.set_xlabel('Win Rate (%)')
    ax1.set_ylabel('Kelly Optimal Size (%)')
    ax1.set_title('Full Kelly Criterion by Win Rate', fontsize=12, color=COLORS['yellow'])
    ax1.legend()
    ax1.grid(True, alpha=0.2)
    ax1.set_xlim(30, 70)
    ax1.set_ylim(0, 60)

    # Plot 2: Growth rate vs bet size (showing Kelly peak)
    ax2 = axes[0, 1]
    win_rate = 0.55
    rr = 2.0
    bet_sizes = np.linspace(0.01, 0.5, 100)

    def expected_log_growth(f, p, b):
        """Expected log growth rate per trade"""
        q = 1 - p
        if f >= 1 or f <= 0:
            return -np.inf
        win_term = p * np.log(1 + b * f) if (1 + b * f) > 0 else -np.inf
        loss_term = q * np.log(1 - f) if (1 - f) > 0 else -np.inf
        return win_term + loss_term

    growth_rates = [expected_log_growth(f, win_rate, rr) for f in bet_sizes]
    kelly_optimal = (win_rate * rr - (1 - win_rate)) / rr

    ax2.plot(bet_sizes * 100, growth_rates, color=COLORS['green'], linewidth=3)
    ax2.axvline(x=kelly_optimal * 100, color=COLORS['yellow'], linestyle='--', linewidth=2,
                label=f'Kelly Optimal: {kelly_optimal*100:.1f}%')
    ax2.axvline(x=kelly_optimal * 50, color=COLORS['cyan'], linestyle=':', linewidth=2,
                label=f'Half Kelly: {kelly_optimal*50:.1f}%')
    ax2.axhline(y=0, color=COLORS['red'], linestyle='-', alpha=0.5)

    # Mark the danger zone
    ax2.fill_between(bet_sizes[bet_sizes > kelly_optimal] * 100,
                     [g for b, g in zip(bet_sizes, growth_rates) if b > kelly_optimal],
                     alpha=0.3, color=COLORS['red'], label='Overbetting Zone')

    ax2.set_xlabel('Bet Size (% of Bankroll)')
    ax2.set_ylabel('Expected Log Growth Rate')
    ax2.set_title(f'Growth Rate Curve (WR={win_rate*100}%, R:R={rr})\n"Beyond Kelly = Negative Growth"',
                  fontsize=12, color=COLORS['green'])
    ax2.legend()
    ax2.grid(True, alpha=0.2)
    ax2.set_xlim(0, 50)

    # Plot 3: Fractional Kelly comparison over time
    ax3 = axes[1, 0]
    np.random.seed(42)
    n_trades = 500
    outcomes = np.random.random(n_trades) < win_rate

    kelly_fractions = [0.25, 0.5, 1.0, 1.5, 2.0]
    colors_frac = [COLORS['cyan'], COLORS['green'], COLORS['yellow'], COLORS['orange'], COLORS['red']]

    for frac, color in zip(kelly_fractions, colors_frac):
        bet_size = kelly_optimal * frac
        balance = 10000
        equity = [balance]

        for won in outcomes:
            if won:
                balance *= (1 + rr * bet_size)
            else:
                balance *= (1 - bet_size)
            equity.append(balance)

        label = f'{frac}x Kelly ({bet_size*100:.1f}%)'
        if frac > 1:
            label += ' [OVERBETTING]'
        ax3.plot(equity, color=color, linewidth=2 if frac == 1.0 else 1.5, label=label)

    ax3.axhline(y=10000, color=COLORS['gray'], linestyle='--', alpha=0.5)
    ax3.set_xlabel('Trade #')
    ax3.set_ylabel('Account Balance ($)')
    ax3.set_yscale('log')
    ax3.set_title('Fractional Kelly Performance\n"Full Kelly is mathematically optimal but emotionally brutal"',
                  fontsize=12, color=COLORS['yellow'])
    ax3.legend(loc='upper left')
    ax3.grid(True, alpha=0.2)

    # Plot 4: Volatility vs Growth tradeoff
    ax4 = axes[1, 1]
    kelly_fracs = np.linspace(0.1, 2.0, 50)

    growths = []
    volatilities = []
    for frac in kelly_fracs:
        f = kelly_optimal * frac
        g = expected_log_growth(min(f, 0.99), win_rate, rr)
        # Approximate volatility (simplified)
        vol = f * np.sqrt(win_rate * (1 - win_rate)) * (rr + 1)
        growths.append(g if g > -10 else -10)
        volatilities.append(vol * 100)

    ax4.scatter(volatilities, growths, c=kelly_fracs, cmap='RdYlGn_r', s=50, alpha=0.8)

    # Mark key points
    idx_full = np.argmin(np.abs(kelly_fracs - 1.0))
    idx_half = np.argmin(np.abs(kelly_fracs - 0.5))
    idx_quarter = np.argmin(np.abs(kelly_fracs - 0.25))

    ax4.scatter([volatilities[idx_full]], [growths[idx_full]], color=COLORS['yellow'], s=200, marker='*', zorder=5)
    ax4.scatter([volatilities[idx_half]], [growths[idx_half]], color=COLORS['green'], s=200, marker='*', zorder=5)
    ax4.scatter([volatilities[idx_quarter]], [growths[idx_quarter]], color=COLORS['cyan'], s=200, marker='*', zorder=5)

    ax4.annotate('Full Kelly', xy=(volatilities[idx_full], growths[idx_full]),
                xytext=(volatilities[idx_full]+5, growths[idx_full]+0.01), color=COLORS['yellow'])
    ax4.annotate('Half Kelly\n(Recommended)', xy=(volatilities[idx_half], growths[idx_half]),
                xytext=(volatilities[idx_half]+5, growths[idx_half]+0.01), color=COLORS['green'])
    ax4.annotate('Quarter Kelly\n(Conservative)', xy=(volatilities[idx_quarter], growths[idx_quarter]),
                xytext=(volatilities[idx_quarter]+3, growths[idx_quarter]-0.02), color=COLORS['cyan'])

    ax4.axhline(y=0, color=COLORS['red'], linestyle='-', alpha=0.5)
    ax4.set_xlabel('Volatility (%)')
    ax4.set_ylabel('Expected Log Growth')
    ax4.set_title('The Risk-Return Tradeoff\n"Half Kelly: 75% growth, 50% volatility"',
                  fontsize=12, color=COLORS['green'])
    ax4.grid(True, alpha=0.2)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
    return fig


def plot_sequence_of_returns_risk(save_path: str = None):
    """
    Demonstrate how the ORDER of returns matters with position sizing.
    """
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('SEQUENCE RISK: When Order Destroys Wealth',
                 fontsize=18, fontweight='bold', color=COLORS['white'])

    # Create a sequence of returns
    np.random.seed(42)
    base_returns = [0.15, 0.10, 0.08, -0.12, 0.05, -0.20, 0.18, -0.08, 0.12, -0.15,
                   0.25, -0.10, 0.07, -0.05, 0.20, -0.18, 0.11, 0.09, -0.07, 0.14]

    # Plot 1: Same returns, different order (fixed position size)
    ax1 = axes[0, 0]

    def apply_returns(returns, start=10000, position_pct=1.0):
        balance = start
        equity = [balance]
        for r in returns:
            balance *= (1 + r * position_pct)
            equity.append(balance)
        return equity

    original = apply_returns(base_returns)
    sorted_good = apply_returns(sorted(base_returns, reverse=True))  # Best first
    sorted_bad = apply_returns(sorted(base_returns))  # Worst first

    ax1.plot(original, color=COLORS['yellow'], linewidth=2, label=f'Random Order: ${original[-1]:,.0f}')
    ax1.plot(sorted_good, color=COLORS['green'], linewidth=2, label=f'Wins First: ${sorted_good[-1]:,.0f}')
    ax1.plot(sorted_bad, color=COLORS['red'], linewidth=2, label=f'Losses First: ${sorted_bad[-1]:,.0f}')

    ax1.axhline(y=10000, color=COLORS['gray'], linestyle='--', alpha=0.5)
    ax1.set_xlabel('Period')
    ax1.set_ylabel('Portfolio Value ($)')
    ax1.set_title('Fixed Position Size (100%)\nFinal values are IDENTICAL!', fontsize=12, color=COLORS['cyan'])
    ax1.legend()
    ax1.grid(True, alpha=0.2)

    # Plot 2: Same returns, different order (percentage-based rebalancing)
    ax2 = axes[0, 1]

    def apply_returns_compounding(returns, start=10000):
        """With percentage-based position sizing, order MATTERS"""
        balance = start
        equity = [balance]
        for r in returns:
            balance *= (1 + r)
            equity.append(balance)
        return equity

    original_c = apply_returns_compounding(base_returns)
    sorted_good_c = apply_returns_compounding(sorted(base_returns, reverse=True))
    sorted_bad_c = apply_returns_compounding(sorted(base_returns))

    ax2.plot(original_c, color=COLORS['yellow'], linewidth=2, label=f'Random: ${original_c[-1]:,.0f}')
    ax2.plot(sorted_good_c, color=COLORS['green'], linewidth=2, label=f'Wins First: ${sorted_good_c[-1]:,.0f}')
    ax2.plot(sorted_bad_c, color=COLORS['red'], linewidth=2, label=f'Losses First: ${sorted_bad_c[-1]:,.0f}')

    ax2.axhline(y=10000, color=COLORS['gray'], linestyle='--', alpha=0.5)
    ax2.set_xlabel('Period')
    ax2.set_ylabel('Portfolio Value ($)')
    ax2.set_title('Compounding Returns\nStill identical (multiplicative is commutative)', fontsize=12, color=COLORS['cyan'])
    ax2.legend()
    ax2.grid(True, alpha=0.2)

    # Plot 3: THE KILLER - Withdrawals/Additions during drawdown
    ax3 = axes[1, 0]

    def apply_with_withdrawals(returns, start=10000, withdraw_rate=0.04):
        """Monthly withdrawal of 4% annually (0.33% per period)"""
        balance = start
        equity = [balance]
        monthly_withdraw = start * withdraw_rate / 12

        for r in returns:
            balance *= (1 + r)
            balance -= monthly_withdraw  # Fixed withdrawal
            equity.append(max(0, balance))
        return equity

    # Retiree scenario
    retire_random = apply_with_withdrawals(base_returns)
    retire_good = apply_with_withdrawals(sorted(base_returns, reverse=True))
    retire_bad = apply_with_withdrawals(sorted(base_returns))

    ax3.plot(retire_random, color=COLORS['yellow'], linewidth=2, label=f'Random: ${retire_random[-1]:,.0f}')
    ax3.plot(retire_good, color=COLORS['green'], linewidth=2, label=f'Good Start: ${retire_good[-1]:,.0f}')
    ax3.plot(retire_bad, color=COLORS['red'], linewidth=2, label=f'Bad Start: ${retire_bad[-1]:,.0f}')

    ax3.axhline(y=10000, color=COLORS['gray'], linestyle='--', alpha=0.5)
    ax3.set_xlabel('Period')
    ax3.set_ylabel('Portfolio Value ($)')
    ax3.set_title('WITH FIXED WITHDRAWALS (4% Rule)\nNOW sequence matters dramatically!', fontsize=12, color=COLORS['red'])
    ax3.legend()
    ax3.grid(True, alpha=0.2)

    # Plot 4: Monte Carlo of sequence risk with leveraged position sizing
    ax4 = axes[1, 1]

    # Simulate many random orderings
    n_sims = 500
    final_values = []
    all_curves = []

    for _ in range(n_sims):
        shuffled = base_returns.copy()
        np.random.shuffle(shuffled)
        curve = apply_with_withdrawals(shuffled)
        final_values.append(curve[-1])
        all_curves.append(curve)

    # Plot all curves with transparency
    for curve in all_curves[:200]:
        color = COLORS['green'] if curve[-1] > 10000 else COLORS['red']
        ax4.plot(curve, alpha=0.05, color=color, linewidth=0.5)

    # Highlight best and worst
    best_idx = np.argmax(final_values)
    worst_idx = np.argmin(final_values)
    ax4.plot(all_curves[best_idx], color=COLORS['green'], linewidth=2, label=f'Best: ${final_values[best_idx]:,.0f}')
    ax4.plot(all_curves[worst_idx], color=COLORS['red'], linewidth=2, label=f'Worst: ${final_values[worst_idx]:,.0f}')

    # Stats
    median = np.median(final_values)
    pct_profitable = sum(1 for v in final_values if v > 10000) / len(final_values) * 100

    ax4.axhline(y=10000, color=COLORS['gray'], linestyle='--', alpha=0.5)
    ax4.set_xlabel('Period')
    ax4.set_ylabel('Portfolio Value ($)')
    ax4.set_title(f'{n_sims} Random Sequences (Same Returns!)\n'
                  f'Median: ${median:,.0f} | Profitable: {pct_profitable:.0f}% | Range: ${min(final_values):,.0f} - ${max(final_values):,.0f}',
                  fontsize=12, color=COLORS['yellow'])
    ax4.legend()
    ax4.grid(True, alpha=0.2)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
    return fig


def plot_monte_carlo_distribution(careers_list: List[Tuple[str, List[TradingCareer]]], save_path: str = None):
    """
    Show distribution of final outcomes across many simulations.
    """
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('MONTE CARLO DISTRIBUTION: 10,000 Trading Careers',
                 fontsize=18, fontweight='bold', color=COLORS['white'])

    colors = [COLORS['cyan'], COLORS['green'], COLORS['yellow'], COLORS['red']]

    for idx, (label, careers) in enumerate(careers_list):
        ax = axes[idx // 2, idx % 2]

        final_balances = [c.final_balance for c in careers]
        max_drawdowns = [c.max_drawdown for c in careers]
        blown_up = sum(1 for c in careers if c.blown_up)

        # Histogram of final balances
        final_balances_capped = [min(f, 100000) for f in final_balances]  # Cap for visualization

        ax.hist(final_balances_capped, bins=50, color=colors[idx], alpha=0.7, edgecolor='white', linewidth=0.5)
        ax.axvline(x=10000, color=COLORS['white'], linestyle='--', linewidth=2, label='Starting Balance')
        ax.axvline(x=np.median(final_balances), color=COLORS['yellow'], linestyle='-', linewidth=2,
                   label=f'Median: ${np.median(final_balances):,.0f}')

        # Statistics
        profitable = sum(1 for f in final_balances if f > 10000)
        doubled = sum(1 for f in final_balances if f > 20000)
        tripled = sum(1 for f in final_balances if f > 30000)

        stats_text = f"""
Blown Up: {blown_up:,} ({blown_up/len(careers)*100:.1f}%)
Profitable: {profitable:,} ({profitable/len(careers)*100:.1f}%)
Doubled: {doubled:,} ({doubled/len(careers)*100:.1f}%)
Tripled: {tripled:,} ({tripled/len(careers)*100:.1f}%)
Mean DD: {np.mean(max_drawdowns):.1f}%
Max DD: {np.max(max_drawdowns):.1f}%
"""
        ax.text(0.98, 0.98, stats_text, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='black', alpha=0.8),
                fontfamily='monospace', color=COLORS['white'])

        ax.set_xlabel('Final Balance ($)')
        ax.set_ylabel('Frequency')
        ax.set_title(label, fontsize=14, color=colors[idx])
        ax.legend(loc='upper left')
        ax.grid(True, alpha=0.2)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
    return fig


def plot_the_ultimate_comparison(save_path: str = None):
    """
    The ultimate side-by-side: Same trader, same edge, different discipline.
    """
    fig = plt.figure(figsize=(18, 14))
    fig.suptitle('THE ULTIMATE PROOF: Same Edge, Different Destiny',
                 fontsize=20, fontweight='bold', color=COLORS['white'])

    # Run comprehensive simulation
    np.random.seed(12345)  # Fixed seed for reproducibility

    # Parameters: 55% win rate, 2:1 R:R (positive edge!)
    win_rate = 0.55
    rr = 2.0
    n_trades = 1000
    n_sims = 5000

    risk_levels = {
        'Professional (2%)': 2,
        'Aggressive (5%)': 5,
        'Gambler (10%)': 10,
        'Degenerate (20%)': 20
    }

    results = {}
    for name, risk in risk_levels.items():
        sim = TradingSimulator(win_rate=win_rate, reward_risk_ratio=rr, risk_per_trade_pct=risk)
        careers = sim.monte_carlo(n_sims, n_trades)
        results[name] = careers

    # Subplot 1: Equity curves (sample)
    ax1 = fig.add_subplot(2, 2, 1)
    colors_plot = [COLORS['cyan'], COLORS['green'], COLORS['orange'], COLORS['red']]

    for idx, (name, careers) in enumerate(results.items()):
        # Plot 20 sample curves
        for career in careers[:20]:
            curve = career.equity_curve
            ax1.plot(range(len(curve)), curve, alpha=0.15, color=colors_plot[idx], linewidth=0.5)

        # Median curve
        max_len = max(len(c.equity_curve) for c in careers[:100])
        padded = []
        for c in careers[:100]:
            curve = c.equity_curve
            if len(curve) < max_len:
                curve = curve + [curve[-1]] * (max_len - len(curve))
            padded.append(curve[:max_len])
        median = np.median(padded, axis=0)
        ax1.plot(median, color=colors_plot[idx], linewidth=2, label=name)

    ax1.axhline(y=10000, color=COLORS['gray'], linestyle='--', alpha=0.5)
    ax1.set_xlabel('Trade #')
    ax1.set_ylabel('Balance ($)')
    ax1.set_yscale('log')
    ax1.set_ylim(100, 10000000)
    ax1.set_title(f'Equity Curves: {win_rate*100:.0f}% WR, {rr}:1 R:R, {n_trades} trades', fontsize=12)
    ax1.legend(loc='upper left')
    ax1.grid(True, alpha=0.2)

    # Subplot 2: Final balance distribution
    ax2 = fig.add_subplot(2, 2, 2)

    positions = range(len(risk_levels))
    final_data = []
    labels_plot = []

    for idx, (name, careers) in enumerate(results.items()):
        finals = [min(c.final_balance, 1000000) for c in careers]  # Cap for viz
        final_data.append(finals)
        labels_plot.append(name.split('(')[0].strip())

    bp = ax2.boxplot(final_data, positions=positions, patch_artist=True, widths=0.6)

    for idx, (box, color) in enumerate(zip(bp['boxes'], colors_plot)):
        box.set_facecolor(color)
        box.set_alpha(0.7)

    ax2.axhline(y=10000, color=COLORS['white'], linestyle='--', linewidth=2, label='Start')
    ax2.set_xticks(positions)
    ax2.set_xticklabels(labels_plot, rotation=15)
    ax2.set_ylabel('Final Balance ($)')
    ax2.set_yscale('log')
    ax2.set_title('Final Balance Distribution', fontsize=12)
    ax2.grid(True, alpha=0.2, axis='y')

    # Subplot 3: Survival rate over time
    ax3 = fig.add_subplot(2, 2, 3)

    for idx, (name, careers) in enumerate(results.items()):
        # Calculate survival at each trade number
        survival = []
        for t in range(0, n_trades + 1, 10):
            alive = sum(1 for c in careers if len(c.trades) >= t or not c.blown_up)
            # More accurate: check if they survived to that point
            alive = sum(1 for c in careers if not c.blown_up or len(c.trades) > t)
            survival.append(alive / len(careers) * 100)

        ax3.plot(range(0, n_trades + 1, 10), survival, color=colors_plot[idx], linewidth=2, label=name)

    ax3.set_xlabel('Trade #')
    ax3.set_ylabel('Survival Rate (%)')
    ax3.set_title('Account Survival Over Time', fontsize=12)
    ax3.legend()
    ax3.grid(True, alpha=0.2)
    ax3.set_ylim(0, 105)

    # Subplot 4: Summary statistics table
    ax4 = fig.add_subplot(2, 2, 4)
    ax4.axis('off')

    # Build statistics table
    table_data = []
    headers = ['Metric', 'Pro (2%)', 'Aggro (5%)', 'Gambler (10%)', 'Degen (20%)']

    metrics = [
        ('Blown Up Rate', lambda c: f"{sum(1 for x in c if x.blown_up)/len(c)*100:.1f}%"),
        ('Median Final', lambda c: f"${np.median([x.final_balance for x in c]):,.0f}"),
        ('Mean Final', lambda c: f"${np.mean([x.final_balance for x in c]):,.0f}"),
        ('Best Case', lambda c: f"${max(x.final_balance for x in c):,.0f}"),
        ('Worst Case', lambda c: f"${min(x.final_balance for x in c):,.0f}"),
        ('Profitable %', lambda c: f"{sum(1 for x in c if x.final_balance > 10000)/len(c)*100:.1f}%"),
        ('Doubled %', lambda c: f"{sum(1 for x in c if x.final_balance > 20000)/len(c)*100:.1f}%"),
        ('10x Return %', lambda c: f"{sum(1 for x in c if x.final_balance > 100000)/len(c)*100:.1f}%"),
        ('Avg Max DD', lambda c: f"{np.mean([x.max_drawdown for x in c]):.1f}%"),
        ('Kelly Optimal', lambda c: f"{((win_rate * rr - (1-win_rate)) / rr * 100):.1f}%"),
    ]

    table_data = [[m[0]] + [m[1](results[name]) for name in risk_levels.keys()] for m in metrics]

    table = ax4.table(cellText=table_data, colLabels=headers,
                      loc='center', cellLoc='center',
                      colColours=['#333333'] + colors_plot,
                      cellColours=[['#1a1a2e'] + ['#2a2a3e']*4 for _ in range(len(metrics))])

    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.2, 1.8)

    # Style header
    for j, col in enumerate(headers):
        table[(0, j)].set_text_props(fontweight='bold', color='white')

    ax4.set_title('Performance Statistics Summary', fontsize=14, color=COLORS['white'], pad=20)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
    return fig


if __name__ == "__main__":
    # Test visualizations
    print("Testing visualizations...")
    plot_drawdown_recovery_table("test_drawdown.png")
    print("Created test_drawdown.png")
