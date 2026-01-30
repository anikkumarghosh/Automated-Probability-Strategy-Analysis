# Strategy Documentation

## 🎯 Strategy Overview

This document outlines the betting strategy implemented in this project, covering the mathematical foundations, decision-making logic, and risk management principles.

## 📐 Mathematical Foundation

### Expected Value (EV)

The strategy is built on understanding and calculating expected value:

```
EV = (Probability of Win × Amount Won) - (Probability of Loss × Amount Lost)
```

Every betting decision is evaluated based on whether it offers a positive expected value given the current game state and bankroll condition.

### Variance Consideration

Gambling inherently involves high variance. The strategy accounts for:
- **Short-term fluctuations**: Expected deviations from mean outcomes
- **Bankroll requirements**: Sufficient capital to withstand negative variance
- **Risk of ruin**: Probability of depleting bankroll before achieving target

### Kelly Criterion (Modified)

The Kelly Criterion helps determine optimal bet sizing:

```
f* = (bp - q) / b

Where:
f* = fraction of bankroll to bet
b = odds received on the bet
p = probability of winning
q = probability of losing (1 - p)
```

This project uses a **fractional Kelly** approach (betting a fraction of the Kelly recommendation) to reduce variance and protect against estimation errors.

## 🔄 Strategy Flow

### Phase 1: Initialization
```
┌─────────────────────────┐
│  Load Configuration     │
├─────────────────────────┤
│ • Set bankroll          │
│ • Define risk params    │
│ • Set session limits    │
│ • Initialize trackers   │
└─────────────────────────┘
```

1. Load configuration parameters
2. Verify bankroll availability
3. Set session limits (time, loss, profit)
4. Initialize tracking metrics

### Phase 2: Pre-Bet Analysis
```
┌─────────────────────────┐
│  Pre-Bet Validation     │
├─────────────────────────┤
│ ✓ Bankroll sufficient?  │
│ ✓ Within session limits?│
│ ✓ Risk acceptable?      │
│ ✓ Calculate bet size    │
└─────────────────────────┘
```

1. **Bankroll Check**: Ensure sufficient funds
2. **Session Status**: Verify not at stop-loss or take-profit
3. **Bet Calculation**: Determine optimal bet size based on:
   - Current bankroll
   - Risk percentage
   - Session performance
   - Progression level

### Phase 3: Bet Execution
```
┌─────────────────────────┐
│   Execute Bet           │
├─────────────────────────┤
│ 1. Place bet (API)      │
│ 2. Wait for result      │
│ 3. Update bankroll      │
│ 4. Log transaction      │
└─────────────────────────┘
```

### Phase 4: Post-Bet Processing

**Win Scenario**:
```
WIN → Update win counter
    → Adjust progression
    → Check take-profit
    → Reset/modify sequence
```

**Loss Scenario**:
```
LOSS → Update loss counter
     → Adjust progression
     → Check stop-loss
     → Evaluate continuation
```

### Phase 5: Session Management
```
┌─────────────────────────┐
│  Evaluate Exit          │
├─────────────────────────┤
│ • Time limit reached?   │
│ • Stop-loss triggered?  │
│ • Take-profit hit?      │
│ • Manual stop?          │
└─────────────────────────┘
        ↓
┌─────────────────────────┐
│  Generate Report        │
└─────────────────────────┘
```

## 🛡️ Risk Management

### 1. Position Sizing

Bet sizes are calculated using a percentage-of-bankroll approach:

```typescript
Bet Size = Current Bankroll × Risk Percentage × Progression Multiplier
```

**Benefits**:
- Bets scale with bankroll growth
- Risk decreases with bankroll decline
- Capital is preserved during losing streaks
- Prevents catastrophic losses

### 2. Stop-Loss Mechanisms

Multiple layers of protection:

#### Hard Stop-Loss
- **Trigger**: Maximum acceptable loss per session (e.g., -20% of starting bankroll)
- **Action**: Immediately terminate session
- **Rationale**: Protect capital from catastrophic drawdowns

