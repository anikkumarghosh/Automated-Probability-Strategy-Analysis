# Performance Analysis Guide

## 📊 Overview

This guide covers comprehensive performance analysis techniques for evaluating the betting strategy's effectiveness, identifying areas for improvement, and making data-driven decisions.

## 🎯 Key Performance Indicators (KPIs)

### 1. Win Rate

```typescript
interface WinRateMetrics {
  totalBets: number;
  wins: number;
  losses: number;
  winRate: number; // Percentage
}

class WinRateAnalyzer {
  calculate(results: BetResult[]): WinRateMetrics {
    const totalBets = results.length;
    const wins = results.filter(r => r.outcome === 'win').length;
    const losses = totalBets - wins;
    const winRate = (wins / totalBets) * 100;
    
    return { totalBets, wins, losses, winRate };
  }
  
  assessWinRate(winRate: number, expectedWinRate: number): Assessment {
    const deviation = winRate - expectedWinRate;
    
    if (Math.abs(deviation) < 2) {
      return { status: 'NORMAL', message: 'Within expected variance' };
    } else if (deviation < -5) {
      return { status: 'WARNING', message: 'Below expected performance' };
    } else if (deviation > 5) {
      return { status: 'EXCELLENT', message: 'Above expected performance' };
    }
    
    return { status: 'NORMAL', message: 'Acceptable variance' };
  }
}
```

### 2. Return on Investment (ROI)

```typescript
class ROIAnalyzer {
  calculateROI(startingBankroll: number, endingBankroll: number): number {
    return ((endingBankroll - startingBankroll) / startingBankroll) * 100;
  }
  
  calculateTimeWeightedROI(sessions: SessionData[]): number {
    let totalROI = 0;
    let totalDuration = 0;
    
    for (const session of sessions) {
      const sessionROI = this.calculateROI(session.startBankroll, session.endBankroll);
      const duration = session.durationMinutes;
      
      totalROI += sessionROI * duration;
      totalDuration += duration;
    }
    
    return totalROI / totalDuration; // ROI per minute
  }
  
  annualizeROI(dailyROI: number): number {
    // Compound daily return over 365 days
    return (Math.pow(1 + dailyROI / 100, 365) - 1) * 100;
  }
}
```

### 3. Profit Factor

```typescript
class ProfitFactorAnalyzer {
  calculate(results: BetResult[]): number {
    const wins = results.filter(r => r.profit > 0);
    const losses = results.filter(r => r.profit < 0);
    
    const grossProfit = wins.reduce((sum, r) => sum + r.profit, 0);
    const grossLoss = Math.abs(losses.reduce((sum, r) => sum + r.profit, 0));
    
    return grossLoss === 0 ? Infinity : grossProfit / grossLoss;
  }
  
  assessProfitFactor(pf: number): Assessment {
    if (pf < 1.0) {
      return { status: 'LOSING', message: 'Strategy is losing money' };
    } else if (pf < 1.5) {
      return { status: 'MARGINAL', message: 'Barely profitable' };
    } else if (pf < 2.0) {
      return { status: 'GOOD', message: 'Solid profitability' };
    } else {
      return { status: 'EXCELLENT', message: 'Highly profitable' };
    }
  }
}
```

### 4. Expectancy

```typescript
class ExpectancyCalculator {
  calculate(results: BetResult[]): number {
    const wins = results.filter(r => r.profit > 0);
    const losses = results.filter(r => r.profit < 0);
    
    const avgWin = wins.length > 0 
      ? wins.reduce((sum, r) => sum + r.profit, 0) / wins.length 
      : 0;
      
    const avgLoss = losses.length > 0
      ? Math.abs(losses.reduce((sum, r) => sum + r.profit, 0) / losses.length)
      : 0;
    
    const winRate = wins.length / results.length;
    const lossRate = losses.length / results.length;
    
    // Expectancy = (Win% × AvgWin) - (Loss% × AvgLoss)
    return (winRate * avgWin) - (lossRate * avgLoss);
  }
  
  assessExpectancy(expectancy: number, avgBetSize: number): Assessment {
    const expectancyPercent = (expectancy / avgBetSize) * 100;
    
    if (expectancyPercent < 0) {
      return { status: 'NEGATIVE', message: 'Expected to lose money per bet' };
    } else if (expectancyPercent < 1) {
      return { status: 'LOW', message: 'Minimal expected profit' };
    } else if (expectancyPercent < 5) {
      return { status: 'ACCEPTABLE', message: 'Reasonable expected profit' };
    } else {
      return { status: 'STRONG', message: 'High expected profit' };
    }
  }
}
```

