# Risk Management Framework

## 🎯 Overview

This document details the comprehensive risk management approach implemented in the betting strategy system. Effective risk management is the cornerstone of long-term success and capital preservation.

## 🛡️ Core Principles

### 1. Capital Preservation First
- Protecting bankroll is priority #1
- Profits are secondary to survival
- One catastrophic loss can eliminate months of gains

### 2. Risk-Adjusted Position Sizing
- Bet sizes scale with bankroll
- Never risk more than can be afforded
- Decrease exposure during adverse conditions

### 3. Multiple Safety Layers
- No single point of failure
- Redundant protection mechanisms
- Fail-safe defaults

### 4. Emotional Discipline
- Systematic, rule-based decisions
- Remove emotion from betting
- Automation prevents tilt

## 📊 Risk Metrics

### Value at Risk (VaR)

Estimates maximum expected loss over a time period at a given confidence level.

```typescript
class VaRCalculator {
  calculate95PercentVaR(bankroll: number, betSize: number): number {
    // Historical simulation method
    // 95% confidence = 1.645 standard deviations
    
    const winProb = 0.49;
    const expectedLoss = betSize * (1 - winProb);
    const standardDev = Math.sqrt(betSize * betSize * winProb * (1 - winProb));
    
    // 95% VaR
    return expectedLoss + (1.645 * standardDev);
  }
  
  calculateSessionVaR(
    config: StrategyConfig, 
    numBets: number
  ): number {
    const betSize = config.bankroll.initial * config.bankroll.riskPercentage;
    const singleBetVaR = this.calculate95PercentVaR(config.bankroll.initial, betSize);
    
    // Adjust for multiple bets (not perfectly correlated)
    return singleBetVaR * Math.sqrt(numBets);
  }
}
```

### Risk of Ruin

Probability of losing entire bankroll before achieving profit target.

```typescript
interface RiskOfRuinParams {
  bankroll: number;
  targetProfit: number;
  winProbability: number;
  averageBetSize: number;
}

class RiskOfRuinCalculator {
  calculate(params: RiskOfRuinParams): number {
    const { bankroll, targetProfit, winProbability } = params;
    
    const p = winProbability;
    const q = 1 - p;
    
    if (p === 0.5) {
      // Equal probability case
      return targetProfit / (bankroll + targetProfit);
    }
    
    // Gambler's ruin formula
    const a = bankroll;
    const c = targetProfit;
    const ratio = q / p;
    
    const numerator = Math.pow(ratio, a) - Math.pow(ratio, a + c);
    const denominator = 1 - Math.pow(ratio, a + c);
    
    return numerator / denominator;
  }
  
  // Example usage
  assessRisk(config: StrategyConfig): RiskAssessment {
    const ror = this.calculate({
      bankroll: config.bankroll.initial,
      targetProfit: config.bankroll.initial * 0.2, // 20% target
      winProbability: 0.49,
      averageBetSize: config.bankroll.initial * config.bankroll.riskPercentage
    });
    
    return {
      riskOfRuin: ror,
      riskLevel: ror < 0.01 ? 'LOW' : ror < 0.05 ? 'MEDIUM' : 'HIGH',
      recommendation: ror > 0.1 ? 'Reduce position size' : 'Acceptable risk'
    };
  }
}
```

### Sharpe Ratio

Measures risk-adjusted returns.

```typescript
class SharpeRatioCalculator {
  calculate(returns: number[], riskFreeRate: number = 0): number {
    const avgReturn = returns.reduce((sum, r) => sum + r, 0) / returns.length;
    
    const variance = returns.reduce((sum, r) => {
      return sum + Math.pow(r - avgReturn, 2);
    }, 0) / returns.length;
    
    const stdDev = Math.sqrt(variance);
    
    return (avgReturn - riskFreeRate) / stdDev;
  }
  
  assessPerformance(sharpeRatio: number): string {
    if (sharpeRatio < 0) return 'Poor: Negative risk-adjusted returns';
    if (sharpeRatio < 1) return 'Acceptable: Positive but below market';
    if (sharpeRatio < 2) return 'Good: Above average risk-adjusted returns';
    return 'Excellent: Superior risk-adjusted returns';
  }
}
```

