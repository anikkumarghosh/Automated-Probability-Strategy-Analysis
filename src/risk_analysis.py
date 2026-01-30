"""
Risk Analysis Module
====================

Advanced risk metrics and analysis tools for betting strategy evaluation.
Implements Value at Risk (VaR), Monte Carlo simulation, and portfolio theory.

Author: Anik Kumar Ghosh
"""

import numpy as np
from typing import List, Dict, Tuple
from dataclasses import dataclass
from scipy import stats
import math


@dataclass
class VaRResult:
    """Value at Risk calculation result"""
    var_95: float  # 95% confidence VaR
    var_99: float  # 99% confidence VaR
    cvar_95: float  # Conditional VaR (Expected Shortfall)
    method: str


@dataclass
class MonteCarloResult:
    """Monte Carlo simulation results"""
    mean_profit: float
    median_profit: float
    std_deviation: float
    profit_probability: float
    ruin_probability: float
    percentile_5: float
    percentile_95: float
    simulation_count: int


class ValueAtRiskCalculator:
    """
    Calculate Value at Risk (VaR) using multiple methods.
    
    VaR represents the maximum expected loss over a time period
    at a given confidence level.
    """
    
    @staticmethod
    def calculate_parametric_var(
        returns: List[float],
        confidence_level: float = 0.95,
        investment: float = 1000.0
    ) -> VaRResult:
        """
        Calculate VaR using parametric method (assumes normal distribution).
        
        Args:
            returns: List of historical returns
            confidence_level: Confidence level (e.g., 0.95 for 95%)
            investment: Investment amount
        
        Returns:
            VaRResult with VaR values
        """
        if not returns:
            return VaRResult(0, 0, 0, "parametric")
        
        # Calculate mean and standard deviation
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        
        # Calculate z-scores for confidence levels
        z_95 = stats.norm.ppf(1 - 0.95)  # -1.645
        z_99 = stats.norm.ppf(1 - 0.99)  # -2.326
        
        # Calculate VaR
        var_95 = investment * (mean_return + z_95 * std_return)
        var_99 = investment * (mean_return + z_99 * std_return)
        
        # Calculate Conditional VaR (CVaR) - expected loss beyond VaR
        cvar_95 = investment * (mean_return - std_return * 
                                stats.norm.pdf(z_95) / (1 - confidence_level))
        
        return VaRResult(
            var_95=abs(var_95),
            var_99=abs(var_99),
            cvar_95=abs(cvar_95),
            method="parametric"
        )
    
    @staticmethod
    def calculate_historical_var(
        returns: List[float],
        confidence_level: float = 0.95,
        investment: float = 1000.0
    ) -> VaRResult:
        """
        Calculate VaR using historical simulation method.
        
        This method uses actual historical data without assumptions
        about distribution.
        """
        if not returns:
            return VaRResult(0, 0, 0, "historical")
        
        sorted_returns = sorted(returns)
        
        # Find percentiles
        var_95_idx = int(len(sorted_returns) * 0.05)
        var_99_idx = int(len(sorted_returns) * 0.01)
        
        var_95 = abs(sorted_returns[var_95_idx] * investment)
        var_99 = abs(sorted_returns[var_99_idx] * investment)
        
        # Calculate CVaR (average of losses beyond VaR)
        losses_beyond_var = [r for r in returns if r < sorted_returns[var_95_idx]]
        cvar_95 = abs(np.mean(losses_beyond_var) * investment) if losses_beyond_var else 0
        
        return VaRResult(
            var_95=var_95,
            var_99=var_99,
            cvar_95=cvar_95,
            method="historical"
        )


