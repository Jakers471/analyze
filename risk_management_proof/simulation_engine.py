"""
RISK MANAGEMENT PROOF: Core Simulation Engine
=============================================
This engine powers all trading simulations to demonstrate
the mathematical inevitability of proper risk management.
"""

import numpy as np
from dataclasses import dataclass
from typing import List, Tuple, Optional
import random


@dataclass
class TradeResult:
    """Single trade outcome"""
    trade_num: int
    entry_balance: float
    risk_amount: float
    outcome: str  # 'win' or 'loss'
    pnl: float
    exit_balance: float
    drawdown_pct: float
    peak_balance: float


@dataclass
class TradingCareer:
    """Complete trading career statistics"""
    trades: List[TradeResult]
    final_balance: float
    max_drawdown: float
    peak_balance: float
    total_trades: int
    wins: int
    losses: int
    blown_up: bool  # Account went to zero or below threshold
    risk_per_trade: float

    @property
    def win_rate(self) -> float:
        return self.wins / self.total_trades if self.total_trades > 0 else 0

    @property
    def return_pct(self) -> float:
        return ((self.final_balance / 10000) - 1) * 100  # Assuming 10k start

    @property
    def equity_curve(self) -> List[float]:
        return [10000] + [t.exit_balance for t in self.trades]


class TradingSimulator:
    """
    Monte Carlo Trading Simulator

    Simulates trading careers with configurable:
    - Win rate
    - Risk:Reward ratio
    - Position sizing (% risk per trade)
    - Number of trades
    """

    def __init__(
        self,
        starting_balance: float = 10000,
        win_rate: float = 0.50,
        reward_risk_ratio: float = 2.0,
        risk_per_trade_pct: float = 2.0,
        blow_up_threshold: float = 0.10,  # 90% loss = blown up
        seed: Optional[int] = None
    ):
        self.starting_balance = starting_balance
        self.win_rate = win_rate
        self.rr_ratio = reward_risk_ratio
        self.risk_pct = risk_per_trade_pct / 100
        self.blow_up_threshold = blow_up_threshold * starting_balance

        if seed is not None:
            np.random.seed(seed)
            random.seed(seed)

    def calculate_expected_value(self) -> float:
        """Calculate expected value per dollar risked"""
        ev = (self.win_rate * self.rr_ratio) - ((1 - self.win_rate) * 1)
        return ev

    def calculate_kelly(self) -> float:
        """Calculate Kelly Criterion optimal bet size"""
        # Kelly = (bp - q) / b
        # b = odds received on bet (rr_ratio)
        # p = probability of winning
        # q = probability of losing (1-p)
        b = self.rr_ratio
        p = self.win_rate
        q = 1 - p
        kelly = (b * p - q) / b
        return max(0, kelly)  # Can't be negative

    def simulate_career(self, num_trades: int = 500) -> TradingCareer:
        """Simulate a single trading career"""
        balance = self.starting_balance
        peak = balance
        max_dd = 0
        trades = []
        wins = 0
        losses = 0
        blown_up = False

        for i in range(num_trades):
            if balance <= self.blow_up_threshold:
                blown_up = True
                break

            # Calculate risk amount
            risk_amount = balance * self.risk_pct

            # Determine outcome
            is_win = random.random() < self.win_rate

            if is_win:
                pnl = risk_amount * self.rr_ratio
                outcome = 'win'
                wins += 1
            else:
                pnl = -risk_amount
                outcome = 'loss'
                losses += 1

            new_balance = balance + pnl

            # Track peak and drawdown
            if new_balance > peak:
                peak = new_balance

            current_dd = (peak - new_balance) / peak * 100
            if current_dd > max_dd:
                max_dd = current_dd

            trade = TradeResult(
                trade_num=i + 1,
                entry_balance=balance,
                risk_amount=risk_amount,
                outcome=outcome,
                pnl=pnl,
                exit_balance=new_balance,
                drawdown_pct=current_dd,
                peak_balance=peak
            )
            trades.append(trade)
            balance = new_balance

        return TradingCareer(
            trades=trades,
            final_balance=balance,
            max_drawdown=max_dd,
            peak_balance=peak,
            total_trades=len(trades),
            wins=wins,
            losses=losses,
            blown_up=blown_up,
            risk_per_trade=self.risk_pct * 100
        )

    def monte_carlo(self, num_simulations: int = 1000, trades_per_sim: int = 500) -> List[TradingCareer]:
        """Run Monte Carlo simulation of many trading careers"""
        careers = []
        for _ in range(num_simulations):
            career = self.simulate_career(trades_per_sim)
            careers.append(career)
        return careers


def calculate_drawdown_recovery(loss_pct: float) -> float:
    """Calculate % gain needed to recover from a % loss"""
    if loss_pct >= 100:
        return float('inf')
    remaining = 1 - (loss_pct / 100)
    recovery_needed = (1 / remaining) - 1
    return recovery_needed * 100


def risk_of_ruin_formula(win_rate: float, rr_ratio: float, risk_pct: float, ruin_level: float = 0.5) -> float:
    """
    Calculate probability of hitting ruin level before doubling account.
    Uses simplified formula for equal bet sizing.

    ruin_level: fraction of account that constitutes 'ruin' (0.5 = 50% loss)
    """
    # Edge per trade
    edge = (win_rate * rr_ratio) - (1 - win_rate)

    if edge <= 0:
        return 1.0  # Guaranteed ruin with negative edge

    # Units to ruin and target
    units_to_ruin = int((1 - ruin_level) / (risk_pct / 100))
    units_to_target = int(1 / (risk_pct / 100))  # Double account

    # Probability of winning a single "unit"
    p = win_rate
    q = 1 - win_rate

    if abs(p - q) < 0.0001:  # 50-50
        return units_to_ruin / (units_to_ruin + units_to_target)

    ratio = q / p
    ror = (ratio ** units_to_target - ratio ** (units_to_target + units_to_ruin)) / (1 - ratio ** (units_to_target + units_to_ruin))

    return min(1.0, max(0.0, ror))


# Utility functions for analysis
def calculate_cagr(start: float, end: float, years: float) -> float:
    """Calculate Compound Annual Growth Rate"""
    if start <= 0 or end <= 0 or years <= 0:
        return 0
    return ((end / start) ** (1 / years) - 1) * 100


def calculate_sharpe(returns: List[float], risk_free_rate: float = 0.02) -> float:
    """Calculate Sharpe Ratio"""
    if len(returns) < 2:
        return 0
    excess_returns = [r - risk_free_rate/252 for r in returns]  # Daily adjustment
    mean_excess = np.mean(excess_returns)
    std_excess = np.std(excess_returns)
    if std_excess == 0:
        return 0
    return (mean_excess / std_excess) * np.sqrt(252)  # Annualized


if __name__ == "__main__":
    # Quick test
    sim = TradingSimulator(win_rate=0.50, reward_risk_ratio=2.0, risk_per_trade_pct=2.0)
    print(f"Expected Value per $1 risked: ${sim.calculate_expected_value():.2f}")
    print(f"Kelly Criterion optimal size: {sim.calculate_kelly()*100:.1f}%")

    career = sim.simulate_career(500)
    print(f"\nSample Career:")
    print(f"  Final Balance: ${career.final_balance:,.2f}")
    print(f"  Return: {career.return_pct:.1f}%")
    print(f"  Max Drawdown: {career.max_drawdown:.1f}%")
    print(f"  Win Rate: {career.win_rate*100:.1f}%")