#### Time-Based Exit
- **Trigger**: Maximum session duration (e.g., 1 hour)
- **Action**: End session regardless of performance
- **Rationale**: Prevent fatigue-induced poor decisions

#### Consecutive Loss Limit
- **Trigger**: X consecutive losses (e.g., 5 in a row)
- **Action**: Pause or end session
- **Rationale**: Avoid chasing losses and emotional betting

#### Drawdown Protection
- **Trigger**: Bankroll drops below critical threshold
- **Action**: Reduce bet sizes or pause
- **Rationale**: Preserve ability to recover

### 3. Take-Profit Targets

Profit-taking strategy prevents giving back gains:

```typescript
// Example take-profit logic
if (currentProfit >= takeProfitTarget) {
  if (aggressiveMode) {
    // Take 50% of profit, continue with remaining
    withdrawProfit(currentProfit * 0.5);
    resetSession();
  } else {
    // End session, lock in all profits
    endSession('Take-profit achieved');
  }
}
```

**Levels**:
- **Primary Target**: Conservative goal (e.g., +15%)
- **Secondary Target**: Stretch goal (e.g., +30%)
- **Trailing Stop**: Protect profits once threshold reached

### 4. Bankroll Preservation

Core principles:
- Never risk more than X% of total bankroll in single session
- Separate betting bankroll from personal funds
- Regular profit withdrawal to lock in gains
- Mandatory breaks after significant wins/losses

## 📊 Progression Systems

### 1. Flat Betting
```typescript
Bet = Base Amount (constant)
```
**Pros**: Low variance, predictable
**Cons**: Slow recovery from losses

### 2. Martingale (Modified)
```typescript
After Loss: Next Bet = Previous Bet × 2
After Win: Reset to base bet
```
**Pros**: Guarantees recovery of all losses + base profit
**Cons**: Requires large bankroll, exponential growth
**Modification**: Cap maximum multiplier (e.g., 8x)

### 3. Fibonacci
```typescript
Sequence: 1, 1, 2, 3, 5, 8, 13, 21, 34...
After Loss: Move one step forward in sequence
After Win: Move two steps back in sequence
```
**Pros**: Slower growth than Martingale, recovers losses
**Cons**: Still requires significant bankroll

### 4. D'Alembert
```typescript
After Loss: Increase bet by 1 unit
After Win: Decrease bet by 1 unit
```
**Pros**: Low variance, conservative
**Cons**: Slow profit accumulation

### Implementation Example

```typescript
class ProgressionManager {
  private sequence: number[] = [1, 1, 2, 3, 5, 8, 13, 21];
  private currentIndex: number = 0;
  
  onWin(): number {
    // Move back two steps (min 0)
    this.currentIndex = Math.max(0, this.currentIndex - 2);
    return this.sequence[this.currentIndex];
  }
  
  onLoss(): number {
    // Move forward one step (max sequence length)
    this.currentIndex = Math.min(
      this.sequence.length - 1, 
      this.currentIndex + 1
    );
    return this.sequence[this.currentIndex];
  }
  
  reset(): void {
    this.currentIndex = 0;
  }
}
```

## 🎲 Game-Specific Strategies

### Dice Strategy
```typescript
interface DiceConfig {
  target: number;      // Target number (e.g., 50.5 for 50% win)
  rollOver: boolean;   // Bet over or under target
  houseEdge: number;   // Typically 1-2%
}

// Calculate win probability
const winProbability = rollOver 
  ? (100 - target) / 100 
  : target / 100;

// Adjust for house edge
const adjustedProbability = winProbability * (1 - houseEdge);
```

### Crash Strategy
```typescript
interface CrashConfig {
  targetMultiplier: number;  // Auto cash-out multiplier
  averageCrashPoint: number; // Historical average
}

// Strategy: Cash out before average crash point
const safeCashout = averageCrashPoint * 0.75;
```

## 📈 Performance Metrics

### Key Performance Indicators (KPIs)

1. **Win Rate**
```typescript
Win Rate = (Wins / Total Bets) × 100
```