class MonteCarloSimulator:
    """
    Monte Carlo simulation for strategy testing.
    
    Runs thousands of simulated sessions to understand
    probability distributions of outcomes.
    """
    
    def __init__(self, initial_bankroll: float, risk_per_bet: float):
        self.initial_bankroll = initial_bankroll
        self.risk_per_bet = risk_per_bet
    
    def simulate_sessions(
        self,
        num_simulations: int = 10000,
        bets_per_session: int = 100,
        win_probability: float = 0.49,
        stop_loss_pct: float = 0.20,
        take_profit_pct: float = 0.15
    ) -> MonteCarloResult:
        """
        Run Monte Carlo simulation of betting sessions.
        
        Args:
            num_simulations: Number of sessions to simulate
            bets_per_session: Maximum bets per session
            win_probability: Probability of winning each bet
            stop_loss_pct: Stop loss percentage
            take_profit_pct: Take profit percentage
        
        Returns:
            MonteCarloResult with aggregated statistics
        """
        final_bankrolls = []
        ruin_count = 0
        
        for _ in range(num_simulations):
            bankroll = self.initial_bankroll
            
            for _ in range(bets_per_session):
                # Check stop conditions
                profit_pct = ((bankroll - self.initial_bankroll) / 
                             self.initial_bankroll)
                
                if profit_pct <= -stop_loss_pct:
                    break  # Stop loss hit
                
                if profit_pct >= take_profit_pct:
                    break  # Take profit hit
                
                if bankroll <= 0:
                    ruin_count += 1
                    bankroll = 0
                    break
                
                # Place bet
                bet_amount = bankroll * self.risk_per_bet
                
                # Simulate outcome
                if np.random.random() < win_probability:
                    bankroll += bet_amount * 0.98  # 2% house edge
                else:
                    bankroll -= bet_amount
            
            final_bankrolls.append(bankroll)
        
        # Calculate statistics
        profits = [b - self.initial_bankroll for b in final_bankrolls]
        
        return MonteCarloResult(
            mean_profit=np.mean(profits),
            median_profit=np.median(profits),
            std_deviation=np.std(profits),
            profit_probability=sum(1 for p in profits if p > 0) / num_simulations,
            ruin_probability=ruin_count / num_simulations,
            percentile_5=np.percentile(profits, 5),
            percentile_95=np.percentile(profits, 95),
            simulation_count=num_simulations
        )
    
    def calculate_probability_of_target(
        self,
        target_profit: float,
        num_simulations: int = 10000,
        **kwargs
    ) -> float:
        """Calculate probability of reaching target profit"""
        result = self.simulate_sessions(num_simulations, **kwargs)
        
        # Run simulations and count successes
        successes = 0
        for _ in range(num_simulations):
            final_bankroll = self._simulate_single_session(**kwargs)
            if final_bankroll >= self.initial_bankroll + target_profit:
                successes += 1
        
        return successes / num_simulations
    
    def _simulate_single_session(
        self,
        bets_per_session: int = 100,
        win_probability: float = 0.49,
        stop_loss_pct: float = 0.20,
        take_profit_pct: float = 0.15
    ) -> float:
        """Simulate a single session"""
        bankroll = self.initial_bankroll
        
        for _ in range(bets_per_session):
            profit_pct = (bankroll - self.initial_bankroll) / self.initial_bankroll
            
            if profit_pct <= -stop_loss_pct or profit_pct >= take_profit_pct:
                break
            
            if bankroll <= 0:
                break
            
            bet_amount = bankroll * self.risk_per_bet
            
            if np.random.random() < win_probability:
                bankroll += bet_amount * 0.98
            else:
                bankroll -= bet_amount
        
        return bankroll


