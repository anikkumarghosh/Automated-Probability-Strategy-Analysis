# 🎲 Stake Betting Strategy System

A sophisticated automated betting strategy implementation for Stake.com, featuring intelligent betting algorithms, risk management, and real-time performance analytics built with TypeScript.

## 📋 Overview

This project implements an advanced automated betting strategy system with intelligent bet logic, bankroll management, and comprehensive performance tracking. Built with a focus on mathematical probability, risk mitigation, and systematic decision-making using TypeScript for type safety and robust architecture.

**⚠️ Disclaimer**: This project is for educational and portfolio demonstration purposes. Gambling involves risk, and past performance does not guarantee future results.

## ✨ Key Features

- **Automated Betting System**: Sophisticated algorithm for bet placement and sizing
- **Dynamic Bankroll Management**: Intelligent capital allocation based on risk parameters
- **Real-time Performance Tracking**: Comprehensive analytics and metrics
- **Risk Management Controls**: Built-in safeguards and stop-loss mechanisms
- **Strategy Visualization**: Flowchart-based strategy documentation
- **Session Management**: Automated session tracking and reporting
- **Type-Safe Implementation**: Full TypeScript implementation for reliability

## 🏗️ Architecture

### Technology Stack

This project demonstrates proficiency in both **TypeScript** and **Python**:

- **TypeScript**: Type-safe implementation with interfaces and classes
- **Python**: Advanced mathematical analysis, Monte Carlo simulation, visualization
- **NumPy/SciPy**: Statistical computing and risk analysis
- **Matplotlib/Seaborn**: Professional data visualization

### Core Type Definitions (TypeScript)

```typescript
// Core strategy configuration types
interface StrategyConfig {
  bankroll: {
    initial: number;
    riskPercentage: number;
    stopLossPercentage: number;
    takeProfitPercentage: number;
  };
  betting: {
    baseMultiplier: number;
    progressionType: 'martingale' | 'fibonacci' | 'flat';
    maxBetMultiplier: number;
  };
  session: {
    maxDuration: number;
    maxConsecutiveLosses: number;
  };
}

interface BetResult {
  id: string;
  amount: number;
  multiplier: number;
  outcome: 'win' | 'loss';
  profit: number;
  timestamp: Date;
  bankrollAfter: number;
}

interface SessionMetrics {
  totalBets: number;
  wins: number;
  losses: number;
  winRate: number;
  totalProfit: number;
  roi: number;
  maxDrawdown: number;
  currentStreak: number;
  largestWin: number;
  largestLoss: number;
}
```

### Intelligent Bet Calculation Engine

```typescript
class BettingCalculator {
  private config: StrategyConfig;
  private currentBankroll: number;
  
  calculateOptimalBet(
    consecutiveLosses: number, 
    currentStreak: number
  ): number {
    const baseAmount = this.currentBankroll * this.config.bankroll.riskPercentage;
    
    // Progressive multiplier based on strategy type
    const multiplier = this.calculateMultiplier(
      consecutiveLosses, 
      this.config.betting.progressionType
    );
    
    // Apply safety caps
    const proposedBet = baseAmount * multiplier;
    const maxAllowedBet = this.currentBankroll * this.config.betting.maxBetMultiplier;
    
    return Math.min(proposedBet, maxAllowedBet);
  }
  
  private calculateMultiplier(losses: number, type: string): number {
    switch (type) {
      case 'martingale':
        return Math.pow(2, losses);
      case 'fibonacci':
        return this.fibonacci(losses + 1);
      case 'flat':
        return 1;
      default:
        return 1;
    }
  }
  
  private fibonacci(n: number): number {
    if (n <= 1) return 1;
    let a = 1, b = 1;
    for (let i = 2; i < n; i++) {
      [a, b] = [b, a + b];
    }
    return b;
  }
}
```

### Advanced Risk Manager

