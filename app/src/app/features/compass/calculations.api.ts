import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

export interface RMDRequest {
  client_dob?: string;
  spouse_dob?: string;
  qualified_balance: number;
  current_year?: number;
}

export interface RMDResponse {
  client_age?: number;
  spouse_age?: number;
  qualified_balance: number;
  rmd_required: boolean;
  rmd_amount: number;
  distribution_factor?: number;
  monthly_rmd: number;
  quarterly_rmd: number;
  tax_estimate_20pct: number;
  tax_estimate_25pct: number;
}

export interface TaxRequest {
  gross_income: number;
  filing_status?: string;
  state?: string;
  deductions?: number;
  withholdings?: number;
}

export interface TaxResponse {
  gross_income: number;
  adjusted_gross_income: number;
  standard_deduction: number;
  taxable_income: number;
  federal_tax: number;
  state_tax: number;
  fica_tax: number;
  total_tax: number;
  effective_tax_rate: number;
  after_tax_income: number;
  estimated_refund: number;
}

export interface RetirementRequest {
  current_age: number;
  retirement_age: number;
  current_savings: number;
  monthly_contribution: number;
  expected_return_rate?: number;
  life_expectancy?: number;
  desired_monthly_income?: number;
  inflation_rate?: number;
}

export interface RetirementResponse {
  years_to_retirement: number;
  projected_value_at_retirement: number;
  monthly_retirement_income_4pct_rule: number;
  years_of_retirement: number;
  required_savings_for_desired_income?: number;
  savings_gap?: number;
  inflation_adjusted_value: number;
  suggested_monthly_contribution?: number;
}

export interface NetWorthRequest {
  assets: { [key: string]: number };
  liabilities: { [key: string]: number };
}

export interface NetWorthResponse {
  total_assets: number;
  total_liabilities: number;
  net_worth: number;
  asset_breakdown: { [key: string]: number };
  liability_breakdown: { [key: string]: number };
  liquid_assets: number;
  investment_assets: number;
  retirement_assets: number;
  real_estate_assets: number;
}

export interface InvestmentGrowthRequest {
  initial_investment: number;
  monthly_contribution: number;
  annual_return: number;
  years: number;
  compound_frequency?: string;
}

export interface InvestmentGrowthResponse {
  final_value: number;
  total_contributions: number;
  total_earnings: number;
  year_by_year: Array<{ year: number; value: number; contributions: number; earnings: number }>;
  effective_annual_return: number;
}

@Injectable()
export class CalculationsApi extends BaseApi {

  public calculateRMD(request: RMDRequest): Observable<RMDResponse> {
    return this.post(this.url("calculations/rmd"), request);
  }

  public calculateTax(request: TaxRequest): Observable<TaxResponse> {
    return this.post(this.url("calculations/tax"), request);
  }

  public calculateRetirement(request: RetirementRequest): Observable<RetirementResponse> {
    return this.post(this.url("calculations/retirement"), request);
  }

  public calculateNetWorth(request: NetWorthRequest): Observable<NetWorthResponse> {
    return this.post(this.url("calculations/networth"), request);
  }

  public calculateInvestmentGrowth(request: InvestmentGrowthRequest): Observable<InvestmentGrowthResponse> {
    return this.post(this.url("calculations/investment-growth"), request);
  }
}