class DrawdownAnalyzer:
    """
    Analyze drawdown characteristics of a betting strategy.
    
    Drawdown is the peak-to-trough decline during a specific period.
    """
    
    @staticmethod
    def calculate_max_drawdown(equity_curve: List[float]) -> Dict[str, float]:
        """
        Calculate maximum drawdown and related metrics.
        
        Args:
            equity_curve: List of bankroll values over time
        
        Returns:
            Dictionary with drawdown metrics
        """
        if not equity_curve:
            return {"max_drawdown": 0, "max_drawdown_duration": 0}
        
        peak = equity_curve[0]
        max_dd = 0
        max_dd_duration = 0
        current_dd_duration = 0
        dd_start_idx = 0
        
        for i, value in enumerate(equity_curve):
            if value > peak:
                peak = value
                current_dd_duration = 0
            else:
                current_dd_duration = i - dd_start_idx
                dd = (peak - value) / peak
                
                if dd > max_dd:
                    max_dd = dd
                    max_dd_duration = current_dd_duration
        
        return {
            "max_drawdown": max_dd * 100,
            "max_drawdown_duration": max_dd_duration,
            "peak_value": peak,
            "current_drawdown": ((peak - equity_curve[-1]) / peak) * 100
        }
    
    @staticmethod
    def calculate_calmar_ratio(
        annual_return: float,
        max_drawdown: float
    ) -> float:
        """
        Calculate Calmar Ratio (return / max drawdown).
        
        Higher is better. Values > 1 are good, > 3 are excellent.
        """
        if max_drawdown == 0:
            return float('inf')
        return annual_return / max_drawdown
    
    @staticmethod
    def calculate_ulcer_index(equity_curve: List[float]) -> float:
        """
        Calculate Ulcer Index - a measure of downside volatility.
        
        Lower is better. Measures depth and duration of drawdowns.
        """
        if not equity_curve:
            return 0
        
        squared_drawdowns = []
        peak = equity_curve[0]
        
        for value in equity_curve:
            peak = max(peak, value)
            drawdown_pct = ((peak - value) / peak) * 100
            squared_drawdowns.append(drawdown_pct ** 2)
        
        return math.sqrt(sum(squared_drawdowns) / len(squared_drawdowns))


class PortfolioTheory:
    """
    Apply portfolio theory concepts to betting strategies.
    
    Includes Sharpe ratio, Sortino ratio, and correlation analysis.
    """
    
    @staticmethod
    def calculate_sharpe_ratio(
        returns: List[float],
        risk_free_rate: float = 0.0
    ) -> float:
        """
        Calculate Sharpe Ratio for risk-adjusted returns.
        
        Sharpe = (Mean Return - Risk Free Rate) / Std Deviation
        
        > 1.0 is good, > 2.0 is very good, > 3.0 is excellent
        """
        if not returns:
            return 0.0
        
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0.0
        
        return (mean_return - risk_free_rate) / std_return
    
    @staticmethod
    def calculate_sortino_ratio(
        returns: List[float],
        target_return: float = 0.0
    ) -> float:
        """
        Calculate Sortino Ratio (only considers downside deviation).
        
        Better than Sharpe for asymmetric returns.
        """
        if not returns:
            return 0.0
        
        mean_return = np.mean(returns)
        
        # Calculate downside deviation (only negative returns)
        downside_returns = [r for r in returns if r < target_return]
        
        if not downside_returns:
            return float('inf')
        
        downside_deviation = np.std(downside_returns)
        
        if downside_deviation == 0:
            return float('inf')
        
        return (mean_return - target_return) / downside_deviation
    
    @staticmethod
    def calculate_omega_ratio(
        returns: List[float],
        threshold: float = 0.0
    ) -> float:
        """
        Calculate Omega Ratio (probability-weighted ratio of gains vs losses).
        
        Values > 1 indicate gains exceed losses.
        """
        gains = sum(r - threshold for r in returns if r > threshold)
        losses = sum(threshold - r for r in returns if r < threshold)
        
        if losses == 0:
            return float('inf')
        
        return gains / losses
    
    @staticmethod
    def calculate_information_ratio(
        strategy_returns: List[float],
        benchmark_returns: List[float]
    ) -> float:
        """
        Calculate Information Ratio (excess return per unit of tracking error).
        
        Measures performance vs benchmark.
        """
        if len(strategy_returns) != len(benchmark_returns):
            raise ValueError("Return series must be same length")
        
        excess_returns = [s - b for s, b in zip(strategy_returns, benchmark_returns)]
        
        mean_excess = np.mean(excess_returns)
        tracking_error = np.std(excess_returns)
        
        if tracking_error == 0:
            return 0.0
        
        return mean_excess / tracking_error