```typescript
class RiskManager {
  private metrics: SessionMetrics;
  private config: StrategyConfig;
  private startingBankroll: number;
  
  shouldContinueBetting(): { continue: boolean; reason?: string } {
    // Check stop-loss
    const currentLoss = this.startingBankroll - this.metrics.totalProfit;
    const lossPercentage = (currentLoss / this.startingBankroll) * 100;
    
    if (lossPercentage >= this.config.bankroll.stopLossPercentage) {
      return { 
        continue: false, 
        reason: `Stop-loss triggered: ${lossPercentage.toFixed(2)}% loss` 
      };
    }
    
    // Check take-profit
    const profitPercentage = (this.metrics.totalProfit / this.startingBankroll) * 100;
    
    if (profitPercentage >= this.config.bankroll.takeProfitPercentage) {
      return { 
        continue: false, 
        reason: `Take-profit achieved: ${profitPercentage.toFixed(2)}% gain` 
      };
    }
    
    // Check consecutive losses
    if (Math.abs(this.metrics.currentStreak) >= this.config.session.maxConsecutiveLosses) {
      return { 
        continue: false, 
        reason: `Max consecutive losses reached: ${Math.abs(this.metrics.currentStreak)}` 
      };
    }
    
    // Check bankroll sufficiency for next bet
    const nextBet = this.calculateNextBet();
    if (nextBet > this.currentBankroll) {
      return { 
        continue: false, 
        reason: 'Insufficient bankroll for next bet' 
      };
    }
    
    return { continue: true };
  }
  
  calculateRiskOfRuin(targetProfit: number): number {
    // Simplified risk of ruin calculation
    const winProbability = 0.49; // Assuming slightly negative edge
    const q = 1 - winProbability;
    const p = winProbability;
    
    const a = this.currentBankroll;
    const c = targetProfit;
    
    if (p === q) {
      return c / (a + c);
    }
    
    return Math.pow(q / p, a) - Math.pow(q / p, a + c) / (1 - Math.pow(q / p, a + c));
  }
}
```

### Real-Time Analytics Tracker

```typescript
class AnalyticsTracker {
  private results: BetResult[] = [];
  private metrics: SessionMetrics;
  
  updateMetrics(result: BetResult): void {
    this.results.push(result);
    
    this.metrics.totalBets++;
    
    if (result.outcome === 'win') {
      this.metrics.wins++;
      this.metrics.currentStreak = Math.max(0, this.metrics.currentStreak) + 1;
      this.metrics.largestWin = Math.max(this.metrics.largestWin, result.profit);
    } else {
      this.metrics.losses++;
      this.metrics.currentStreak = Math.min(0, this.metrics.currentStreak) - 1;
      this.metrics.largestLoss = Math.min(this.metrics.largestLoss, result.profit);
    }
    
    this.metrics.winRate = (this.metrics.wins / this.metrics.totalBets) * 100;
    this.metrics.totalProfit += result.profit;
    
    // Calculate ROI
    const startingBankroll = this.results[0].bankrollAfter - this.results[0].profit;
    this.metrics.roi = ((this.metrics.totalProfit / startingBankroll) * 100);
    
    // Update max drawdown
    this.updateMaxDrawdown();
  }
  
  private updateMaxDrawdown(): void {
    let peak = this.results[0].bankrollAfter;
    let maxDD = 0;
    
    for (const result of this.results) {
      peak = Math.max(peak, result.bankrollAfter);
      const drawdown = ((peak - result.bankrollAfter) / peak) * 100;
      maxDD = Math.max(maxDD, drawdown);
    }
    
    this.metrics.maxDrawdown = maxDD;
  }
  
  generateReport(): string {
    const duration = this.results.length > 0 
      ? this.results[this.results.length - 1].timestamp.getTime() - 
        this.results[0].timestamp.getTime()
      : 0;
    
    return `
📊 Session Report
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Bets:         ${this.metrics.totalBets}
Wins / Losses:      ${this.metrics.wins} / ${this.metrics.losses}
Win Rate:           ${this.metrics.winRate.toFixed(2)}%
Total Profit:       $${this.metrics.totalProfit.toFixed(2)}
ROI:                ${this.metrics.roi.toFixed(2)}%
Max Drawdown:       ${this.metrics.maxDrawdown.toFixed(2)}%
Current Streak:     ${this.metrics.currentStreak}
Largest Win:        $${this.metrics.largestWin.toFixed(2)}
Largest Loss:       $${this.metrics.largestLoss.toFixed(2)}
Session Duration:   ${(duration / 1000 / 60).toFixed(2)} minutes
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    `.trim();
  }
}
```

### Event-Driven Session Manager