## 📈 Advanced Metrics

### Maximum Drawdown Analysis

```typescript
class DrawdownAnalyzer {
  analyzeDrawdowns(results: BetResult[]): DrawdownAnalysis {
    const drawdowns: Drawdown[] = [];
    let peak = results[0].bankrollAfter;
    let peakIndex = 0;
    let inDrawdown = false;
    let drawdownStart = 0;
    
    for (let i = 0; i < results.length; i++) {
      const current = results[i].bankrollAfter;
      
      if (current > peak) {
        // New peak
        if (inDrawdown) {
          // Drawdown recovery complete
          drawdowns.push({
            startIndex: drawdownStart,
            endIndex: i - 1,
            peakValue: peak,
            troughValue: Math.min(...results.slice(drawdownStart, i).map(r => r.bankrollAfter)),
            recoveryBars: i - peakIndex
          });
          inDrawdown = false;
        }
        peak = current;
        peakIndex = i;
      } else if (current < peak && !inDrawdown) {
        // Start of drawdown
        inDrawdown = true;
        drawdownStart = i;
      }
    }
    
    const maxDD = drawdowns.length > 0
      ? Math.max(...drawdowns.map(dd => ((dd.peakValue - dd.troughValue) / dd.peakValue) * 100))
      : 0;
    
    const avgDD = drawdowns.length > 0
      ? drawdowns.reduce((sum, dd) => sum + ((dd.peakValue - dd.troughValue) / dd.peakValue * 100), 0) / drawdowns.length
      : 0;
    
    const avgRecoveryTime = drawdowns.length > 0
      ? drawdowns.reduce((sum, dd) => sum + dd.recoveryBars, 0) / drawdowns.length
      : 0;
    
    return {
      drawdowns,
      maxDrawdown: maxDD,
      averageDrawdown: avgDD,
      averageRecoveryTime: avgRecoveryTime,
      totalDrawdownEvents: drawdowns.length
    };
  }
}
```

### Sharpe Ratio & Risk-Adjusted Returns

```typescript
class RiskAdjustedMetrics {
  calculateSharpeRatio(returns: number[], riskFreeRate: number = 0): number {
    const avgReturn = returns.reduce((sum, r) => sum + r, 0) / returns.length;
    const excessReturn = avgReturn - riskFreeRate;
    
    const variance = returns.reduce((sum, r) => {
      return sum + Math.pow(r - avgReturn, 2);
    }, 0) / returns.length;
    
    const stdDev = Math.sqrt(variance);
    
    return stdDev === 0 ? 0 : excessReturn / stdDev;
  }
  
  calculateSortinoRatio(returns: number[], targetReturn: number = 0): number {
    const avgReturn = returns.reduce((sum, r) => sum + r, 0) / returns.length;
    
    // Only consider downside deviation
    const downsideReturns = returns.filter(r => r < targetReturn);
    const downsideVariance = downsideReturns.reduce((sum, r) => {
      return sum + Math.pow(r - targetReturn, 2);
    }, 0) / returns.length;
    
    const downsideDeviation = Math.sqrt(downsideVariance);
    
    return downsideDeviation === 0 ? 0 : (avgReturn - targetReturn) / downsideDeviation;
  }
  
  calculateCalmarRatio(annualizedReturn: number, maxDrawdown: number): number {
    return maxDrawdown === 0 ? 0 : annualizedReturn / maxDrawdown;
  }
}
```

### Consecutive Win/Loss Streaks