def demonstrate_risk_analysis():
    """Demonstrate risk analysis tools"""
    print("🔍 Risk Analysis Demonstration\n")
    print("=" * 70)
    
    # Sample return data
    np.random.seed(42)
    returns = np.random.normal(0.001, 0.02, 100).tolist()
    
    # Value at Risk
    print("\n📊 VALUE AT RISK (VaR)")
    print("-" * 70)
    var_calc = ValueAtRiskCalculator()
    var_result = var_calc.calculate_parametric_var(returns, investment=1000)
    
    print(f"95% VaR:            ${var_result.var_95:.2f}")
    print(f"99% VaR:            ${var_result.var_99:.2f}")
    print(f"95% CVaR:           ${var_result.cvar_95:.2f}")
    print(f"Method:             {var_result.method}")
    
    # Monte Carlo Simulation
    print("\n🎲 MONTE CARLO SIMULATION (10,000 runs)")
    print("-" * 70)
    mc_sim = MonteCarloSimulator(initial_bankroll=1000, risk_per_bet=0.02)
    mc_result = mc_sim.simulate_sessions(num_simulations=10000)
    
    print(f"Mean Profit:        ${mc_result.mean_profit:.2f}")
    print(f"Median Profit:      ${mc_result.median_profit:.2f}")
    print(f"Std Deviation:      ${mc_result.std_deviation:.2f}")
    print(f"Profit Probability: {mc_result.profit_probability*100:.2f}%")
    print(f"Ruin Probability:   {mc_result.ruin_probability*100:.2f}%")
    print(f"5th Percentile:     ${mc_result.percentile_5:.2f}")
    print(f"95th Percentile:    ${mc_result.percentile_95:.2f}")
    
    # Drawdown Analysis
    print("\n📉 DRAWDOWN ANALYSIS")
    print("-" * 70)
    equity_curve = [1000 + r * 1000 for r in np.cumsum(returns)]
    dd_metrics = DrawdownAnalyzer.calculate_max_drawdown(equity_curve)
    
    print(f"Max Drawdown:       {dd_metrics['max_drawdown']:.2f}%")
    print(f"DD Duration:        {dd_metrics['max_drawdown_duration']} bets")
    print(f"Peak Value:         ${dd_metrics['peak_value']:.2f}")
    print(f"Current DD:         {dd_metrics['current_drawdown']:.2f}%")
    
    ulcer = DrawdownAnalyzer.calculate_ulcer_index(equity_curve)
    print(f"Ulcer Index:        {ulcer:.2f}")
    
    # Portfolio Metrics
    print("\n💼 PORTFOLIO THEORY METRICS")
    print("-" * 70)
    sharpe = PortfolioTheory.calculate_sharpe_ratio(returns)
    sortino = PortfolioTheory.calculate_sortino_ratio(returns)
    omega = PortfolioTheory.calculate_omega_ratio(returns)
    
    print(f"Sharpe Ratio:       {sharpe:.3f}")
    print(f"Sortino Ratio:      {sortino:.3f}")
    print(f"Omega Ratio:        {omega:.3f}")
    
    # Assessment
    print("\n⚖️ RISK ASSESSMENT")
    print("-" * 70)
    
    if mc_result.profit_probability > 0.6:
        print("✅ High probability of profit")
    elif mc_result.profit_probability > 0.5:
        print("⚠️ Marginal probability of profit")
    else:
        print("❌ Low probability of profit")
    
    if var_result.var_95 < 200:
        print("✅ Acceptable risk level (95% VaR)")
    else:
        print("⚠️ High risk level (95% VaR)")
    
    if sharpe > 1.0:
        print("✅ Good risk-adjusted returns (Sharpe > 1)")
    else:
        print("⚠️ Poor risk-adjusted returns (Sharpe < 1)")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    demonstrate_risk_analysis()
