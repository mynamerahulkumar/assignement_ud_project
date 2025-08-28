"""
Financial Analysis Tools for Finance Research CrewAI System

This module provides tools for financial analysis, ratio calculations,
peer comparisons, and valuation analysis.

Author: CrewAI Course Assignment 1
Dependencies: pandas, numpy
"""

import json
import math
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import pandas as pd
import numpy as np
from crewai_tools import BaseTool
from pydantic import BaseModel, Field


class FinancialRatios(BaseModel):
    """Data model for financial ratios"""
    symbol: str
    profitability_ratios: Dict[str, float]
    liquidity_ratios: Dict[str, float]
    efficiency_ratios: Dict[str, float]
    leverage_ratios: Dict[str, float]
    valuation_ratios: Dict[str, float]


class ValuationMetrics(BaseModel):
    """Data model for valuation analysis"""
    symbol: str
    current_price: float
    fair_value_estimate: float
    price_target: float
    upside_downside: float
    valuation_method: str


class FinancialRatioCalculatorTool(BaseTool):
    """Tool for calculating comprehensive financial ratios"""
    
    name: str = "Financial Ratio Calculator"
    description: str = (
        "Calculate comprehensive financial ratios including profitability, liquidity, "
        "efficiency, leverage, and valuation ratios from financial statement data."
    )

    def _run(self, financial_data: str) -> str:
        """
        Calculate financial ratios from financial statement data
        
        Args:
            financial_data: JSON string containing financial statement data
        
        Returns:
            JSON string containing calculated financial ratios
        """
        try:
            # Parse input financial data
            data = json.loads(financial_data)
            
            if not data.get('success', False):
                return json.dumps({
                    'success': False,
                    'error': 'Invalid financial data provided',
                    'ratios': {}
                }, indent=2)
            
            # Extract financial metrics
            metrics = data.get('recent_metrics', {})
            symbol = data.get('company_symbol', 'N/A')
            
            # Initialize ratio categories
            profitability_ratios = {}
            liquidity_ratios = {}
            efficiency_ratios = {}
            leverage_ratios = {}
            valuation_ratios = {}
            
            # Extract key financial statement items
            revenue = self._get_metric_value(metrics, 'Revenues') or self._get_metric_value(metrics, 'RevenueFromContractWithCustomerExcludingAssessedTax')
            net_income = self._get_metric_value(metrics, 'NetIncomeLoss')
            operating_income = self._get_metric_value(metrics, 'OperatingIncomeLoss')
            gross_profit = self._get_metric_value(metrics, 'GrossProfit')
            total_assets = self._get_metric_value(metrics, 'Assets')
            current_assets = self._get_metric_value(metrics, 'AssetsCurrent')
            total_liabilities = self._get_metric_value(metrics, 'Liabilities')
            current_liabilities = self._get_metric_value(metrics, 'LiabilitiesCurrent')
            stockholders_equity = self._get_metric_value(metrics, 'StockholdersEquity')
            long_term_debt = self._get_metric_value(metrics, 'LongTermDebt')
            cash = self._get_metric_value(metrics, 'Cash')
            operating_cash_flow = self._get_metric_value(metrics, 'NetCashProvidedByUsedInOperatingActivities')
            shares_outstanding = self._get_metric_value(metrics, 'EntityCommonStockSharesOutstanding')
            
            # PROFITABILITY RATIOS
            if revenue and revenue > 0:
                if gross_profit:
                    profitability_ratios['gross_margin'] = round((gross_profit / revenue) * 100, 2)
                
                if operating_income:
                    profitability_ratios['operating_margin'] = round((operating_income / revenue) * 100, 2)
                
                if net_income:
                    profitability_ratios['net_profit_margin'] = round((net_income / revenue) * 100, 2)
            
            if total_assets and total_assets > 0:
                if net_income:
                    profitability_ratios['return_on_assets'] = round((net_income / total_assets) * 100, 2)
            
            if stockholders_equity and stockholders_equity > 0:
                if net_income:
                    profitability_ratios['return_on_equity'] = round((net_income / stockholders_equity) * 100, 2)
            
            # LIQUIDITY RATIOS
            if current_liabilities and current_liabilities > 0:
                if current_assets:
                    liquidity_ratios['current_ratio'] = round(current_assets / current_liabilities, 2)
                
                # Quick ratio (assuming inventory is 10% of current assets if not provided)
                inventory_estimate = current_assets * 0.1 if current_assets else 0
                quick_assets = current_assets - inventory_estimate if current_assets else 0
                if quick_assets > 0:
                    liquidity_ratios['quick_ratio'] = round(quick_assets / current_liabilities, 2)
                
                if cash:
                    liquidity_ratios['cash_ratio'] = round(cash / current_liabilities, 2)
            
            # EFFICIENCY RATIOS
            if total_assets and total_assets > 0 and revenue:
                efficiency_ratios['asset_turnover'] = round(revenue / total_assets, 2)
            
            if stockholders_equity and stockholders_equity > 0 and revenue:
                efficiency_ratios['equity_turnover'] = round(revenue / stockholders_equity, 2)
            
            # LEVERAGE RATIOS
            if stockholders_equity and stockholders_equity > 0:
                if total_liabilities:
                    leverage_ratios['debt_to_equity'] = round(total_liabilities / stockholders_equity, 2)
                
                if long_term_debt:
                    leverage_ratios['long_term_debt_to_equity'] = round(long_term_debt / stockholders_equity, 2)
            
            if total_assets and total_assets > 0:
                if total_liabilities:
                    leverage_ratios['debt_to_assets'] = round(total_liabilities / total_assets, 2)
                
                equity_ratio = stockholders_equity / total_assets if stockholders_equity else 0
                leverage_ratios['equity_ratio'] = round(equity_ratio, 2)
            
            # Interest coverage ratio (using operating income as proxy)
            if operating_income and operating_income > 0:
                # Estimate interest expense as 3% of long-term debt if not provided
                estimated_interest = (long_term_debt * 0.03) if long_term_debt else 0
                if estimated_interest > 0:
                    leverage_ratios['estimated_interest_coverage'] = round(operating_income / estimated_interest, 2)
            
            # VALUATION RATIOS (basic calculations without market data)
            if shares_outstanding and shares_outstanding > 0:
                if net_income:
                    valuation_ratios['earnings_per_share'] = round(net_income / shares_outstanding, 2)
                
                if stockholders_equity:
                    valuation_ratios['book_value_per_share'] = round(stockholders_equity / shares_outstanding, 2)
                
                if operating_cash_flow:
                    valuation_ratios['operating_cash_flow_per_share'] = round(operating_cash_flow / shares_outstanding, 2)
            
            # Calculate financial strength score
            strength_score = self._calculate_financial_strength_score(
                profitability_ratios, liquidity_ratios, efficiency_ratios, leverage_ratios
            )
            
            return json.dumps({
                'success': True,
                'symbol': symbol,
                'analysis_date': datetime.now().isoformat(),
                'financial_ratios': {
                    'profitability_ratios': profitability_ratios,
                    'liquidity_ratios': liquidity_ratios,
                    'efficiency_ratios': efficiency_ratios,
                    'leverage_ratios': leverage_ratios,
                    'valuation_ratios': valuation_ratios
                },
                'financial_strength_score': strength_score,
                'data_quality': self._assess_data_quality(metrics)
            }, indent=2)
            
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error calculating financial ratios: {str(e)}",
                'ratios': {}
            }, indent=2)

    def _get_metric_value(self, metrics: dict, metric_name: str) -> Optional[float]:
        """Extract metric value from SEC company facts data"""
        if metric_name in metrics and isinstance(metrics[metric_name], dict):
            return metrics[metric_name].get('value')
        return None

    def _calculate_financial_strength_score(self, profit_ratios: dict, liquid_ratios: dict, 
                                          efficiency_ratios: dict, leverage_ratios: dict) -> dict:
        """Calculate overall financial strength score"""
        scores = {}
        
        # Profitability score (0-25 points)
        profit_score = 0
        if profit_ratios.get('net_profit_margin', 0) > 15:
            profit_score += 8
        elif profit_ratios.get('net_profit_margin', 0) > 10:
            profit_score += 6
        elif profit_ratios.get('net_profit_margin', 0) > 5:
            profit_score += 4
        
        if profit_ratios.get('return_on_equity', 0) > 20:
            profit_score += 8
        elif profit_ratios.get('return_on_equity', 0) > 15:
            profit_score += 6
        elif profit_ratios.get('return_on_equity', 0) > 10:
            profit_score += 4
        
        if profit_ratios.get('return_on_assets', 0) > 10:
            profit_score += 9
        elif profit_ratios.get('return_on_assets', 0) > 5:
            profit_score += 6
        elif profit_ratios.get('return_on_assets', 0) > 2:
            profit_score += 3
        
        scores['profitability_score'] = min(25, profit_score)
        
        # Liquidity score (0-25 points)
        liquid_score = 0
        current_ratio = liquid_ratios.get('current_ratio', 0)
        if current_ratio > 2:
            liquid_score += 10
        elif current_ratio > 1.5:
            liquid_score += 8
        elif current_ratio > 1:
            liquid_score += 5
        
        quick_ratio = liquid_ratios.get('quick_ratio', 0)
        if quick_ratio > 1.5:
            liquid_score += 10
        elif quick_ratio > 1:
            liquid_score += 8
        elif quick_ratio > 0.5:
            liquid_score += 5
        
        cash_ratio = liquid_ratios.get('cash_ratio', 0)
        if cash_ratio > 0.5:
            liquid_score += 5
        elif cash_ratio > 0.2:
            liquid_score += 3
        
        scores['liquidity_score'] = min(25, liquid_score)
        
        # Efficiency score (0-25 points)
        efficiency_score = 0
        asset_turnover = efficiency_ratios.get('asset_turnover', 0)
        if asset_turnover > 1:
            efficiency_score += 15
        elif asset_turnover > 0.5:
            efficiency_score += 10
        elif asset_turnover > 0.2:
            efficiency_score += 5
        
        equity_turnover = efficiency_ratios.get('equity_turnover', 0)
        if equity_turnover > 3:
            efficiency_score += 10
        elif equity_turnover > 2:
            efficiency_score += 8
        elif equity_turnover > 1:
            efficiency_score += 5
        
        scores['efficiency_score'] = min(25, efficiency_score)
        
        # Leverage score (0-25 points, lower leverage = higher score)
        leverage_score = 25  # Start with max points
        debt_to_equity = leverage_ratios.get('debt_to_equity', 0)
        if debt_to_equity > 2:
            leverage_score -= 15
        elif debt_to_equity > 1:
            leverage_score -= 10
        elif debt_to_equity > 0.5:
            leverage_score -= 5
        
        debt_to_assets = leverage_ratios.get('debt_to_assets', 0)
        if debt_to_assets > 0.7:
            leverage_score -= 10
        elif debt_to_assets > 0.5:
            leverage_score -= 5
        
        scores['leverage_score'] = max(0, leverage_score)
        
        # Overall score
        total_score = sum(scores.values())
        scores['overall_score'] = total_score
        scores['grade'] = self._get_financial_grade(total_score)
        
        return scores

    def _get_financial_grade(self, score: int) -> str:
        """Convert numerical score to letter grade"""
        if score >= 90:
            return 'A+'
        elif score >= 85:
            return 'A'
        elif score >= 80:
            return 'A-'
        elif score >= 75:
            return 'B+'
        elif score >= 70:
            return 'B'
        elif score >= 65:
            return 'B-'
        elif score >= 60:
            return 'C+'
        elif score >= 55:
            return 'C'
        elif score >= 50:
            return 'C-'
        elif score >= 45:
            return 'D+'
        elif score >= 40:
            return 'D'
        else:
            return 'F'

    def _assess_data_quality(self, metrics: dict) -> dict:
        """Assess the quality and completeness of financial data"""
        total_metrics = len(metrics)
        complete_metrics = sum(1 for m in metrics.values() if isinstance(m, dict) and m.get('value') is not None)
        
        completeness = (complete_metrics / total_metrics * 100) if total_metrics > 0 else 0
        
        # Check for key metrics
        key_metrics = ['Revenues', 'NetIncomeLoss', 'Assets', 'StockholdersEquity']
        key_available = sum(1 for key in key_metrics if key in metrics and 
                           isinstance(metrics[key], dict) and metrics[key].get('value') is not None)
        
        return {
            'completeness_percentage': round(completeness, 1),
            'total_metrics_available': total_metrics,
            'complete_metrics': complete_metrics,
            'key_metrics_available': f"{key_available}/{len(key_metrics)}",
            'data_quality_grade': 'High' if completeness > 80 else 'Medium' if completeness > 60 else 'Low'
        }