```typescript
class StreakAnalyzer {
  analyzeStreaks(results: BetResult[]): StreakAnalysis {
    let currentStreak = 0;
    let maxWinStreak = 0;
    let maxLossStreak = 0;
    const streaks: Streak[] = [];
    
    for (const result of results) {
      if (result.outcome === 'win') {
        currentStreak = currentStreak >= 0 ? currentStreak + 1 : 1;
        maxWinStreak = Math.max(maxWinStreak, currentStreak);
      } else {
        currentStreak = currentStreak <= 0 ? currentStreak - 1 : -1;
        maxLossStreak = Math.max(maxLossStreak, Math.abs(currentStreak));
      }
      
      // Record streak changes
      if (results.indexOf(result) > 0) {
        const prevOutcome = results[results.indexOf(result) - 1].outcome;
        if (prevOutcome !== result.outcome) {
          streaks.push({
            type: prevOutcome,
            length: Math.abs(currentStreak),
            endIndex: results.indexOf(result) - 1
          });
        }
      }
    }
    
    return {
      maxWinStreak,
      maxLossStreak,
      averageWinStreak: this.calculateAverageStreak(streaks.filter(s => s.type === 'win')),
      averageLossStreak: this.calculateAverageStreak(streaks.filter(s => s.type === 'loss')),
      allStreaks: streaks
    };
  }
  
  private calculateAverageStreak(streaks: Streak[]): number {
    if (streaks.length === 0) return 0;
    return streaks.reduce((sum, s) => sum + s.length, 0) / streaks.length;
  }
}
```

## 📉 Visualization & Reporting

### Equity Curve Analysis

```typescript
class EquityCurveAnalyzer {
  generateEquityCurve(results: BetResult[]): EquityCurveData {
    const data: EquityPoint[] = results.map((result, index) => ({
      bet: index + 1,
      bankroll: result.bankrollAfter,
      profit: result.profit,
      timestamp: result.timestamp
    }));
    
    return {
      points: data,
      startingBalance: results[0].bankrollAfter - results[0].profit,
      endingBalance: results[results.length - 1].bankrollAfter,
      peak: Math.max(...data.map(p => p.bankroll)),
      trough: Math.min(...data.map(p => p.bankroll))
    };
  }
  
  analyzeEquityCurveShape(curve: EquityCurveData): CurveAnalysis {
    const trend = this.calculateTrend(curve.points);
    const smoothness = this.calculateSmoothness(curve.points);
    
    return {
      trend: trend > 0 ? 'UPWARD' : trend < 0 ? 'DOWNWARD' : 'FLAT',
      trendStrength: Math.abs(trend),
      smoothness: smoothness,
      volatility: this.calculateVolatility(curve.points)
    };
  }
  
  private calculateTrend(points: EquityPoint[]): number {
    // Simple linear regression slope
    const n = points.length;
    const sumX = points.reduce((sum, _, i) => sum + i, 0);
    const sumY = points.reduce((sum, p) => sum + p.bankroll, 0);
    const sumXY = points.reduce((sum, p, i) => sum + i * p.bankroll, 0);
    const sumXX = points.reduce((sum, _, i) => sum + i * i, 0);
    
    return (n * sumXY - sumX * sumY) / (n * sumXX - sumX * sumX);
  }
  
  private calculateSmoothness(points: EquityPoint[]): number {
    // Standard deviation of changes
    const changes = [];
    for (let i = 1; i < points.length; i++) {
      changes.push(points[i].bankroll - points[i-1].bankroll);
    }
    
    const mean = changes.reduce((sum, c) => sum + c, 0) / changes.length;
    const variance = changes.reduce((sum, c) => sum + Math.pow(c - mean, 2), 0) / changes.length;
    
    return Math.sqrt(variance);
  }
  
  private calculateVolatility(points: EquityPoint[]): number {
    const returns = [];
    for (let i = 1; i < points.length; i++) {
      const returnPct = ((points[i].bankroll - points[i-1].bankroll) / points[i-1].bankroll) * 100;
      returns.push(returnPct);
    }
    
    const mean = returns.reduce((sum, r) => sum + r, 0) / returns.length;
    const variance = returns.reduce((sum, r) => sum + Math.pow(r - mean, 2), 0) / returns.length;
    
    return Math.sqrt(variance);
  }
}
```

### Performance Report Generator

