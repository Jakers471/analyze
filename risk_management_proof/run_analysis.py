"""
RISK MANAGEMENT PROOF: Complete Analysis Runner
================================================

This script runs ALL simulations and generates comprehensive
visual proof of why risk management is the difference between
wealth and ruin in trading.

Run this file to generate all charts and analysis.
"""

import os
import sys
import numpy as np
from datetime import datetime

# Create output directory
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 70)
print("RISK MANAGEMENT: THE MATHEMATICAL PROOF")
print("=" * 70)
print(f"\nStarting analysis at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"Output directory: {OUTPUT_DIR}\n")

# Import our modules
from simulation_engine import TradingSimulator, calculate_drawdown_recovery
from visualizations import (
    plot_equity_curves_comparison,
    plot_drawdown_recovery_table,
    plot_risk_of_ruin_surface,
    plot_kelly_criterion_analysis,
    plot_sequence_of_returns_risk,
    plot_monte_carlo_distribution,
    plot_the_ultimate_comparison
)

# ============================================================================
# PART 1: THE ASYMMETRY OF LOSSES
# ============================================================================
print("\n" + "=" * 70)
print("PART 1: THE ASYMMETRY OF LOSSES")
print("=" * 70)

print("\nThe mathematical trap that ruins traders:")
print("-" * 50)
print(f"{'Loss %':<15} {'Recovery Needed %':<20} {'Multiplier':<15}")
print("-" * 50)

asymmetry_data = []
for loss in [10, 20, 30, 40, 50, 60, 70, 80, 90, 95]:
    recovery = calculate_drawdown_recovery(loss)
    multiplier = 100 / (100 - loss)
    asymmetry_data.append((loss, recovery, multiplier))
    print(f"{loss:<15} {recovery:<20.1f} {multiplier:<15.2f}x")

print("-" * 50)
print("\nKEY INSIGHT: A 50% loss requires a 100% gain to recover.")
print("            A 90% loss requires a 900% gain to recover!")
print("            This is why preservation of capital is EVERYTHING.")

# Generate visualization
print("\nGenerating asymmetry visualization...")
fig = plot_drawdown_recovery_table(os.path.join(OUTPUT_DIR, "01_asymmetry_of_losses.png"))
print(f"  Saved: 01_asymmetry_of_losses.png")

# ============================================================================
# PART 2: MONTE CARLO - THE DIVERGENCE
# ============================================================================
print("\n" + "=" * 70)
print("PART 2: MONTE CARLO SIMULATION - THE DIVERGENCE")
print("=" * 70)

# Simulation parameters
WIN_RATE = 0.55  # 55% win rate - slight edge
RR_RATIO = 2.0   # 2:1 reward to risk
N_TRADES = 500   # 500 trades per career
N_SIMS = 2000    # 2000 simulated careers per risk level

# Calculate theoretical edge
edge = (WIN_RATE * RR_RATIO) - (1 - WIN_RATE)
kelly_optimal = (WIN_RATE * RR_RATIO - (1 - WIN_RATE)) / RR_RATIO

print(f"\nSimulation Parameters:")
print(f"  Win Rate: {WIN_RATE*100:.0f}%")
print(f"  Risk:Reward Ratio: {RR_RATIO}:1")
print(f"  Expected Value per $1 risked: ${edge:.2f}")
print(f"  Kelly Criterion Optimal: {kelly_optimal*100:.1f}%")
print(f"  Trades per career: {N_TRADES}")
print(f"  Careers simulated per risk level: {N_SIMS}")

# Run simulations at different risk levels
risk_levels = {
    'Conservative (1%)': 1.0,
    'Professional (2%)': 2.0,
    'Aggressive (5%)': 5.0,
    'Gambler (10%)': 10.0,
}

print("\nRunning Monte Carlo simulations...")
careers_by_risk = {}

for name, risk in risk_levels.items():
    print(f"  Simulating {name}...", end=" ", flush=True)
    sim = TradingSimulator(
        win_rate=WIN_RATE,
        reward_risk_ratio=RR_RATIO,
        risk_per_trade_pct=risk
    )
    careers = sim.monte_carlo(N_SIMS, N_TRADES)
    careers_by_risk[name] = careers

    # Quick stats
    blown = sum(1 for c in careers if c.blown_up)
    profitable = sum(1 for c in careers if c.final_balance > 10000)
    median_final = np.median([c.final_balance for c in careers])
    print(f"Done. Blown: {blown}/{N_SIMS}, Profitable: {profitable}/{N_SIMS}, Median: ${median_final:,.0f}")

# Generate equity curves comparison
print("\nGenerating equity curves comparison...")
fig = plot_equity_curves_comparison(careers_by_risk, os.path.join(OUTPUT_DIR, "02_equity_curves_comparison.png"))
print(f"  Saved: 02_equity_curves_comparison.png")

# ============================================================================
# PART 3: DETAILED STATISTICS
# ============================================================================
print("\n" + "=" * 70)
print("PART 3: DETAILED STATISTICS")
print("=" * 70)

print("\n" + "-" * 100)
header = f"{'Risk Level':<20} {'Blown Up':<12} {'Profitable':<12} {'Doubled':<12} {'10x Return':<12} {'Median $':<15} {'Mean DD':<10}"
print(header)
print("-" * 100)

for name, careers in careers_by_risk.items():
    blown = sum(1 for c in careers if c.blown_up) / len(careers) * 100
    profitable = sum(1 for c in careers if c.final_balance > 10000) / len(careers) * 100
    doubled = sum(1 for c in careers if c.final_balance > 20000) / len(careers) * 100
    ten_x = sum(1 for c in careers if c.final_balance > 100000) / len(careers) * 100
    median = np.median([c.final_balance for c in careers])
    mean_dd = np.mean([c.max_drawdown for c in careers])

    print(f"{name:<20} {blown:<12.1f}% {profitable:<12.1f}% {doubled:<12.1f}% {ten_x:<12.1f}% ${median:<14,.0f} {mean_dd:<10.1f}%")

print("-" * 100)

# ============================================================================
# PART 4: KELLY CRITERION ANALYSIS
# ============================================================================
print("\n" + "=" * 70)
print("PART 4: KELLY CRITERION ANALYSIS")
print("=" * 70)

print(f"""
The Kelly Criterion is the mathematically optimal bet size for
maximizing long-term geometric growth rate.

Formula: Kelly % = (p * b - q) / b
Where:
  p = probability of winning ({WIN_RATE*100:.0f}%)
  q = probability of losing ({(1-WIN_RATE)*100:.0f}%)
  b = ratio of win to loss ({RR_RATIO}:1)

Calculation:
  Kelly = ({WIN_RATE} * {RR_RATIO} - {1-WIN_RATE}) / {RR_RATIO}
  Kelly = {kelly_optimal*100:.2f}%

BUT! Full Kelly is EXTREMELY volatile. Professional traders use:
  - Half Kelly: {kelly_optimal*50:.2f}% (75% of growth, ~50% of volatility)
  - Quarter Kelly: {kelly_optimal*25:.2f}% (50% of growth, ~25% of volatility)

The pros use fractional Kelly because:
1. Estimation errors in win rate or R:R are deadly at full Kelly
2. The psychological toll of Kelly-sized drawdowns is unsustainable
3. Half Kelly still captures most of the geometric growth
""")

print("Generating Kelly Criterion analysis...")
fig = plot_kelly_criterion_analysis(os.path.join(OUTPUT_DIR, "03_kelly_criterion.png"))
print(f"  Saved: 03_kelly_criterion.png")

# ============================================================================
# PART 5: RISK OF RUIN
# ============================================================================
print("\n" + "=" * 70)
print("PART 5: RISK OF RUIN")
print("=" * 70)

print("""
Risk of Ruin (RoR) is the probability of losing a significant
portion of your account before achieving your goal.

Even with a POSITIVE EDGE, improper position sizing creates
meaningful risk of ruin!
""")

print("\nRisk of Ruin by Position Size (55% WR, 2:1 R:R):")
print("-" * 50)
print(f"{'Risk %':<15} {'Simulated RoR':<20}")
print("-" * 50)

for risk in [1, 2, 3, 5, 7, 10, 15, 20]:
    sim = TradingSimulator(win_rate=WIN_RATE, reward_risk_ratio=RR_RATIO, risk_per_trade_pct=risk)
    careers = sim.monte_carlo(1000, 500)
    ror = sum(1 for c in careers if c.blown_up) / len(careers) * 100
    print(f"{risk}%{'':<12} {ror:.1f}%")

print("-" * 50)

print("\nGenerating Risk of Ruin surface...")
fig = plot_risk_of_ruin_surface(os.path.join(OUTPUT_DIR, "04_risk_of_ruin.png"))
print(f"  Saved: 04_risk_of_ruin.png")

# ============================================================================
# PART 6: SEQUENCE OF RETURNS RISK
# ============================================================================
print("\n" + "=" * 70)
print("PART 6: SEQUENCE OF RETURNS RISK")
print("=" * 70)

print("""
When you're adding/removing money from an account, the ORDER
of returns matters enormously!

Same exact returns in different order = wildly different outcomes.

This is why:
- Retirees fear market crashes early in retirement
- Dollar-cost averaging works during accumulation
- Recovery from drawdowns takes longer than expected
""")

print("Generating sequence risk visualization...")
fig = plot_sequence_of_returns_risk(os.path.join(OUTPUT_DIR, "05_sequence_risk.png"))
print(f"  Saved: 05_sequence_risk.png")

# ============================================================================
# PART 7: THE ULTIMATE COMPARISON
# ============================================================================
print("\n" + "=" * 70)
print("PART 7: THE ULTIMATE COMPARISON")
print("=" * 70)

print("""
This final visualization puts it all together:
- Same trader
- Same edge
- Same market
- Different DISCIPLINE

Watch how dramatically outcomes diverge based solely on
position sizing discipline.
""")

print("Generating ultimate comparison (this may take a moment)...")
fig = plot_the_ultimate_comparison(os.path.join(OUTPUT_DIR, "06_ultimate_comparison.png"))
print(f"  Saved: 06_ultimate_comparison.png")

# ============================================================================
# PART 8: DISTRIBUTION ANALYSIS
# ============================================================================
print("\n" + "=" * 70)
print("PART 8: OUTCOME DISTRIBUTION ANALYSIS")
print("=" * 70)

careers_list = [(name, careers) for name, careers in careers_by_risk.items()]
print("Generating distribution analysis...")
fig = plot_monte_carlo_distribution(careers_list, os.path.join(OUTPUT_DIR, "07_distributions.png"))
print(f"  Saved: 07_distributions.png")

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "=" * 70)
print("FINAL SUMMARY: THE INESCAPABLE MATHEMATICS")
print("=" * 70)