class PeerComparisonTool(BaseTool):
    """Tool for comparing financial metrics with peer companies"""
    
    name: str = "Peer Comparison Analysis"
    description: str = (
        "Compare financial ratios and performance metrics with industry peers. "
        "Provide company financial data and peer company symbols for comparison."
    )

    def _run(self, company_ratios: str, peer_symbols: str = "") -> str:
        """
        Compare company ratios with industry peers
        
        Args:
            company_ratios: JSON string containing company financial ratios
            peer_symbols: Comma-separated peer company symbols
        
        Returns:
            JSON string containing peer comparison analysis
        """
        try:
            # Parse company ratios
            ratios_data = json.loads(company_ratios)
            
            if not ratios_data.get('success', False):
                return json.dumps({
                    'success': False,
                    'error': 'Invalid company ratios data provided'
                }, indent=2)
            
            symbol = ratios_data.get('symbol', 'N/A')
            company_ratios_dict = ratios_data.get('financial_ratios', {})
            
            # Industry benchmarks (simplified - in real implementation, would fetch from database)
            industry_benchmarks = {
                'profitability_ratios': {
                    'gross_margin': {'good': 40, 'average': 25, 'poor': 15},
                    'operating_margin': {'good': 20, 'average': 10, 'poor': 5},
                    'net_profit_margin': {'good': 15, 'average': 8, 'poor': 3},
                    'return_on_assets': {'good': 10, 'average': 5, 'poor': 2},
                    'return_on_equity': {'good': 20, 'average': 12, 'poor': 5}
                },
                'liquidity_ratios': {
                    'current_ratio': {'good': 2.0, 'average': 1.5, 'poor': 1.0},
                    'quick_ratio': {'good': 1.5, 'average': 1.0, 'poor': 0.5},
                    'cash_ratio': {'good': 0.5, 'average': 0.2, 'poor': 0.1}
                },
                'efficiency_ratios': {
                    'asset_turnover': {'good': 1.0, 'average': 0.6, 'poor': 0.3},
                    'equity_turnover': {'good': 2.5, 'average': 1.5, 'poor': 0.8}
                },
                'leverage_ratios': {
                    'debt_to_equity': {'good': 0.3, 'average': 0.6, 'poor': 1.2},  # Lower is better
                    'debt_to_assets': {'good': 0.3, 'average': 0.5, 'poor': 0.7},  # Lower is better
                    'equity_ratio': {'good': 0.7, 'average': 0.5, 'poor': 0.3}
                }
            }
            
            # Compare company ratios with benchmarks
            comparison_results = {}
            
            for category, ratios in company_ratios_dict.items():
                if category in industry_benchmarks:
                    comparison_results[category] = {}
                    benchmarks = industry_benchmarks[category]
                    
                    for ratio_name, ratio_value in ratios.items():
                        if ratio_name in benchmarks and ratio_value is not None:
                            benchmark = benchmarks[ratio_name]
                            
                            # Determine performance vs benchmark
                            if category == 'leverage_ratios' and ratio_name in ['debt_to_equity', 'debt_to_assets']:
                                # For debt ratios, lower is better
                                if ratio_value <= benchmark['good']:
                                    performance = 'Excellent'
                                elif ratio_value <= benchmark['average']:
                                    performance = 'Good'
                                elif ratio_value <= benchmark['poor']:
                                    performance = 'Average'
                                else:
                                    performance = 'Poor'
                            else:
                                # For most ratios, higher is better
                                if ratio_value >= benchmark['good']:
                                    performance = 'Excellent'
                                elif ratio_value >= benchmark['average']:
                                    performance = 'Good'
                                elif ratio_value >= benchmark['poor']:
                                    performance = 'Average'
                                else:
                                    performance = 'Poor'
                            
                            comparison_results[category][ratio_name] = {
                                'company_value': ratio_value,
                                'industry_good': benchmark['good'],
                                'industry_average': benchmark['average'],
                                'industry_poor': benchmark['poor'],
                                'performance_vs_industry': performance,
                                'percentile_estimate': self._estimate_percentile(ratio_value, benchmark, category, ratio_name)
                            }
            
            # Generate overall assessment
            overall_assessment = self._generate_overall_assessment(comparison_results)
            
            # Identify strengths and weaknesses
            strengths, weaknesses = self._identify_strengths_weaknesses(comparison_results)
            
            return json.dumps({
                'success': True,
                'symbol': symbol,
                'analysis_date': datetime.now().isoformat(),
                'peer_comparison': comparison_results,
                'overall_assessment': overall_assessment,
                'competitive_strengths': strengths,
                'areas_for_improvement': weaknesses,
                'benchmark_source': 'Industry averages (simplified for demonstration)',
                'peer_symbols_requested': peer_symbols.split(',') if peer_symbols else []
            }, indent=2)
            
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error performing peer comparison: {str(e)}"
            }, indent=2)

    def _estimate_percentile(self, value: float, benchmark: dict, category: str, ratio_name: str) -> int:
        """Estimate percentile ranking based on benchmark"""
        if category == 'leverage_ratios' and ratio_name in ['debt_to_equity', 'debt_to_assets']:
            # For debt ratios, lower is better
            if value <= benchmark['good']:
                return 90
            elif value <= benchmark['average']:
                return 70
            elif value <= benchmark['poor']:
                return 40
            else:
                return 20
        else:
            # For most ratios, higher is better
            if value >= benchmark['good']:
                return 90
            elif value >= benchmark['average']:
                return 70
            elif value >= benchmark['poor']:
                return 40
            else:
                return 20

    def _generate_overall_assessment(self, results: dict) -> dict:
        """Generate overall competitive assessment"""
        total_metrics = 0
        excellent_count = 0
        good_count = 0
        average_count = 0
        poor_count = 0
        
        for category_results in results.values():
            for metric_result in category_results.values():
                total_metrics += 1
                performance = metric_result['performance_vs_industry']
                if performance == 'Excellent':
                    excellent_count += 1
                elif performance == 'Good':
                    good_count += 1
                elif performance == 'Average':
                    average_count += 1
                elif performance == 'Poor':
                    poor_count += 1
        
        if total_metrics == 0:
            return {'overall_grade': 'N/A', 'assessment': 'Insufficient data for assessment'}
        
        excellent_pct = (excellent_count / total_metrics) * 100
        good_pct = (good_count / total_metrics) * 100
        
        if excellent_pct >= 60:
            grade = 'A'
            assessment = 'Strong competitive position'
        elif excellent_pct + good_pct >= 70:
            grade = 'B'
            assessment = 'Good competitive position'
        elif excellent_pct + good_pct >= 50:
            grade = 'C'
            assessment = 'Average competitive position'
        else:
            grade = 'D'
            assessment = 'Below average competitive position'
        
        return {
            'overall_grade': grade,
            'assessment': assessment,
            'metrics_breakdown': {
                'total_metrics': total_metrics,
                'excellent': excellent_count,
                'good': good_count,
                'average': average_count,
                'poor': poor_count
            }
        }

    def _identify_strengths_weaknesses(self, results: dict) -> Tuple[List[str], List[str]]:
        """Identify key strengths and weaknesses"""
        strengths = []
        weaknesses = []
        
        for category, category_results in results.items():
            category_name = category.replace('_', ' ').title()
            
            excellent_metrics = []
            poor_metrics = []
            
            for metric_name, metric_result in category_results.items():
                performance = metric_result['performance_vs_industry']
                metric_display = metric_name.replace('_', ' ').title()
                
                if performance == 'Excellent':
                    excellent_metrics.append(metric_display)
                elif performance == 'Poor':
                    poor_metrics.append(metric_display)
            
            if excellent_metrics:
                strengths.append(f"{category_name}: {', '.join(excellent_metrics)}")
            
            if poor_metrics:
                weaknesses.append(f"{category_name}: {', '.join(poor_metrics)}")
        
        return strengths, weaknesses


