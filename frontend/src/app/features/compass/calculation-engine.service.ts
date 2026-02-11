import { Injectable } from '@angular/core';
import { firstValueFrom, Observable } from 'rxjs';
import { 
  CalculationsApi, 
  RMDRequest, 
  RMDResponse,
  TaxRequest,
  TaxResponse,
  RetirementRequest,
  RetirementResponse,
  NetWorthRequest,
  NetWorthResponse,
  InvestmentGrowthRequest,
  InvestmentGrowthResponse
} from './calculations.api';

export interface FinancialMetrics {
  totalAssets: number;
  totalLiabilities: number;
  netWorth: number;
  liquidAssets: number;
  investmentAssets: number;
  retirementAssets: number;
  monthlyIncome: number;
  monthlyExpenses: number;
  monthlySavings: number;
  savingsRate: number;
  debtToIncomeRatio: number;
  emergencyFundMonths: number;
}

export interface RetirementProjection {
  currentAge: number;
  retirementAge: number;
  yearsToRetirement: number;
  currentSavings: number;
  monthlyContribution: number;
  expectedReturnRate: number;
  projectedValueAtRetirement: number;
  monthlyRetirementIncome: number;
  yearsOfRetirement: number;
  requiredSavings: number;
  savingsGap: number;
}

export interface TaxCalculation {
  grossIncome: number;
  adjustedGrossIncome: number;
  standardDeduction: number;
  taxableIncome: number;
  federalTax: number;
  stateTax: number;
  ficaTax: number;
  totalTax: number;
  effectiveTaxRate: number;
  afterTaxIncome: number;
}

@Injectable({
  providedIn: 'root'
})
export class CalculationEngineService {
  
  // 2024 Tax brackets (simplified)
  private federalTaxBrackets = [
    { min: 0, max: 11000, rate: 0.10 },
    { min: 11000, max: 44725, rate: 0.12 },
    { min: 44725, max: 95375, rate: 0.22 },
    { min: 95375, max: 182050, rate: 0.24 },
    { min: 182050, max: 231250, rate: 0.32 },
    { min: 231250, max: 578125, rate: 0.35 },
    { min: 578125, max: Infinity, rate: 0.37 }
  ];

  private standardDeduction = 13850; // Single filer 2024
  private ficaRate = 0.0765; // Social Security + Medicare

  constructor(private calculationsApi?: CalculationsApi) { }

  /**
   * Calculate RMD using backend API
   */
  async calculateRMDFromAPI(request: RMDRequest): Promise<RMDResponse> {
    if (!this.calculationsApi) {
      throw new Error('CalculationsApi not provided');
    }
    return firstValueFrom(this.calculationsApi.calculateRMD(request));
  }

  /**
   * Calculate tax using backend API
   */
  async calculateTaxFromAPI(request: TaxRequest): Promise<TaxResponse> {
    if (!this.calculationsApi) {
      throw new Error('CalculationsApi not provided');
    }
    return firstValueFrom(this.calculationsApi.calculateTax(request));
  }

  /**
   * Calculate retirement using backend API
   */
  async calculateRetirementFromAPI(request: RetirementRequest): Promise<RetirementResponse> {
    if (!this.calculationsApi) {
      throw new Error('CalculationsApi not provided');
    }
    return firstValueFrom(this.calculationsApi.calculateRetirement(request));
  }

  /**
   * Calculate net worth using backend API
   */
  async calculateNetWorthFromAPI(request: NetWorthRequest): Promise<NetWorthResponse> {
    if (!this.calculationsApi) {
      throw new Error('CalculationsApi not provided');
    }
    return firstValueFrom(this.calculationsApi.calculateNetWorth(request));
  }

  /**
   * Calculate investment growth using backend API
   */
  async calculateInvestmentGrowthFromAPI(request: InvestmentGrowthRequest): Promise<InvestmentGrowthResponse> {
    if (!this.calculationsApi) {
      throw new Error('CalculationsApi not provided');
    }
    return firstValueFrom(this.calculationsApi.calculateInvestmentGrowth(request));
  }