## 🚨 Stop-Loss Systems

### 1. Hard Stop-Loss

Absolute maximum loss limit per session.

```typescript
class HardStopLoss {
  private maxLossPercentage: number;
  
  check(startingBankroll: number, currentBankroll: number): StopLossResult {
    const lossAmount = startingBankroll - currentBankroll;
    const lossPercentage = (lossAmount / startingBankroll) * 100;
    
    if (lossPercentage >= this.maxLossPercentage) {
      return {
        triggered: true,
        reason: `Hard stop-loss triggered at ${lossPercentage.toFixed(2)}%`,
        action: 'TERMINATE_SESSION'
      };
    }
    
    return { triggered: false };
  }
}
```

### 2. Trailing Stop-Loss

Protects profits by following bankroll upward.

```typescript
class TrailingStopLoss {
  private trailPercentage: number = 10; // Trail by 10%
  private highWaterMark: number;
  
  update(currentBankroll: number): void {
    this.highWaterMark = Math.max(this.highWaterMark, currentBankroll);
  }
  
  check(currentBankroll: number): StopLossResult {
    const drawdownFromPeak = ((this.highWaterMark - currentBankroll) / this.highWaterMark) * 100;
    
    if (drawdownFromPeak >= this.trailPercentage) {
      return {
        triggered: true,
        reason: `Trailing stop hit: ${drawdownFromPeak.toFixed(2)}% from peak`,
        action: 'LOCK_IN_PROFITS'
      };
    }
    
    return { triggered: false };
  }
}
```

### 3. Time-Based Stop

Prevents fatigue and emotional decisions.

```typescript
class TimeBasedStop {
  private maxSessionDuration: number;
  private startTime: number;
  
  start(): void {
    this.startTime = Date.now();
  }
  
  check(): StopLossResult {
    const elapsed = Date.now() - this.startTime;
    
    if (elapsed >= this.maxSessionDuration) {
      const minutes = Math.floor(elapsed / 60000);
      return {
        triggered: true,
        reason: `Time limit reached: ${minutes} minutes`,
        action: 'END_SESSION'
      };
    }
    
    return { triggered: false };
  }
}
```

### 4. Volatility-Based Stop

Adjusts based on recent variance.

```typescript
class VolatilityStop {
  private recentResults: number[] = [];
  private maxVolatilityThreshold: number = 2.0;
  
  addResult(profit: number): void {
    this.recentResults.push(profit);
    if (this.recentResults.length > 20) {
      this.recentResults.shift(); // Keep last 20 results
    }
  }
  
  check(): StopLossResult {
    if (this.recentResults.length < 10) {
      return { triggered: false }; // Need minimum data
    }
    
    const volatility = this.calculateVolatility();
    
    if (volatility > this.maxVolatilityThreshold) {
      return {
        triggered: true,
        reason: `High volatility detected: ${volatility.toFixed(2)}`,
        action: 'PAUSE_REDUCE_SIZE'
      };
    }
    
    return { triggered: false };
  }
  
  private calculateVolatility(): number {
    const mean = this.recentResults.reduce((sum, r) => sum + r, 0) / this.recentResults.length;
    const variance = this.recentResults.reduce((sum, r) => sum + Math.pow(r - mean, 2), 0) / this.recentResults.length;
    return Math.sqrt(variance);
  }
}
```

## 💰 Position Sizing Strategies

### 1. Fixed Percentage

Risk constant percentage of bankroll.

```typescript
class FixedPercentageSizing {
  calculate(bankroll: number, riskPercent: number): number {
    return bankroll * riskPercent;
  }
}
```

### 2. Kelly Criterion

Mathematically optimal position size.

