"""
Visualization Module
====================

Data visualization tools for analyzing betting strategy performance.
Creates charts and graphs for equity curves, drawdowns, and distributions.

Author: Anik Kumar Ghosh
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime, timedelta


# Set style for professional-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


class PerformanceVisualizer:
    """
    Create visualizations for strategy performance analysis.
    """
    
    @staticmethod
    def plot_equity_curve(
        bankroll_history: List[float],
        timestamps: List[datetime] = None,
        title: str = "Equity Curve",
        show_drawdown: bool = True
    ) -> None:
        """
        Plot equity curve with optional drawdown visualization.
        
        Args:
            bankroll_history: List of bankroll values over time
            timestamps: Optional timestamps for x-axis
            title: Chart title
            show_drawdown: Whether to show drawdown area
        """
        fig, ax = plt.subplots(figsize=(14, 7))
        
        if timestamps is None:
            x_axis = range(len(bankroll_history))
            x_label = "Bet Number"
        else:
            x_axis = timestamps
            x_label = "Time"
        
        # Plot equity curve
        ax.plot(x_axis, bankroll_history, 'b-', linewidth=2, label='Bankroll')
        
        # Calculate and plot running maximum (peak)
        running_max = np.maximum.accumulate(bankroll_history)
        ax.plot(x_axis, running_max, 'g--', alpha=0.5, linewidth=1, label='Peak')
        
        # Show drawdown if requested
        if show_drawdown:
            # Fill area between equity and peak
            ax.fill_between(x_axis, bankroll_history, running_max, 
                           alpha=0.3, color='red', label='Drawdown')
        
        # Add horizontal line at starting bankroll
        ax.axhline(y=bankroll_history[0], color='gray', linestyle=':', 
                   alpha=0.7, label='Starting Bankroll')
        
        ax.set_xlabel(x_label)
        ax.set_ylabel('Bankroll ($)')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('equity_curve.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    @staticmethod
    def plot_returns_distribution(
        returns: List[float],
        title: str = "Returns Distribution"
    ) -> None:
        """
        Plot histogram and kernel density estimate of returns.
        
        Args:
            returns: List of return values
            title: Chart title
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # Histogram
        ax1.hist(returns, bins=50, alpha=0.7, color='blue', edgecolor='black')
        ax1.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Zero Return')
        ax1.axvline(x=np.mean(returns), color='green', linestyle='--', 
                    linewidth=2, label=f'Mean: {np.mean(returns):.4f}')
        ax1.set_xlabel('Return')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Return Distribution (Histogram)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # KDE plot
        sns.kdeplot(returns, ax=ax2, fill=True, color='blue', alpha=0.5)
        ax2.axvline(x=0, color='red', linestyle='--', linewidth=2)
        ax2.axvline(x=np.mean(returns), color='green', linestyle='--', linewidth=2)
        ax2.set_xlabel('Return')
        ax2.set_ylabel('Density')
        ax2.set_title('Return Distribution (KDE)')
        ax2.grid(True, alpha=0.3)
        
        fig.suptitle(title, fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()
        plt.savefig('returns_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    @staticmethod
    def plot_win_loss_analysis(
        wins: List[float],
        losses: List[float]
    ) -> None:
        """
        Create box plots comparing win and loss distributions.
        
        Args:
            wins: List of winning bet profits
            losses: List of losing bet losses (as negative values)
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Box plot comparison
        data = [wins, [abs(x) for x in losses]]
        ax1.boxplot(data, labels=['Wins', 'Losses'])
        ax1.set_ylabel('Amount ($)')
        ax1.set_title('Win vs Loss Distribution')
        ax1.grid(True, alpha=0.3)
        
        # Statistics comparison
        categories = ['Mean', 'Median', 'Std Dev', 'Max']
        win_stats = [
            np.mean(wins),
            np.median(wins),
            np.std(wins),
            np.max(wins)
        ]
        loss_stats = [
            np.mean([abs(x) for x in losses]),
            np.median([abs(x) for x in losses]),
            np.std([abs(x) for x in losses]),
            np.max([abs(x) for x in losses])
        ]
        
        x = np.arange(len(categories))
        width = 0.35
        
        ax2.bar(x - width/2, win_stats, width, label='Wins', color='green', alpha=0.7)
        ax2.bar(x + width/2, loss_stats, width, label='Losses', color='red', alpha=0.7)
        ax2.set_ylabel('Amount ($)')
        ax2.set_title('Statistical Comparison')
        ax2.set_xticks(x)
        ax2.set_xticklabels(categories)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('win_loss_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    @staticmethod
    def plot_drawdown_analysis(
        bankroll_history: List[float]
    ) -> None:
        """
        Create detailed drawdown visualization.
        
        Args:
            bankroll_history: List of bankroll values
        """
        # Calculate drawdown
        running_max = np.maximum.accumulate(bankroll_history)
        drawdown = (running_max - bankroll_history) / running_max * 100
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
        
        # Equity curve with peak
        ax1.plot(bankroll_history, 'b-', linewidth=2, label='Bankroll')
        ax1.plot(running_max, 'g--', linewidth=1, label='Peak')
        ax1.fill_between(range(len(bankroll_history)), bankroll_history, running_max,
                        alpha=0.3, color='red')
        ax1.set_ylabel('Bankroll ($)')
        ax1.set_title('Equity Curve with Drawdown', fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Drawdown percentage
        ax2.fill_between(range(len(drawdown)), 0, drawdown, alpha=0.7, color='red')
        ax2.plot(drawdown, 'r-', linewidth=1)
        ax2.axhline(y=np.max(drawdown), color='darkred', linestyle='--', 
                   linewidth=2, label=f'Max DD: {np.max(drawdown):.2f}%')
        ax2.set_xlabel('Bet Number')
        ax2.set_ylabel('Drawdown (%)')
        ax2.set_title('Drawdown Over Time', fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.invert_yaxis()  # Drawdown shown as positive going down
        
        plt.tight_layout()
        plt.savefig('drawdown_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    @staticmethod
    def plot_rolling_metrics(
        returns: List[float],
        window: int = 20
    ) -> None:
        """
        Plot rolling statistics (mean, std dev, Sharpe ratio).
        
        Args:
            returns: List of returns
            window: Rolling window size
        """
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(14, 12), sharex=True)
        
        # Calculate rolling metrics
        rolling_mean = np.convolve(returns, np.ones(window)/window, mode='valid')
        rolling_std = [np.std(returns[i:i+window]) for i in range(len(returns)-window+1)]
        rolling_sharpe = [rolling_mean[i] / rolling_std[i] if rolling_std[i] != 0 else 0 
                         for i in range(len(rolling_mean))]
        
        x_axis = range(window-1, len(returns))
        
        # Rolling mean
        ax1.plot(x_axis, rolling_mean, 'b-', linewidth=2)
        ax1.axhline(y=0, color='red', linestyle='--', alpha=0.5)
        ax1.fill_between(x_axis, 0, rolling_mean, 
                        where=np.array(rolling_mean) > 0,
                        alpha=0.3, color='green', label='Positive')
        ax1.fill_between(x_axis, 0, rolling_mean, 
                        where=np.array(rolling_mean) < 0,
                        alpha=0.3, color='red', label='Negative')
        ax1.set_ylabel('Rolling Mean Return')
        ax1.set_title(f'Rolling Statistics (Window: {window})', fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Rolling std dev
        ax2.plot(x_axis, rolling_std, 'orange', linewidth=2)
        ax2.fill_between(x_axis, 0, rolling_std, alpha=0.3, color='orange')
        ax2.set_ylabel('Rolling Std Dev')
        ax2.set_title('Rolling Volatility')
        ax2.grid(True, alpha=0.3)
        
        # Rolling Sharpe ratio
        ax3.plot(x_axis, rolling_sharpe, 'purple', linewidth=2)
        ax3.axhline(y=0, color='red', linestyle='--', alpha=0.5)
        ax3.axhline(y=1, color='green', linestyle='--', alpha=0.5, label='Sharpe = 1')
        ax3.fill_between(x_axis, 0, rolling_sharpe,
                        where=np.array(rolling_sharpe) > 0,
                        alpha=0.3, color='green')
        ax3.set_xlabel('Bet Number')
        ax3.set_ylabel('Rolling Sharpe Ratio')
        ax3.set_title('Rolling Risk-Adjusted Returns')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('rolling_metrics.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    @staticmethod
    def plot_monte_carlo_results(
        simulation_results: List[float],
        initial_bankroll: float
    ) -> None:
        """
        Visualize Monte Carlo simulation results.
        
        Args:
            simulation_results: List of final bankrolls from simulations
            initial_bankroll: Starting bankroll
        """
        profits = [r - initial_bankroll for r in simulation_results]
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        
        # Histogram of final bankrolls
        ax1.hist(simulation_results, bins=50, alpha=0.7, color='blue', edgecolor='black')
        ax1.axvline(x=initial_bankroll, color='red', linestyle='--', 
                   linewidth=2, label='Starting Bankroll')
        ax1.axvline(x=np.median(simulation_results), color='green', linestyle='--',
                   linewidth=2, label='Median Outcome')
        ax1.set_xlabel('Final Bankroll ($)')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Distribution of Final Bankrolls')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Profit/Loss distribution
        ax2.hist(profits, bins=50, alpha=0.7, color='purple', edgecolor='black')
        ax2.axvline(x=0, color='red', linestyle='--', linewidth=2)
        ax2.axvline(x=np.mean(profits), color='green', linestyle='--',
                   linewidth=2, label=f'Mean: ${np.mean(profits):.2f}')
        ax2.set_xlabel('Profit/Loss ($)')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Profit/Loss Distribution')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Cumulative distribution
        sorted_profits = np.sort(profits)
        cumulative = np.arange(1, len(sorted_profits) + 1) / len(sorted_profits) * 100
        ax3.plot(sorted_profits, cumulative, 'b-', linewidth=2)
        ax3.axvline(x=0, color='red', linestyle='--', linewidth=2)
        ax3.axhline(y=50, color='green', linestyle='--', alpha=0.5)
        ax3.set_xlabel('Profit/Loss ($)')
        ax3.set_ylabel('Cumulative Probability (%)')
        ax3.set_title('Cumulative Distribution')
        ax3.grid(True, alpha=0.3)
        
        # Percentile analysis
        percentiles = [5, 10, 25, 50, 75, 90, 95]
        values = [np.percentile(profits, p) for p in percentiles]
        colors = ['darkred' if v < 0 else 'darkgreen' for v in values]
        
        ax4.bar(percentiles, values, color=colors, alpha=0.7, edgecolor='black')
        ax4.axhline(y=0, color='black', linestyle='-', linewidth=1)
        ax4.set_xlabel('Percentile')
        ax4.set_ylabel('Profit/Loss ($)')
        ax4.set_title('Percentile Analysis')
        ax4.grid(True, alpha=0.3, axis='y')
        
        fig.suptitle(f'Monte Carlo Simulation Results ({len(simulation_results):,} runs)',
                    fontsize=14, fontweight='bold', y=1.00)
        
        plt.tight_layout()
        plt.savefig('monte_carlo_results.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    @staticmethod
    def create_dashboard(
        bankroll_history: List[float],
        returns: List[float],
        wins: List[float],
        losses: List[float]
    ) -> None:
        """
        Create comprehensive performance dashboard.
        
        Args:
            bankroll_history: Bankroll over time
            returns: List of returns
            wins: Winning bet amounts
            losses: Losing bet amounts
        """
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # Equity curve (large, top)
        ax1 = fig.add_subplot(gs[0, :])
        ax1.plot(bankroll_history, 'b-', linewidth=2)
        running_max = np.maximum.accumulate(bankroll_history)
        ax1.plot(running_max, 'g--', alpha=0.5)
        ax1.fill_between(range(len(bankroll_history)), bankroll_history, running_max,
                        alpha=0.3, color='red')
        ax1.set_title('Equity Curve', fontweight='bold')
        ax1.set_ylabel('Bankroll ($)')
        ax1.grid(True, alpha=0.3)
        
        # Returns distribution
        ax2 = fig.add_subplot(gs[1, 0])
        ax2.hist(returns, bins=30, alpha=0.7, color='blue', edgecolor='black')
        ax2.axvline(x=np.mean(returns), color='red', linestyle='--')
        ax2.set_title('Returns Distribution')
        ax2.set_xlabel('Return')
        ax2.grid(True, alpha=0.3)
        
        # Win/Loss comparison
        ax3 = fig.add_subplot(gs[1, 1])
        ax3.boxplot([[abs(x) for x in wins], [abs(x) for x in losses]], 
                    labels=['Wins', 'Losses'])
        ax3.set_title('Win vs Loss')
        ax3.set_ylabel('Amount ($)')
        ax3.grid(True, alpha=0.3)
        
        # Drawdown
        ax4 = fig.add_subplot(gs[1, 2])
        drawdown = (running_max - bankroll_history) / running_max * 100
        ax4.fill_between(range(len(drawdown)), 0, drawdown, alpha=0.7, color='red')
        ax4.set_title(f'Drawdown (Max: {np.max(drawdown):.1f}%)')
        ax4.set_ylabel('Drawdown (%)')
        ax4.invert_yaxis()
        ax4.grid(True, alpha=0.3)
        
        # Statistics table
        ax5 = fig.add_subplot(gs[2, :])
        ax5.axis('tight')
        ax5.axis('off')
        
        stats_data = [
            ['Total Bets', f'{len(returns)}'],
            ['Win Rate', f'{(len(wins)/(len(wins)+len(losses))*100):.2f}%'],
            ['Total Profit', f'${bankroll_history[-1] - bankroll_history[0]:.2f}'],
            ['ROI', f'{((bankroll_history[-1]/bankroll_history[0]-1)*100):.2f}%'],
            ['Sharpe Ratio', f'{(np.mean(returns)/np.std(returns)):.3f}'],
            ['Max Drawdown', f'{np.max(drawdown):.2f}%']
        ]
        
        table = ax5.table(cellText=stats_data, cellLoc='center',
                         colWidths=[0.3, 0.2], loc='center',
                         cellColours=[['lightblue']*2]*6)
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 2)
        
        fig.suptitle('Performance Dashboard', fontsize=16, fontweight='bold')
        plt.savefig('performance_dashboard.png', dpi=300, bbox_inches='tight')
        plt.close()


def demonstrate_visualizations():
    """Generate example visualizations"""
    print("📊 Generating Performance Visualizations...\n")
    
    # Generate sample data
    np.random.seed(42)
    n_bets = 200
    
    # Simulate bankroll history
    returns = np.random.normal(0.001, 0.02, n_bets)
    bankroll = [1000]
    for r in returns:
        bankroll.append(bankroll[-1] * (1 + r))
    
    wins = [r * 1000 for r in returns if r > 0]
    losses = [r * 1000 for r in returns if r < 0]
    
    viz = PerformanceVisualizer()
    
    print("1. Creating equity curve...")
    viz.plot_equity_curve(bankroll)
    
    print("2. Creating returns distribution...")
    viz.plot_returns_distribution(returns)
    
    print("3. Creating win/loss analysis...")
    viz.plot_win_loss_analysis(wins, losses)
    
    print("4. Creating drawdown analysis...")
    viz.plot_drawdown_analysis(bankroll)
    
    print("5. Creating rolling metrics...")
    viz.plot_rolling_metrics(returns)
    
    print("6. Creating Monte Carlo results...")
    mc_results = np.random.normal(1100, 200, 10000)
    viz.plot_monte_carlo_results(mc_results, 1000)
    
    print("7. Creating performance dashboard...")
    viz.create_dashboard(bankroll, returns, wins, losses)
    
    print("\n✅ All visualizations generated successfully!")
    print("📁 Files saved:")
    print("   - equity_curve.png")
    print("   - returns_distribution.png")
    print("   - win_loss_analysis.png")
    print("   - drawdown_analysis.png")
    print("   - rolling_metrics.png")
    print("   - monte_carlo_results.png")
    print("   - performance_dashboard.png")


if __name__ == "__main__":
    demonstrate_visualizations()
