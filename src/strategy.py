"""
Stake Betting Strategy - Core Implementation
=============================================

This module demonstrates the core betting strategy implementation in Python,
showcasing algorithmic thinking, mathematical concepts, and clean code practices.

Author: Anik Kumar Ghosh
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import math


class ProgressionType(Enum):
    """Betting progression strategies"""
    FLAT = "flat"
    MARTINGALE = "martingale"
    FIBONACCI = "fibonacci"
    DALEMBERT = "dalembert"


class BetOutcome(Enum):
    """Possible bet outcomes"""
    WIN = "win"
    LOSS = "loss"


@dataclass
class StrategyConfig:
    """Configuration for betting strategy"""
    initial_bankroll: float
    risk_percentage: float  # Percentage of bankroll to risk per bet
    stop_loss_percentage: float
    take_profit_percentage: float
    progression_type: ProgressionType
    max_bet_multiplier: float
    max_consecutive_losses: int
    max_session_duration: int  # seconds


@dataclass
class BetResult:
    """Result of a single bet"""
    bet_id: str
    amount: float
    multiplier: float
    outcome: BetOutcome
    profit: float
    bankroll_after: float
    timestamp: datetime


@dataclass
class SessionMetrics:
    """Performance metrics for a session"""
    total_bets: int = 0
    wins: int = 0
    losses: int = 0
    win_rate: float = 0.0
    total_profit: float = 0.0
    roi: float = 0.0
    max_drawdown: float = 0.0
    current_streak: int = 0
    largest_win: float = 0.0
    largest_loss: float = 0.0


class BettingCalculator:
    """
    Intelligent bet size calculation based on current bankroll and strategy.
    
    Implements multiple progression systems with built-in safety caps.
    """
    
    def __init__(self, config: StrategyConfig):
        self.config = config
        self.fibonacci_sequence = self._generate_fibonacci(20)
    
    def calculate_optimal_bet(
        self, 
        current_bankroll: float,
        consecutive_losses: int,
        current_streak: int
    ) -> float:
        """
        Calculate optimal bet size based on current conditions.
        
        Args:
            current_bankroll: Current available bankroll
            consecutive_losses: Number of consecutive losses
            current_streak: Current win/loss streak (positive = wins, negative = losses)
        
        Returns:
            Calculated bet amount
        """
        # Base bet as percentage of current bankroll
        base_amount = current_bankroll * self.config.risk_percentage
        
        # Calculate multiplier based on progression type
        multiplier = self._calculate_multiplier(
            consecutive_losses,
            self.config.progression_type
        )
        
        # Apply multiplier
        proposed_bet = base_amount * multiplier
        
        # Safety cap: never bet more than max multiplier of bankroll
        max_allowed_bet = current_bankroll * self.config.max_bet_multiplier
        
        return min(proposed_bet, max_allowed_bet)
    
    def _calculate_multiplier(
        self, 
        losses: int, 
        progression_type: ProgressionType
    ) -> float:
        """Calculate betting multiplier based on progression type"""
        if progression_type == ProgressionType.FLAT:
            return 1.0
        
        elif progression_type == ProgressionType.MARTINGALE:
            # Double after each loss, capped at 8x
            return min(2 ** losses, 8.0)
        
        elif progression_type == ProgressionType.FIBONACCI:
            # Use fibonacci sequence
            index = min(losses, len(self.fibonacci_sequence) - 1)
            return float(self.fibonacci_sequence[index])
        
        elif progression_type == ProgressionType.DALEMBERT:
            # Linear progression
            return 1.0 + (losses * 0.5)
        
        return 1.0
    
    @staticmethod
    def _generate_fibonacci(n: int) -> List[int]:
        """Generate fibonacci sequence"""
        if n <= 0:
            return []
        elif n == 1:
            return [1]
        
        sequence = [1, 1]
        for i in range(2, n):
            sequence.append(sequence[i-1] + sequence[i-2])
        
        return sequence


class RiskManager:
    """
    Advanced risk management system with multiple safety layers.
    
    Implements stop-loss, take-profit, drawdown protection, and
    consecutive loss limits.
    """
    
    def __init__(self, config: StrategyConfig, starting_bankroll: float):
        self.config = config
        self.starting_bankroll = starting_bankroll
        self.peak_bankroll = starting_bankroll
    
    def should_continue_betting(
        self,
        current_bankroll: float,
        total_profit: float,
        consecutive_losses: int
    ) -> Tuple[bool, Optional[str]]:
        """
        Evaluate if betting should continue.
        
        Returns:
            Tuple of (should_continue, reason_if_stop)
        """
        # Check stop-loss
        loss_percentage = ((self.starting_bankroll - current_bankroll) / 
                          self.starting_bankroll) * 100
        
        if loss_percentage >= self.config.stop_loss_percentage:
            return False, f"Stop-loss triggered: {loss_percentage:.2f}% loss"
        
        # Check take-profit
        profit_percentage = (total_profit / self.starting_bankroll) * 100
        
        if profit_percentage >= self.config.take_profit_percentage:
            return False, f"Take-profit achieved: {profit_percentage:.2f}% gain"
        
        # Check consecutive losses
        if consecutive_losses >= self.config.max_consecutive_losses:
            return False, f"Max consecutive losses reached: {consecutive_losses}"
        
        # Check bankroll sufficiency
        min_bet = current_bankroll * self.config.risk_percentage
        if min_bet > current_bankroll:
            return False, "Insufficient bankroll for next bet"
        
        return True, None
    
    def calculate_risk_of_ruin(
        self,
        current_bankroll: float,
        target_profit: float,
        win_probability: float = 0.49
    ) -> float:
        """
        Calculate probability of losing entire bankroll before reaching target.
        
        Uses the gambler's ruin formula.
        """
        p = win_probability
        q = 1 - p
        
        if p == 0.5:
            return target_profit / (current_bankroll + target_profit)
        
        ratio = q / p
        a = current_bankroll
        c = target_profit
        
        try:
            numerator = (ratio ** a) - (ratio ** (a + c))
            denominator = 1 - (ratio ** (a + c))
            return numerator / denominator
        except (OverflowError, ZeroDivisionError):
            return 1.0  # High risk
    
    def update_peak(self, current_bankroll: float) -> None:
        """Update peak bankroll for drawdown calculation"""
        self.peak_bankroll = max(self.peak_bankroll, current_bankroll)
    
    def calculate_current_drawdown(self, current_bankroll: float) -> float:
        """Calculate current drawdown from peak"""
        if self.peak_bankroll == 0:
            return 0.0
        return ((self.peak_bankroll - current_bankroll) / self.peak_bankroll) * 100


class AnalyticsTracker:
    """
    Real-time performance analytics and metrics tracking.
    
    Tracks all bets, calculates statistics, and generates reports.
    """
    
    def __init__(self, starting_bankroll: float):
        self.starting_bankroll = starting_bankroll
        self.results: List[BetResult] = []
        self.metrics = SessionMetrics()
    
    def update_metrics(self, result: BetResult) -> None:
        """Update metrics with new bet result"""
        self.results.append(result)
        self.metrics.total_bets += 1
        
        if result.outcome == BetOutcome.WIN:
            self.metrics.wins += 1
            self.metrics.current_streak = max(0, self.metrics.current_streak) + 1
            self.metrics.largest_win = max(self.metrics.largest_win, result.profit)
        else:
            self.metrics.losses += 1
            self.metrics.current_streak = min(0, self.metrics.current_streak) - 1
            self.metrics.largest_loss = min(self.metrics.largest_loss, result.profit)
        
        # Calculate win rate
        self.metrics.win_rate = (self.metrics.wins / self.metrics.total_bets) * 100
        
        # Calculate total profit and ROI
        self.metrics.total_profit = result.bankroll_after - self.starting_bankroll
        self.metrics.roi = (self.metrics.total_profit / self.starting_bankroll) * 100
        
        # Update max drawdown
        self._update_max_drawdown()
    
    def _update_max_drawdown(self) -> None:
        """Calculate maximum drawdown from peak"""
        if not self.results:
            return
        
        peak = self.results[0].bankroll_after
        max_dd = 0.0
        
        for result in self.results:
            peak = max(peak, result.bankroll_after)
            drawdown = ((peak - result.bankroll_after) / peak) * 100
            max_dd = max(max_dd, drawdown)
        
        self.metrics.max_drawdown = max_dd
    
    def get_consecutive_losses(self) -> int:
        """Get current number of consecutive losses"""
        if self.metrics.current_streak >= 0:
            return 0
        return abs(self.metrics.current_streak)
    
    def generate_report(self) -> str:
        """Generate formatted performance report"""
        duration = 0
        if len(self.results) > 1:
            duration = (self.results[-1].timestamp - 
                       self.results[0].timestamp).total_seconds() / 60
        
        report = f"""