```typescript
class SessionManager {
  private calculator: BettingCalculator;
  private riskManager: RiskManager;
  private analytics: AnalyticsTracker;
  private isRunning: boolean = false;
  
  async runSession(config: StrategyConfig): Promise<SessionMetrics> {
    this.isRunning = true;
    const startTime = Date.now();
    
    console.log('🎮 Starting automated betting session...\n');
    
    while (this.isRunning) {
      // Check if we should continue
      const riskCheck = this.riskManager.shouldContinueBetting();
      
      if (!riskCheck.continue) {
        console.log(`\n⛔ Session ended: ${riskCheck.reason}`);
        break;
      }
      
      // Check time limit
      if (Date.now() - startTime > config.session.maxDuration) {
        console.log('\n⏰ Session ended: Time limit reached');
        break;
      }
      
      // Execute bet
      await this.executeBet();
      
      // Small delay between bets
      await this.delay(1000);
    }
    
    return this.analytics.getMetrics();
  }
  
  private async executeBet(): Promise<void> {
    const betAmount = this.calculator.calculateOptimalBet(
      this.analytics.getConsecutiveLosses(),
      this.analytics.getCurrentStreak()
    );
    
    console.log(`💰 Placing bet: $${betAmount.toFixed(2)}`);
    
    // Actual bet execution would happen here (API call to Stake)
    const result = await this.placeBetOnStake(betAmount);
    
    // Update analytics
    this.analytics.updateMetrics(result);
    
    // Log result
    this.logBetResult(result);
  }
  
  private logBetResult(result: BetResult): void {
    const emoji = result.outcome === 'win' ? '✅' : '❌';
    const profitStr = result.profit >= 0 
      ? `+$${result.profit.toFixed(2)}` 
      : `-$${Math.abs(result.profit).toFixed(2)}`;
    
    console.log(
      `${emoji} ${result.outcome.toUpperCase()} | ` +
      `Profit: ${profitStr} | ` +
      `Bankroll: $${result.bankrollAfter.toFixed(2)}`
    );
  }
  
  private delay(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
  
  stopSession(): void {
    this.isRunning = false;
    console.log('\n🛑 Stopping session...');
  }
}
```

### Error Handling & Retry Logic

```typescript
class BettingExecutor {
  private maxRetries = 3;
  private retryDelay = 2000;
  
  async executeBetWithRetry(
    betAmount: number, 
    attempt: number = 1
  ): Promise<BetResult> {
    try {
      // Actual API call would go here
      const result = await this.stakeAPI.placeBet({
        amount: betAmount,
        game: 'dice',
        target: 50.5
      });
      
      return this.transformResult(result);
      
    } catch (error) {
      if (attempt >= this.maxRetries) {
        console.error(`❌ Bet failed after ${this.maxRetries} attempts`);
        throw new Error('Max retries exceeded');
      }
      
      console.warn(`⚠️ Bet failed, retrying (${attempt}/${this.maxRetries})...`);
      await this.delay(this.retryDelay * attempt);
      
      return this.executeBetWithRetry(betAmount, attempt + 1);
    }
  }
  
  private transformResult(apiResponse: any): BetResult {
    return {
      id: apiResponse.id,
      amount: apiResponse.amount,
      multiplier: apiResponse.multiplier,
      outcome: apiResponse.payout > 0 ? 'win' : 'loss',
      profit: apiResponse.payout - apiResponse.amount,
      timestamp: new Date(apiResponse.timestamp),
      bankrollAfter: apiResponse.nextBalance
    };
  }
}
```

### Python Implementation Examples

The project also includes Python implementations showcasing mathematical and analytical capabilities:

```python
# Risk Analysis with Monte Carlo Simulation
from risk_analysis import MonteCarloSimulator, ValueAtRiskCalculator

# Initialize simulator
simulator = MonteCarloSimulator(initial_bankroll=1000, risk_per_bet=0.02)

# Run 10,000 simulations
results = simulator.simulate_sessions(
    num_simulations=10000,
    bets_per_session=100,
    win_probability=0.49
)

print(f"Profit Probability: {results.profit_probability*100:.2f}%")
print(f"Risk of Ruin: {results.ruin_probability*100:.2f}%")
print(f"Expected Profit: ${results.mean_profit:.2f}")
```