class ValuationAnalysisTool(BaseTool):
    """Tool for performing basic valuation analysis"""
    
    name: str = "Valuation Analysis"
    description: str = (
        "Perform basic valuation analysis using financial data and market information. "
        "Calculate fair value estimates using multiple valuation methods."
    )

    def _run(self, financial_data: str, market_data: str = "") -> str:
        """
        Perform valuation analysis
        
        Args:
            financial_data: JSON string containing financial statement data
            market_data: JSON string containing market data (optional)
        
        Returns:
            JSON string containing valuation analysis
        """
        try:
            # Parse financial data
            fin_data = json.loads(financial_data)
            symbol = fin_data.get('company_symbol', 'N/A')
            metrics = fin_data.get('recent_metrics', {})
            
            # Parse market data if provided
            market_info = {}
            current_price = None
            if market_data:
                try:
                    market_parsed = json.loads(market_data)
                    market_info = market_parsed.get('current_market_data', {})
                    current_price = market_info.get('current_price', 0)
                except:
                    pass
            
            # Extract key financial metrics
            revenue = self._get_metric_value(metrics, 'Revenues') or self._get_metric_value(metrics, 'RevenueFromContractWithCustomerExcludingAssessedTax')
            net_income = self._get_metric_value(metrics, 'NetIncomeLoss')
            stockholders_equity = self._get_metric_value(metrics, 'StockholdersEquity')
            total_assets = self._get_metric_value(metrics, 'Assets')
            operating_cash_flow = self._get_metric_value(metrics, 'NetCashProvidedByUsedInOperatingActivities')
            shares_outstanding = self._get_metric_value(metrics, 'EntityCommonStockSharesOutstanding')
            
            valuation_methods = {}
            
            # 1. Book Value Method
            if stockholders_equity and shares_outstanding:
                book_value_per_share = stockholders_equity / shares_outstanding
                valuation_methods['book_value'] = {
                    'value_per_share': round(book_value_per_share, 2),
                    'method': 'Book Value',
                    'description': 'Net worth per share based on balance sheet equity'
                }
            
            # 2. Earnings-based Valuation (P/E method)
            if net_income and shares_outstanding and net_income > 0:
                eps = net_income / shares_outstanding
                
                # Use industry average P/E ratios (simplified)
                conservative_pe = 15
                average_pe = 20
                growth_pe = 25
                
                valuation_methods['earnings_conservative'] = {
                    'value_per_share': round(eps * conservative_pe, 2),
                    'method': 'P/E Conservative',
                    'pe_ratio': conservative_pe,
                    'eps': round(eps, 2),
                    'description': f'Conservative valuation using P/E of {conservative_pe}'
                }
                
                valuation_methods['earnings_average'] = {
                    'value_per_share': round(eps * average_pe, 2),
                    'method': 'P/E Average',
                    'pe_ratio': average_pe,
                    'eps': round(eps, 2),
                    'description': f'Average valuation using P/E of {average_pe}'
                }
                
                valuation_methods['earnings_growth'] = {
                    'value_per_share': round(eps * growth_pe, 2),
                    'method': 'P/E Growth',
                    'pe_ratio': growth_pe,
                    'eps': round(eps, 2),
                    'description': f'Growth valuation using P/E of {growth_pe}'
                }
            
            # 3. Revenue-based Valuation
            if revenue and shares_outstanding:
                revenue_per_share = revenue / shares_outstanding
                
                # Use industry average price-to-sales ratios
                conservative_ps = 2
                average_ps = 4
                growth_ps = 6
                
                valuation_methods['revenue_conservative'] = {
                    'value_per_share': round(revenue_per_share * conservative_ps, 2),
                    'method': 'P/S Conservative',
                    'ps_ratio': conservative_ps,
                    'revenue_per_share': round(revenue_per_share, 2),
                    'description': f'Conservative valuation using P/S of {conservative_ps}'
                }
                
                valuation_methods['revenue_average'] = {
                    'value_per_share': round(revenue_per_share * average_ps, 2),
                    'method': 'P/S Average',
                    'ps_ratio': average_ps,
                    'revenue_per_share': round(revenue_per_share, 2),
                    'description': f'Average valuation using P/S of {average_ps}'
                }
            
            # 4. Cash Flow-based Valuation
            if operating_cash_flow and shares_outstanding and operating_cash_flow > 0:
                cf_per_share = operating_cash_flow / shares_outstanding
                
                # Use price-to-cash-flow ratios
                conservative_pcf = 10
                average_pcf = 15
                
                valuation_methods['cash_flow_conservative'] = {
                    'value_per_share': round(cf_per_share * conservative_pcf, 2),
                    'method': 'P/CF Conservative',
                    'pcf_ratio': conservative_pcf,
                    'cf_per_share': round(cf_per_share, 2),
                    'description': f'Conservative valuation using P/CF of {conservative_pcf}'
                }
                
                valuation_methods['cash_flow_average'] = {
                    'value_per_share': round(cf_per_share * average_pcf, 2),
                    'method': 'P/CF Average',
                    'pcf_ratio': average_pcf,
                    'cf_per_share': round(cf_per_share, 2),
                    'description': f'Average valuation using P/CF of {average_pcf}'
                }
            
            # Calculate consensus fair value
            if valuation_methods:
                values = [method['value_per_share'] for method in valuation_methods.values()]
                fair_value_estimate = sum(values) / len(values)
                
                # Price target (conservative approach)
                conservative_values = [v for k, v in valuation_methods.items() if 'conservative' in k.lower()]
                if conservative_values:
                    price_target = sum([method['value_per_share'] for method in conservative_values]) / len(conservative_values)
                else:
                    price_target = fair_value_estimate * 0.9  # 10% discount for conservatism
                
                # Calculate upside/downside if current price available
                upside_downside = None
                if current_price and current_price > 0:
                    upside_downside = ((price_target - current_price) / current_price) * 100
                
                # Investment recommendation
                if upside_downside is not None:
                    if upside_downside > 20:
                        recommendation = 'Strong Buy'
                    elif upside_downside > 10:
                        recommendation = 'Buy'
                    elif upside_downside > -10:
                        recommendation = 'Hold'
                    elif upside_downside > -20:
                        recommendation = 'Sell'
                    else:
                        recommendation = 'Strong Sell'
                else:
                    recommendation = 'Hold (insufficient market data)'
                
                return json.dumps({
                    'success': True,
                    'symbol': symbol,
                    'analysis_date': datetime.now().isoformat(),
                    'current_price': current_price,
                    'valuation_methods': valuation_methods,
                    'consensus_fair_value': round(fair_value_estimate, 2),
                    'price_target': round(price_target, 2),
                    'upside_downside_percent': round(upside_downside, 2) if upside_downside else None,
                    'investment_recommendation': recommendation,
                    'valuation_summary': {
                        'methods_used': len(valuation_methods),
                        'price_range': {
                            'low': round(min(values), 2),
                            'high': round(max(values), 2)
                        },
                        'confidence_level': 'Medium' if len(valuation_methods) >= 3 else 'Low'
                    }
                }, indent=2)
            else:
                return json.dumps({
                    'success': False,
                    'error': 'Insufficient financial data for valuation analysis',
                    'symbol': symbol
                }, indent=2)
                
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error performing valuation analysis: {str(e)}"
            }, indent=2)

    def _get_metric_value(self, metrics: dict, metric_name: str) -> Optional[float]:
        """Extract metric value from SEC company facts data"""
        if metric_name in metrics and isinstance(metrics[metric_name], dict):
            return metrics[metric_name].get('value')
        return None


# Export tools for use in CrewAI agents
__all__ = [
    'FinancialRatioCalculatorTool',
    'PeerComparisonTool',
    'ValuationAnalysisTool',
    'FinancialRatios',
    'ValuationMetrics'
]