╔══════════════════════════════════════════════════════════════╗
║                    SESSION REPORT                             ║
╚══════════════════════════════════════════════════════════════╝

📊 PERFORMANCE METRICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Bets:         {self.metrics.total_bets}
Wins / Losses:      {self.metrics.wins} / {self.metrics.losses}
Win Rate:           {self.metrics.win_rate:.2f}%
Total Profit:       ${self.metrics.total_profit:.2f}
ROI:                {self.metrics.roi:.2f}%
Max Drawdown:       {self.metrics.max_drawdown:.2f}%
Current Streak:     {self.metrics.current_streak}
Largest Win:        ${self.metrics.largest_win:.2f}
Largest Loss:       ${self.metrics.largest_loss:.2f}
Session Duration:   {duration:.2f} minutes
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """.strip()
        
        return report
    
    def calculate_sharpe_ratio(self, risk_free_rate: float = 0.0) -> float:
        """Calculate Sharpe ratio for risk-adjusted returns"""
        if not self.results or len(self.results) < 2:
            return 0.0
        
        returns = [r.profit / self.starting_bankroll for r in self.results]
        avg_return = sum(returns) / len(returns)
        
        variance = sum((r - avg_return) ** 2 for r in returns) / len(returns)
        std_dev = math.sqrt(variance)
        
        if std_dev == 0:
            return 0.0
        
        return (avg_return - risk_free_rate) / std_dev


class KellyCriterion:
    """
    Kelly Criterion implementation for optimal bet sizing.
    
    Calculates mathematically optimal bet size based on edge and odds.
    """
    
    @staticmethod
    def calculate_full_kelly(
        win_probability: float,
        win_amount: float,
        loss_amount: float
    ) -> float:
        """
        Calculate full Kelly percentage.
        
        Formula: f* = (p * b - q) / b
        where b = win_amount / loss_amount
        """
        p = win_probability
        q = 1 - p
        b = win_amount / loss_amount
        
        kelly_fraction = (p * b - q) / b
        
        return max(0.0, kelly_fraction)  # Never negative
    
    @staticmethod
    def calculate_fractional_kelly(
        win_probability: float,
        win_amount: float,
        loss_amount: float,
        fraction: float = 0.25
    ) -> float:
        """
        Calculate fractional Kelly (safer than full Kelly).
        
        Quarter Kelly (0.25) is commonly used to reduce variance.
        """
        full_kelly = KellyCriterion.calculate_full_kelly(
            win_probability, win_amount, loss_amount
        )
        return full_kelly * fraction


def calculate_expected_value(
    win_probability: float,
    win_amount: float,
    loss_probability: float,
    loss_amount: float
) -> float:
    """
    Calculate expected value of a bet.
    
    EV = (Win% × Win Amount) - (Loss% × Loss Amount)
    """
    return (win_probability * win_amount) - (loss_probability * loss_amount)


def simulate_session(
    config: StrategyConfig,
    num_bets: int = 100,
    win_probability: float = 0.49
) -> SessionMetrics:
    """
    Simulate a betting session for testing.
    
    Useful for backtesting strategies without real money.
    """
    import random
    
    calculator = BettingCalculator(config)
    risk_manager = RiskManager(config, config.initial_bankroll)
    analytics = AnalyticsTracker(config.initial_bankroll)
    
    current_bankroll = config.initial_bankroll
    consecutive_losses = 0
    
    for i in range(num_bets):
        # Check if should continue
        should_continue, reason = risk_manager.should_continue_betting(
            current_bankroll,
            current_bankroll - config.initial_bankroll,
            consecutive_losses
        )
        
        if not should_continue:
            print(f"Session ended: {reason}")
            break
        
        # Calculate bet
        bet_amount = calculator.calculate_optimal_bet(
            current_bankroll,
            consecutive_losses,
            analytics.metrics.current_streak
        )
        
        # Simulate bet outcome
        won = random.random() < win_probability
        
        if won:
            profit = bet_amount * 0.98  # 2% house edge
            current_bankroll += profit
            consecutive_losses = 0
            outcome = BetOutcome.WIN
        else:
            profit = -bet_amount
            current_bankroll += profit
            consecutive_losses += 1
            outcome = BetOutcome.LOSS
        
        # Record result
        result = BetResult(
            bet_id=f"sim_{i}",
            amount=bet_amount,
            multiplier=1.98 if won else 0,
            outcome=outcome,
            profit=profit,
            bankroll_after=current_bankroll,
            timestamp=datetime.now()
        )
        
        analytics.update_metrics(result)
        risk_manager.update_peak(current_bankroll)
    
    return analytics.metrics


if __name__ == "__main__":
    # Example usage and demonstration
    print("🎲 Stake Betting Strategy - Python Implementation\n")
    
    # Configure strategy
    config = StrategyConfig(
        initial_bankroll=1000.0,
        risk_percentage=0.02,  # 2% per bet
        stop_loss_percentage=20.0,
        take_profit_percentage=15.0,
        progression_type=ProgressionType.FIBONACCI,
        max_bet_multiplier=0.05,
        max_consecutive_losses=5,
        max_session_duration=3600
    )
    
    print("Running simulation with Fibonacci progression...\n")
    metrics = simulate_session(config, num_bets=50)
    
    # Create analytics tracker for report
    tracker = AnalyticsTracker(config.initial_bankroll)
    tracker.metrics = metrics
    
    print(tracker.generate_report())
    
    # Calculate risk metrics
    risk_manager = RiskManager(config, config.initial_bankroll)
    ror = risk_manager.calculate_risk_of_ruin(
        config.initial_bankroll,
        config.initial_bankroll * 0.2  # 20% profit target
    )
    
    print(f"\n📊 RISK ANALYSIS")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Risk of Ruin:       {ror*100:.2f}%")
    print(f"Risk Level:         {'HIGH' if ror > 0.1 else 'MEDIUM' if ror > 0.05 else 'LOW'}")
    
    # Kelly Criterion example
    kelly_pct = KellyCriterion.calculate_fractional_kelly(
        win_probability=0.49,
        win_amount=1.0,
        loss_amount=1.0,
        fraction=0.25  # Quarter Kelly
    )
    print(f"\nOptimal Kelly %:    {kelly_pct*100:.2f}% of bankroll")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