print(f"""
After simulating {N_SIMS * len(risk_levels):,} trading careers, the data is clear:

1. ASYMMETRY OF LOSSES
   - Losses hurt more than equivalent gains help
   - 50% loss needs 100% gain to recover
   - This makes CAPITAL PRESERVATION the #1 priority

2. POSITION SIZING IS DESTINY
   - Same 55% win rate, same 2:1 R:R
   - 2% risk: {sum(1 for c in careers_by_risk['Professional (2%)'] if c.blown_up)/len(careers_by_risk['Professional (2%)'])*100:.1f}% blown up, median ${np.median([c.final_balance for c in careers_by_risk['Professional (2%)']]):.0f}
   - 10% risk: {sum(1 for c in careers_by_risk['Gambler (10%)'] if c.blown_up)/len(careers_by_risk['Gambler (10%)'])*100:.1f}% blown up, median ${np.median([c.final_balance for c in careers_by_risk['Gambler (10%)']]):.0f}

3. KELLY CRITERION
   - Optimal sizing exists mathematically: {kelly_optimal*100:.1f}%
   - Professionals use FRACTIONAL Kelly (25-50%)
   - Overbetting guarantees eventual ruin

4. RISK OF RUIN IS REAL
   - Even positive edge traders blow up
   - The only way to win is to SURVIVE
   - Small, consistent sizing lets your edge compound

5. THE PATTERN
   - Short term: Discipline looks "boring"
   - Medium term: Wild risk-takers look like geniuses
   - Long term: Only the disciplined remain standing

THE POWER OF RISK MANAGEMENT IS THE POWER TO STAY IN THE GAME
LONG ENOUGH FOR YOUR EDGE TO MANIFEST.

Output files saved to: {OUTPUT_DIR}
""")

print("=" * 70)
print("Analysis complete! Check the output folder for visualizations.")
print("=" * 70)

# Show matplotlib figures
import matplotlib.pyplot as plt
plt.show()