  /**
   * Calculate basic financial metrics from account data
   */
  calculateFinancialMetrics(data: any): FinancialMetrics {
    const accounts = data.accounts || [];
    
    // Calculate asset totals
    let totalAssets = 0;
    let liquidAssets = 0;
    let investmentAssets = 0;
    let retirementAssets = 0;
    let totalLiabilities = 0;

    accounts.forEach((account: any) => {
      const balance = account.balance || 0;
      const type = account.type?.toLowerCase() || '';
      
      if (balance > 0) {
        totalAssets += balance;
        
        if (type.includes('checking') || type.includes('savings') || type.includes('money market')) {
          liquidAssets += balance;
        } else if (type.includes('401k') || type.includes('ira') || type.includes('retirement')) {
          retirementAssets += balance;
        } else if (type.includes('investment') || type.includes('brokerage')) {
          investmentAssets += balance;
        }
      } else if (balance < 0) {
        totalLiabilities += Math.abs(balance);
      }
    });

    // Get income and expense data
    const monthlyIncome = data.monthlyIncome || 0;
    const monthlyExpenses = data.monthlyExpenses || 0;
    const monthlySavings = monthlyIncome - monthlyExpenses;
    
    // Calculate ratios
    const savingsRate = monthlyIncome > 0 ? (monthlySavings / monthlyIncome) * 100 : 0;
    const debtToIncomeRatio = monthlyIncome > 0 ? (totalLiabilities / (monthlyIncome * 12)) * 100 : 0;
    const emergencyFundMonths = monthlyExpenses > 0 ? liquidAssets / monthlyExpenses : 0;

    return {
      totalAssets,
      totalLiabilities,
      netWorth: totalAssets - totalLiabilities,
      liquidAssets,
      investmentAssets,
      retirementAssets,
      monthlyIncome,
      monthlyExpenses,
      monthlySavings,
      savingsRate,
      debtToIncomeRatio,
      emergencyFundMonths
    };
  }

  /**
   * Calculate retirement projections
   */
  calculateRetirementProjection(data: {
    currentAge: number;
    retirementAge: number;
    currentSavings: number;
    monthlyContribution: number;
    expectedReturnRate: number;
    lifeExpectancy?: number;
    desiredMonthlyIncome?: number;
  }): RetirementProjection {
    const {
      currentAge,
      retirementAge,
      currentSavings,
      monthlyContribution,
      expectedReturnRate,
      lifeExpectancy = 85,
      desiredMonthlyIncome = 5000
    } = data;

    const yearsToRetirement = retirementAge - currentAge;
    const monthsToRetirement = yearsToRetirement * 12;
    const monthlyReturnRate = expectedReturnRate / 100 / 12;
    
    // Future value calculation
    const futureValueOfCurrentSavings = currentSavings * Math.pow(1 + monthlyReturnRate, monthsToRetirement);
    const futureValueOfContributions = monthlyContribution * 
      ((Math.pow(1 + monthlyReturnRate, monthsToRetirement) - 1) / monthlyReturnRate);
    
    const projectedValueAtRetirement = futureValueOfCurrentSavings + futureValueOfContributions;
    
    // Calculate retirement income using 4% rule
    const annualRetirementIncome = projectedValueAtRetirement * 0.04;
    const monthlyRetirementIncome = annualRetirementIncome / 12;
    
    // Calculate required savings for desired income
    const yearsOfRetirement = lifeExpectancy - retirementAge;
    const requiredSavings = desiredMonthlyIncome * 12 * 25; // Using 4% withdrawal rate
    const savingsGap = requiredSavings - projectedValueAtRetirement;

    return {
      currentAge,
      retirementAge,
      yearsToRetirement,
      currentSavings,
      monthlyContribution,
      expectedReturnRate,
      projectedValueAtRetirement,
      monthlyRetirementIncome,
      yearsOfRetirement,
      requiredSavings,
      savingsGap
    };
  }