```typescript
class PerformanceReportGenerator {
  generateFullReport(session: SessionData): string {
    const winRate = this.calculateWinRate(session.results);
    const roi = this.calculateROI(session);
    const profitFactor = this.calculateProfitFactor(session.results);
    const expectancy = this.calculateExpectancy(session.results);
    const drawdown = this.analyzeDrawdown(session.results);
    const sharpe = this.calculateSharpe(session.results);
    
    return `
╔════════════════════════════════════════════════════════════════╗
║              COMPREHENSIVE PERFORMANCE REPORT                   ║
╚════════════════════════════════════════════════════════════════╝

📊 SESSION OVERVIEW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Session ID:          ${session.id}
Start Time:          ${session.startTime}
End Time:            ${session.endTime}
Duration:            ${session.durationMinutes} minutes
Total Bets:          ${session.results.length}

💰 FINANCIAL METRICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Starting Bankroll:   $${session.startBankroll.toFixed(2)}
Ending Bankroll:     $${session.endBankroll.toFixed(2)}
Net Profit/Loss:     $${(session.endBankroll - session.startBankroll).toFixed(2)}
ROI:                 ${roi.toFixed(2)}%
Largest Win:         $${this.getLargestWin(session.results).toFixed(2)}
Largest Loss:        $${this.getLargestLoss(session.results).toFixed(2)}

📈 WIN/LOSS STATISTICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Win Rate:            ${winRate.toFixed(2)}%
Wins:                ${this.countWins(session.results)}
Losses:              ${this.countLosses(session.results)}
Win/Loss Ratio:      ${this.calculateWinLossRatio(session.results).toFixed(2)}
Profit Factor:       ${profitFactor.toFixed(2)}
Expectancy:          $${expectancy.toFixed(2)} per bet

🎯 RISK METRICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Max Drawdown:        ${drawdown.maxDrawdown.toFixed(2)}%
Avg Drawdown:        ${drawdown.averageDrawdown.toFixed(2)}%
Sharpe Ratio:        ${sharpe.toFixed(3)}
Risk-Adjusted ROI:   ${this.calculateRiskAdjustedROI(roi, drawdown.maxDrawdown).toFixed(2)}%

📊 STREAK ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Max Win Streak:      ${this.getMaxWinStreak(session.results)}
Max Loss Streak:     ${this.getMaxLossStreak(session.results)}
Current Streak:      ${this.getCurrentStreak(session.results)}

⚡ PERFORMANCE GRADE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Overall Grade:       ${this.calculateGrade(roi, winRate, sharpe, profitFactor)}
Risk Level:          ${this.assessRiskLevel(drawdown.maxDrawdown)}
Sustainability:      ${this.assessSustainability(expectancy, profitFactor)}

💡 RECOMMENDATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
${this.generateRecommendations(session).join('\n')}

╚════════════════════════════════════════════════════════════════╝
    `.trim();
  }
  
  private calculateGrade(
    roi: number, 
    winRate: number, 
    sharpe: number, 
    profitFactor: number
  ): string {
    let score = 0;
    
    // ROI scoring
    if (roi > 20) score += 30;
    else if (roi > 10) score += 20;
    else if (roi > 0) score += 10;
    
    // Win rate scoring
    if (winRate > 55) score += 25;
    else if (winRate > 50) score += 15;
    else if (winRate > 45) score += 10;
    
    // Sharpe ratio scoring
    if (sharpe > 2) score += 25;
    else if (sharpe > 1) score += 15;
    else if (sharpe > 0) score += 5;
    
    // Profit factor scoring
    if (profitFactor > 2) score += 20;
    else if (profitFactor > 1.5) score += 10;
    else if (profitFactor > 1) score += 5;
    
    if (score >= 80) return 'A+ (Excellent)';
    if (score >= 70) return 'A (Very Good)';
    if (score >= 60) return 'B (Good)';
    if (score >= 50) return 'C (Acceptable)';
    if (score >= 40) return 'D (Below Average)';
    return 'F (Poor)';
  }
  
  private generateRecommendations(session: SessionData): string[] {
    const recs: string[] = [];
    const metrics = this.calculateAllMetrics(session);
    
    if (metrics.roi < 0) {
      recs.push('❌ Negative ROI - Review strategy or reduce bet sizes');
    }
    
    if (metrics.winRate < 45) {
      recs.push('⚠️ Low win rate - Consider adjusting target probabilities');
    }
    
    if (metrics.maxDrawdown > 25) {
      recs.push('🔴 High drawdown - Implement stricter stop-losses');
    }
    
    if (metrics.profitFactor < 1.5) {
      recs.push('⚡ Low profit factor - Need better win/loss ratio');
    }
    
    if (metrics.maxLossStreak > 6) {
      recs.push('🛑 Long loss streaks - Add streak-based pauses');
    }
    
    if (recs.length === 0) {
      recs.push('✅ Performance is solid - Continue current approach');
      recs.push('💡 Consider gradually increasing position sizes');
    }
    
    return recs;
  }
}
```