```python
# Advanced Risk Metrics
from risk_analysis import PortfolioTheory, DrawdownAnalyzer

# Calculate Sharpe Ratio
sharpe = PortfolioTheory.calculate_sharpe_ratio(returns)
print(f"Sharpe Ratio: {sharpe:.3f}")

# Analyze drawdown
dd_metrics = DrawdownAnalyzer.calculate_max_drawdown(equity_curve)
print(f"Max Drawdown: {dd_metrics['max_drawdown']:.2f}%")
```

```python
# Performance Visualization
from visualization import PerformanceVisualizer

visualizer = PerformanceVisualizer()

# Create comprehensive dashboard
visualizer.create_dashboard(
    bankroll_history=bankroll_data,
    returns=return_data,
    wins=win_amounts,
    losses=loss_amounts
)
```

## 📊 Strategy Flowchart

![Strategy Flowchart](./assets/images/flowchart.png)

*The flowchart above illustrates the complete decision-making process of the betting strategy, including entry conditions, bet sizing logic, and exit criteria.*

## 🎬 Live Demo

### Strategy in Action

![Strategy Running - Session Logs](./assets/images/session-log-1.jpeg)
*Real-time session showing automated betting with intelligent risk management*

![Strategy Performance - Results](./assets/images/session-log-2.jpeg)
*Live performance tracking with ROI calculations and risk metrics*

These screenshots demonstrate the strategy executing trades, managing bankroll, and generating returns in real-time.

## 🎯 Strategy Principles

### Core Logic
- **Progressive Betting**: Adaptive bet sizing based on session performance
- **Probability Analysis**: Statistical evaluation of betting opportunities
- **Variance Management**: Accounting for expected fluctuations
- **Capital Preservation**: Primary focus on protecting bankroll

### Risk Parameters
- Configurable stop-loss thresholds
- Maximum bet size limits
- Session-based profit targets
- Drawdown protection mechanisms

## 📈 Performance Metrics

The system tracks and reports:
- Win/loss ratio
- Return on investment (ROI)
- Maximum drawdown
- Average bet size
- Session duration
- Profit/loss over time

## 🚀 Usage Example

### TypeScript Implementation

```typescript
// Initialize strategy configuration
const config: StrategyConfig = {
  bankroll: {
    initial: 1000,
    riskPercentage: 0.01,  // 1% per bet
    stopLossPercentage: 20, // Stop at -20%
    takeProfitPercentage: 15 // Take profit at +15%
  },
  betting: {
    baseMultiplier: 1.0,
    progressionType: 'fibonacci',
    maxBetMultiplier: 0.05 // Max 5% of bankroll
  },
  session: {
    maxDuration: 3600000, // 1 hour
    maxConsecutiveLosses: 5
  }
};

// Create session manager
const sessionManager = new SessionManager(config);

// Run automated session
const results = await sessionManager.runSession(config);

// Generate and display report
console.log(analytics.generateReport());
```

### Python Implementation

```python
# Install dependencies
pip install -r requirements.txt

# Run strategy simulation
python src/strategy.py

# Run risk analysis
python src/risk_analysis.py

# Generate visualizations
python src/visualization.py
```

```python
# Example: Custom simulation
from src.strategy import StrategyConfig, simulate_session, ProgressionType

config = StrategyConfig(
    initial_bankroll=1000.0,
    risk_percentage=0.02,
    stop_loss_percentage=20.0,
    take_profit_percentage=15.0,
    progression_type=ProgressionType.FIBONACCI,
    max_bet_multiplier=0.05,
    max_consecutive_losses=5,
    max_session_duration=3600
)

# Run simulation
metrics = simulate_session(config, num_bets=100)
print(f"ROI: {metrics.roi:.2f}%")
```

## 📁 Project Structure

```
stake-betting-strategy/
├── README.md                    # This file
├── STRATEGY.md                  # Detailed strategy documentation
├── requirements.txt            # Python dependencies
├── assets/
│   └── images/
│       ├── flowchart.png       # Strategy visualization
│       ├── session-log-1.png   # Live session screenshot 1
│       └── session-log-2.png   # Live session screenshot 2
├── src/
│   ├── strategy.py             # Core Python implementation
│   ├── risk_analysis.py        # Advanced risk metrics (VaR, Monte Carlo)
│   └── visualization.py        # Data visualization tools
└── docs/
    ├── risk-management.md
    └── performance-analysis.md
```