```typescript
class KellyCriterion {
  calculateFullKelly(
    winProb: number,
    winAmount: number,
    lossAmount: number
  ): number {
    // Kelly Formula: f* = (p * b - q) / b
    // where b = winAmount/lossAmount
    
    const p = winProb;
    const q = 1 - p;
    const b = winAmount / lossAmount;
    
    const kellyFraction = (p * b - q) / b;
    
    return Math.max(0, kellyFraction); // Never negative
  }
  
  calculateFractionalKelly(
    winProb: number,
    winAmount: number,
    lossAmount: number,
    fraction: number = 0.25 // Quarter Kelly (safer)
  ): number {
    const fullKelly = this.calculateFullKelly(winProb, winAmount, lossAmount);
    return fullKelly * fraction;
  }
  
  // Practical implementation
  calculateBetSize(bankroll: number, config: BetConfig): number {
    const kellyPercent = this.calculateFractionalKelly(
      config.winProbability,
      config.payoutMultiplier - 1, // Net win
      1, // Loss amount (normalized)
      0.25 // Use quarter Kelly
    );
    
    return bankroll * kellyPercent;
  }
}
```

### 3. Volatility-Adjusted Sizing

Reduce size during volatile periods.

```typescript
class VolatilityAdjustedSizing {
  private baseRiskPercent: number = 0.02; // 2% base
  private volatilityHistory: number[] = [];
  
  calculate(bankroll: number, currentVolatility: number): number {
    const avgVolatility = this.getAverageVolatility();
    
    // Reduce bet size as volatility increases
    const volatilityRatio = avgVolatility / currentVolatility;
    const adjustedRisk = this.baseRiskPercent * Math.min(1, volatilityRatio);
    
    return bankroll * adjustedRisk;
  }
  
  private getAverageVolatility(): number {
    if (this.volatilityHistory.length === 0) return 1.0;
    return this.volatilityHistory.reduce((sum, v) => sum + v, 0) / this.volatilityHistory.length;
  }
}
```

## 🎯 Take-Profit Strategies

### 1. Fixed Target

Simple percentage-based profit target.

```typescript
class FixedTakeProfit {
  private targetPercent: number;
  
  check(startBankroll: number, currentBankroll: number): TakeProfitResult {
    const profitPercent = ((currentBankroll - startBankroll) / startBankroll) * 100;
    
    if (profitPercent >= this.targetPercent) {
      return {
        triggered: true,
        profit: currentBankroll - startBankroll,
        action: 'LOCK_IN_PROFIT'
      };
    }
    
    return { triggered: false };
  }
}
```

### 2. Tiered Profit Taking

Partial profit extraction at multiple levels.

```typescript
class TieredTakeProfit {
  private tiers: TakeProfitTier[] = [
    { threshold: 10, withdrawal: 0.25 },  // Take 25% at +10%
    { threshold: 20, withdrawal: 0.50 },  // Take 50% at +20%
    { threshold: 30, withdrawal: 1.00 }   // Take all at +30%
  ];
  
  evaluate(startBankroll: number, currentBankroll: number): TakeProfitAction {
    const profitPercent = ((currentBankroll - startBankroll) / startBankroll) * 100;
    
    for (const tier of this.tiers) {
      if (profitPercent >= tier.threshold) {
        const profit = currentBankroll - startBankroll;
        const withdrawAmount = profit * tier.withdrawal;
        
        return {
          triggered: true,
          withdrawAmount,
          remainingBankroll: currentBankroll - withdrawAmount,
          tier: tier.threshold
        };
      }
    }
    
    return { triggered: false };
  }
}
```

## 📈 Drawdown Management

### Maximum Drawdown Monitoring