## 🎯 Optimization Techniques

### A/B Testing Framework

```typescript
class StrategyABTesting {
  compareStrategies(
    strategyA: SessionData[], 
    strategyB: SessionData[]
  ): ComparisonResult {
    const metricsA = this.aggregateMetrics(strategyA);
    const metricsB = this.aggregateMetrics(strategyB);
    
    return {
      winner: this.determineWinner(metricsA, metricsB),
      roiDifference: metricsB.avgROI - metricsA.avgROI,
      winRateDifference: metricsB.avgWinRate - metricsA.avgWinRate,
      drawdownDifference: metricsB.avgDrawdown - metricsA.avgDrawdown,
      confidenceLevel: this.calculateStatisticalSignificance(strategyA, strategyB)
    };
  }
  
  private calculateStatisticalSignificance(
    dataA: SessionData[], 
    dataB: SessionData[]
  ): number {
    // T-test for statistical significance
    const returnsA = dataA.map(s => (s.endBankroll - s.startBankroll) / s.startBankroll);
    const returnsB = dataB.map(s => (s.endBankroll - s.startBankroll) / s.startBankroll);
    
    const meanA = returnsA.reduce((sum, r) => sum + r, 0) / returnsA.length;
    const meanB = returnsB.reduce((sum, r) => sum + r, 0) / returnsB.length;
    
    // Simplified t-statistic
    const varA = this.calculateVariance(returnsA, meanA);
    const varB = this.calculateVariance(returnsB, meanB);
    
    const pooledStdDev = Math.sqrt((varA + varB) / 2);
    const tStat = (meanB - meanA) / (pooledStdDev * Math.sqrt(2 / returnsA.length));
    
    return this.tStatToConfidence(Math.abs(tStat));
  }
  
  private tStatToConfidence(tStat: number): number {
    if (tStat > 2.576) return 99;
    if (tStat > 1.960) return 95;
    if (tStat > 1.645) return 90;
    return 80;
  }
}
```

## 📱 Real-Time Monitoring Dashboard

```typescript
interface DashboardMetrics {
  currentBankroll: number;
  sessionProfit: number;
  sessionROI: number;
  winRate: number;
  currentStreak: number;
  distanceToStopLoss: number;
  distanceToTakeProfit: number;
  betsRemaining: number;
  timeRemaining: number;
}

class RealTimeDashboard {
  updateDashboard(session: ActiveSession): DashboardMetrics {
    return {
      currentBankroll: session.currentBankroll,
      sessionProfit: session.currentBankroll - session.startBankroll,
      sessionROI: ((session.currentBankroll - session.startBankroll) / session.startBankroll) * 100,
      winRate: (session.wins / session.totalBets) * 100,
      currentStreak: session.currentStreak,
      distanceToStopLoss: this.calculateStopLossDistance(session),
      distanceToTakeProfit: this.calculateTakeProfitDistance(session),
      betsRemaining: session.maxBets - session.totalBets,
      timeRemaining: session.maxDuration - (Date.now() - session.startTime)
    };
  }
}
```

---

**Remember**: Performance analysis is not just about looking at past results—it's about identifying patterns, understanding risk, and making informed decisions for future sessions. Consistently tracking and analyzing these metrics is key to long-term success.