2. **Return on Investment (ROI)**
```typescript
ROI = ((Current Bankroll - Starting Bankroll) / Starting Bankroll) × 100
```

3. **Maximum Drawdown**
```typescript
Max Drawdown = ((Peak Bankroll - Lowest Bankroll) / Peak Bankroll) × 100
```

4. **Sharpe Ratio** (Risk-adjusted returns)
```typescript
Sharpe Ratio = (Average Return - Risk-Free Rate) / Standard Deviation of Returns
```

5. **Profit Factor**
```typescript
Profit Factor = Gross Profit / Gross Loss
```

### Tracking Implementation

```typescript
class PerformanceAnalyzer {
  calculateMetrics(results: BetResult[]): PerformanceMetrics {
    const totalBets = results.length;
    const wins = results.filter(r => r.outcome === 'win').length;
    const winRate = (wins / totalBets) * 100;
    
    const profits = results.map(r => r.profit);
    const totalProfit = profits.reduce((sum, p) => sum + p, 0);
    
    const startBankroll = results[0].bankrollAfter - results[0].profit;
    const roi = (totalProfit / startBankroll) * 100;
    
    const maxDD = this.calculateMaxDrawdown(results);
    
    return { totalBets, wins, winRate, totalProfit, roi, maxDD };
  }
  
  private calculateMaxDrawdown(results: BetResult[]): number {
    let peak = results[0].bankrollAfter;
    let maxDrawdown = 0;
    
    for (const result of results) {
      if (result.bankrollAfter > peak) {
        peak = result.bankrollAfter;
      }
      const drawdown = ((peak - result.bankrollAfter) / peak) * 100;
      maxDrawdown = Math.max(maxDrawdown, drawdown);
    }
    
    return maxDrawdown;
  }
}
```

## 🧪 Backtesting & Simulation

### Monte Carlo Simulation

```typescript
class MonteCarloSimulator {
  simulate(
    config: StrategyConfig,
    iterations: number = 10000
  ): SimulationResults {
    const results: SessionMetrics[] = [];
    
    for (let i = 0; i < iterations; i++) {
      const session = this.runSimulatedSession(config);
      results.push(session);
    }
    
    return this.analyzeResults(results);
  }
  
  private runSimulatedSession(config: StrategyConfig): SessionMetrics {
    let bankroll = config.bankroll.initial;
    let bets = 0;
    let wins = 0;
    
    while (bankroll > 0 && bets < 1000) {
      const betSize = bankroll * config.bankroll.riskPercentage;
      const won = Math.random() < 0.49; // House edge
      
      if (won) {
        bankroll += betSize;
        wins++;
      } else {
        bankroll -= betSize;
      }
      
      bets++;
    }
    
    return { totalBets: bets, wins, bankroll };
  }
}
```

## ⚠️ Common Pitfalls & Solutions

### Gambler's Fallacy
**Problem**: Believing past results affect future outcomes
**Solution**: Each bet is independent; use probability-based decisions

### Chasing Losses
**Problem**: Increasing bets to recover losses quickly
**Solution**: Strict stop-loss limits and emotional discipline

### Overconfidence
**Problem**: Betting too aggressively after wins
**Solution**: Consistent position sizing regardless of recent results

### Ignoring Variance
**Problem**: Expecting consistent results in short term
**Solution**: Long-term perspective, proper bankroll management

## 📚 Further Reading

- "The Theory of Gambling and Statistical Logic" by Richard Epstein
- "Beat the Dealer" by Edward Thorp
- Kelly Criterion papers by J.L. Kelly Jr.
- Risk of Ruin calculations in betting theory

## 🔄 Continuous Improvement

### Areas for Enhancement
1. Machine learning for pattern recognition
2. Dynamic adjustment based on game state
3. Multi-game strategy optimization
4. Real-time odds comparison
5. Advanced statistical modeling

---

**Remember**: No strategy guarantees profits in betting. This system emphasizes risk management and mathematical decision-making to maximize the probability of favorable outcomes while protecting capital.