```typescript
class DrawdownMonitor {
  private peak: number = 0;
  private maxAllowedDrawdown: number = 0.25; // 25%
  
  update(currentBankroll: number): DrawdownStatus {
    this.peak = Math.max(this.peak, currentBankroll);
    
    const currentDrawdown = ((this.peak - currentBankroll) / this.peak);
    const drawdownPercent = currentDrawdown * 100;
    
    return {
      currentDrawdown: drawdownPercent,
      isWarning: currentDrawdown > this.maxAllowedDrawdown * 0.8,
      isCritical: currentDrawdown > this.maxAllowedDrawdown,
      recommendation: this.getRecommendation(currentDrawdown)
    };
  }
  
  private getRecommendation(drawdown: number): string {
    if (drawdown < 0.05) return 'Normal operation';
    if (drawdown < 0.15) return 'Monitor closely';
    if (drawdown < 0.25) return 'Reduce bet size';
    return 'Stop trading immediately';
  }
}
```

## 🔄 Dynamic Risk Adjustment

### Adaptive Risk System

```typescript
class AdaptiveRiskManager {
  private baseRiskPercent: number = 0.02;
  
  calculateDynamicRisk(
    bankroll: number,
    recentPerformance: PerformanceMetrics,
    volatility: number
  ): number {
    let adjustedRisk = this.baseRiskPercent;
    
    // Reduce risk after losses
    if (recentPerformance.winRate < 45) {
      adjustedRisk *= 0.75;
    }
    
    // Reduce risk during high volatility
    if (volatility > 1.5) {
      adjustedRisk *= 0.60;
    }
    
    // Increase risk slightly after consistent wins (with cap)
    if (recentPerformance.winRate > 55 && recentPerformance.consecutiveWins > 3) {
      adjustedRisk *= 1.2;
      adjustedRisk = Math.min(adjustedRisk, 0.03); // Never exceed 3%
    }
    
    // Apply maximum drawdown adjustment
    const currentDrawdown = this.getCurrentDrawdown();
    if (currentDrawdown > 0.15) {
      adjustedRisk *= 0.5; // Halve risk during significant drawdown
    }
    
    return adjustedRisk;
  }
}
```

## 📊 Risk Reporting

### Comprehensive Risk Report

```typescript
class RiskReporter {
  generateReport(session: SessionData): RiskReport {
    return {
      summary: {
        totalRisk: this.calculateTotalRiskExposure(session),
        riskOfRuin: this.calculateRiskOfRuin(session),
        maxDrawdown: session.metrics.maxDrawdown,
        sharpeRatio: this.calculateSharpeRatio(session.results)
      },
      stopLossStatus: {
        hardStop: this.checkHardStopDistance(session),
        trailingStop: this.checkTrailingStopDistance(session),
        timeRemaining: this.calculateTimeRemaining(session)
      },
      recommendations: this.generateRecommendations(session)
    };
  }
  
  private generateRecommendations(session: SessionData): string[] {
    const recommendations: string[] = [];
    
    if (session.metrics.maxDrawdown > 20) {
      recommendations.push('⚠️ High drawdown detected. Consider reducing position size.');
    }
    
    if (session.metrics.winRate < 45) {
      recommendations.push('⚠️ Low win rate. Review strategy or take break.');
    }
    
    if (session.consecutiveLosses >= 4) {
      recommendations.push('⚠️ Multiple consecutive losses. Implement cooling-off period.');
    }
    
    return recommendations;
  }
}
```

## 🎓 Best Practices

1. **Never Chase Losses**: Stick to predefined bet sizes
2. **Respect Stop-Losses**: Automated enforcement critical
3. **Take Profits Regularly**: Lock in gains systematically
4. **Monitor Volatility**: Adjust sizing accordingly
5. **Maintain Bankroll Separation**: Never gamble with essential funds
6. **Document Everything**: Track all decisions and outcomes
7. **Regular Reviews**: Analyze performance weekly/monthly
8. **Stay Disciplined**: Emotion is the enemy

## ⚠️ Warning Signs

Immediate action required if:
- Bankroll drops >25% from peak
- 5+ consecutive losses
- Increasing bet sizes out of frustration
- Feeling need to "win back" losses
- Trading while emotional or tired
- Deviating from strategy rules

---

**Remember**: The goal is to survive long enough to profit. Risk management isn't about preventing all losses—it's about ensuring no single loss or series of losses can destroy your bankroll.