  /**
   * Calculate tax estimates
   */
  calculateTaxes(grossIncome: number, state: string = 'CA'): TaxCalculation {
    const adjustedGrossIncome = grossIncome; // Simplified - no adjustments
    const taxableIncome = Math.max(0, adjustedGrossIncome - this.standardDeduction);
    
    // Calculate federal tax
    let federalTax = 0;
    let remainingIncome = taxableIncome;
    
    for (const bracket of this.federalTaxBrackets) {
      if (remainingIncome <= 0) break;
      
      const taxableInBracket = Math.min(remainingIncome, bracket.max - bracket.min);
      federalTax += taxableInBracket * bracket.rate;
      remainingIncome -= taxableInBracket;
    }
    
    // Calculate state tax (simplified California rates)
    const stateTaxRate = this.getStateTaxRate(state, grossIncome);
    const stateTax = grossIncome * stateTaxRate;
    
    // Calculate FICA
    const ficaTax = Math.min(grossIncome, 160200) * this.ficaRate; // 2024 SS wage base
    
    const totalTax = federalTax + stateTax + ficaTax;
    const effectiveTaxRate = grossIncome > 0 ? (totalTax / grossIncome) * 100 : 0;
    const afterTaxIncome = grossIncome - totalTax;

    return {
      grossIncome,
      adjustedGrossIncome,
      standardDeduction: this.standardDeduction,
      taxableIncome,
      federalTax,
      stateTax,
      ficaTax,
      totalTax,
      effectiveTaxRate,
      afterTaxIncome
    };
  }

  /**
   * Get state tax rate (simplified)
   */
  private getStateTaxRate(state: string, income: number): number {
    // Simplified state tax rates
    const stateTaxRates: { [key: string]: number } = {
      'CA': 0.093, // California average
      'NY': 0.0685,
      'TX': 0, // No state income tax
      'FL': 0, // No state income tax
      'WA': 0, // No state income tax
      'NV': 0, // No state income tax
      'DEFAULT': 0.05
    };
    
    return stateTaxRates[state] || stateTaxRates['DEFAULT'];
  }

  /**
   * Calculate compound interest
   */
  calculateCompoundInterest(principal: number, rate: number, years: number, compoundingFrequency: number = 12): number {
    const r = rate / 100;
    const n = compoundingFrequency;
    const t = years;
    
    return principal * Math.pow((1 + r/n), n * t);
  }

  /**
   * Calculate loan payment (mortgage, auto, etc.)
   */
  calculateLoanPayment(principal: number, annualRate: number, years: number): number {
    const monthlyRate = annualRate / 100 / 12;
    const numPayments = years * 12;
    
    if (monthlyRate === 0) {
      return principal / numPayments;
    }
    
    const payment = principal * 
      (monthlyRate * Math.pow(1 + monthlyRate, numPayments)) /
      (Math.pow(1 + monthlyRate, numPayments) - 1);
    
    return payment;
  }

  /**
   * Calculate investment growth over time
   */
  calculateInvestmentGrowth(
    initialInvestment: number,
    monthlyContribution: number,
    annualReturn: number,
    years: number
  ): { year: number; value: number }[] {
    const monthlyReturn = annualReturn / 100 / 12;
    const results = [];
    let currentValue = initialInvestment;
    
    for (let year = 1; year <= years; year++) {
      for (let month = 1; month <= 12; month++) {
        currentValue = currentValue * (1 + monthlyReturn) + monthlyContribution;
      }
      results.push({ year, value: Math.round(currentValue) });
    }
    
    return results;
  }

  /**
   * Calculate debt payoff timeline
   */
  calculateDebtPayoff(
    balance: number,
    annualRate: number,
    monthlyPayment: number
  ): { months: number; totalInterest: number } {
    const monthlyRate = annualRate / 100 / 12;
    let remainingBalance = balance;
    let totalInterest = 0;
    let months = 0;
    
    while (remainingBalance > 0 && months < 360) { // Max 30 years
      const interestCharge = remainingBalance * monthlyRate;
      const principalPayment = monthlyPayment - interestCharge;
      
      if (principalPayment <= 0) {
        // Payment doesn't cover interest
        return { months: -1, totalInterest: -1 };
      }
      
      totalInterest += interestCharge;
      remainingBalance -= principalPayment;
      months++;
      
      // Handle final payment
      if (remainingBalance < monthlyPayment) {
        totalInterest += remainingBalance * monthlyRate;
        remainingBalance = 0;
      }
    }
    
    return { months, totalInterest };
  }
}