## 🧠 Key Technical Highlights

### Dual Language Implementation
- **TypeScript**: Type-safe business logic and API integration
- **Python**: Mathematical analysis, simulation, and visualization
- Demonstrates versatility across programming paradigms

### Type Safety & Clean Code
- Full TypeScript implementation ensuring compile-time error detection
- Strict type checking for all financial calculations
- Interface-driven architecture for maintainability
- Python type hints and dataclasses for clarity

### Advanced Mathematics
- **Monte Carlo Simulation**: 10,000+ iteration risk modeling
- **Value at Risk (VaR)**: Parametric and historical methods
- **Kelly Criterion**: Optimal bet sizing calculations
- **Portfolio Theory**: Sharpe, Sortino, and Omega ratios
- **Statistical Analysis**: Drawdown, volatility, correlation

### Error Resilience
- Retry logic with exponential backoff
- Graceful degradation on API failures
- Comprehensive error logging

### Performance Optimization
- Efficient data structures for real-time analytics
- Minimal computational overhead per bet
- Optimized memory usage for long sessions

### Code Quality
- Clean architecture principles
- Separation of concerns
- Testable components
- Comprehensive inline documentation

## 🧪 Testing Strategy

```typescript
describe('BettingCalculator', () => {
  it('should calculate fibonacci progression correctly', () => {
    const calc = new BettingCalculator(mockConfig);
    expect(calc['fibonacci'](5)).toBe(5);
    expect(calc['fibonacci'](8)).toBe(21);
  });
  
  it('should respect maximum bet multiplier', () => {
    const calc = new BettingCalculator({
      bankroll: { initial: 1000 },
      betting: { maxBetMultiplier: 0.05 }
    });
    
    const bet = calc.calculateOptimalBet(10, -3);
    expect(bet).toBeLessThanOrEqual(50); // 5% of 1000
  });
});
```

## 🎓 Learning Outcomes

### Technical Skills Demonstrated
- **TypeScript Mastery**: Advanced type systems, generics, and interfaces
- **Python Expertise**: NumPy, SciPy, mathematical computing, visualization
- **Algorithm Design**: Complex betting strategies and mathematical modeling
- **API Integration**: RESTful API consumption with error handling
- **Real-time Processing**: Event-driven architecture for live betting
- **Financial Mathematics**: Expected value, variance, Kelly Criterion, VaR
- **Statistical Analysis**: Monte Carlo simulation, risk metrics, portfolio theory
- **Data Visualization**: Professional charts with Matplotlib and Seaborn
- **Software Architecture**: Clean, maintainable, and scalable code structure

### Problem-Solving Approaches
- Implementing fail-safe mechanisms for financial applications
- Designing adaptive algorithms that respond to changing conditions
- Building comprehensive analytics without performance degradation
- Creating robust error handling for unreliable network conditions

## ⚖️ Responsible Gambling

This project emphasizes:
- Strict bankroll limits
- Time-based session controls
- Loss limitation mechanisms
- Clear risk disclosure

**Important**: Gambling should only be done with money you can afford to lose. This system is a demonstration of algorithmic trading concepts applied to a betting context.

## 🔐 Code Privacy

The complete implementation code is kept private to protect proprietary strategy logic and API integration details. This repository serves as a portfolio demonstration showcasing:
- Strategic thinking and planning
- System architecture design
- TypeScript development expertise
- Risk management principles
- Technical problem-solving

The code snippets provided demonstrate coding style, problem-solving approach, and technical capabilities while protecting the complete proprietary implementation.

## 🤝 Contact

For inquiries about this project or collaboration opportunities:

- **GitHub**: https://github.com/anikkumarghosh
- **LinkedIn**: https://www.linkedin.com/in/anikkrghosh00404/
- **Email**: anik0kumar070@gmail.com


## 📄 License

This documentation is shared for portfolio purposes. The underlying code and strategy implementation are proprietary and confidential.

---

**Note to Recruiters**: This project demonstrates advanced skills in **both TypeScript and Python**, including algorithm design, risk management, statistical analysis, Monte Carlo simulation, data visualization, and professional software architecture. The dual-language implementation showcases versatility and deep understanding of both web/application development and data science/analytics domains. Happy to discuss the technical implementation, mathematical concepts, and design decisions in detail during an interview.
