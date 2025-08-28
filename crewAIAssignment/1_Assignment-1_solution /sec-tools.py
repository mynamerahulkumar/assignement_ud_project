"""
SEC API Integration Tools for Finance Research CrewAI System

This module provides tools for interacting with the SEC EDGAR database
to retrieve financial filings, company facts, and other regulatory data.

Author: CrewAI Course Assignment 1
Dependencies: sec-api, requests, pandas
"""

import os
import json
import time
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import requests
import pandas as pd
from sec_api import QueryApi, RenderApi, ExtractorApi
from crewai_tools import BaseTool
from pydantic import BaseModel, Field


class SECFilingData(BaseModel):
    """Data model for SEC filing information"""
    company_name: str
    ticker: str
    cik: str
    filing_type: str
    filing_date: str
    filing_url: str
    content: Dict[str, Any]


class SECCompanyFacts(BaseModel):
    """Data model for SEC company facts"""
    cik: str
    company_name: str
    facts: Dict[str, Any]
    units: Dict[str, Any]


class SECFilingSearchTool(BaseTool):
    """Tool for searching SEC filings for a specific company"""
    
    name: str = "SEC Filing Search"
    description: str = (
        "Search for SEC filings (10-K, 10-Q, 8-K) for a specific company. "
        "Provide company ticker symbol to retrieve latest filings."
    )

    def __init__(self):
        super().__init__()
        self.sec_api_key = os.getenv("SEC_API_KEY")
        if not self.sec_api_key:
            raise ValueError("SEC_API_KEY environment variable is required")
        
        self.query_api = QueryApi(api_key=self.sec_api_key)
        self.render_api = RenderApi(api_key=self.sec_api_key)
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1  # 10 requests per second max

    def _rate_limit(self):
        """Implement rate limiting for SEC API"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()

    def _run(self, company_symbol: str, filing_types: str = "10-K,10-Q,8-K", limit: int = 5) -> str:
        """
        Search for SEC filings for a company
        
        Args:
            company_symbol: Stock ticker symbol (e.g., 'AAPL')
            filing_types: Comma-separated filing types (default: '10-K,10-Q,8-K')
            limit: Maximum number of filings to retrieve (default: 5)
        
        Returns:
            JSON string containing filing information
        """
        try:
            self._rate_limit()
            
            # Build search query
            filing_type_list = [ft.strip() for ft in filing_types.split(',')]
            
            filings_data = []
            
            for filing_type in filing_type_list:
                query = {
                    "query": f"ticker:{company_symbol} AND formType:{filing_type}",
                    "from": "0",
                    "size": str(limit),
                    "sort": [{"filedAt": {"order": "desc"}}]
                }
                
                self._rate_limit()
                response = self.query_api.get_filings(query)
                
                if 'filings' in response and response['filings']:
                    for filing in response['filings'][:limit]:
                        filing_data = {
                            'company_name': filing.get('companyName', ''),
                            'ticker': filing.get('ticker', company_symbol),
                            'cik': filing.get('cik', ''),
                            'filing_type': filing.get('formType', ''),
                            'filing_date': filing.get('filedAt', ''),
                            'filing_url': filing.get('linkToFilingDetails', ''),
                            'accession_number': filing.get('accessionNo', ''),
                            'period_end': filing.get('periodOfReport', ''),
                            'description': filing.get('description', '')
                        }
                        filings_data.append(filing_data)
            
            # Sort by filing date (most recent first)
            filings_data.sort(key=lambda x: x['filing_date'], reverse=True)
            
            return json.dumps({
                'success': True,
                'company_symbol': company_symbol,
                'total_filings': len(filings_data),
                'filings': filings_data[:limit]
            }, indent=2)
            
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error searching SEC filings: {str(e)}",
                'company_symbol': company_symbol
            }, indent=2)


class SECCompanyFactsTool(BaseTool):
    """Tool for retrieving SEC company facts and financial data"""
    
    name: str = "SEC Company Facts"
    description: str = (
        "Retrieve company facts and financial data from SEC filings. "
        "Provides key financial metrics, ratios, and historical data."
    )

    def __init__(self):
        super().__init__()
        self.sec_api_key = os.getenv("SEC_API_KEY")
        if not self.sec_api_key:
            raise ValueError("SEC_API_KEY environment variable is required")
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1

    def _rate_limit(self):
        """Implement rate limiting for SEC API"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()

    def _get_company_cik(self, ticker: str) -> Optional[str]:
        """Get CIK number for a company ticker"""
        try:
            # Use SEC's company tickers JSON endpoint
            url = "https://www.sec.gov/files/company_tickers.json"
            headers = {
                'User-Agent': 'CrewAI Finance Research (contact@example.com)'
            }
            
            self._rate_limit()
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                for key, company_data in data.items():
                    if company_data.get('ticker', '').upper() == ticker.upper():
                        cik = str(company_data.get('cik_str', '')).zfill(10)
                        return cik
            
            return None
        except Exception:
            return None

    def _run(self, company_symbol: str) -> str:
        """
        Get company facts from SEC
        
        Args:
            company_symbol: Stock ticker symbol (e.g., 'AAPL')
        
        Returns:
            JSON string containing company facts and financial data
        """
        try:
            # Get CIK for the company
            cik = self._get_company_cik(company_symbol)
            if not cik:
                return json.dumps({
                    'success': False,
                    'error': f"Could not find CIK for ticker {company_symbol}",
                    'company_symbol': company_symbol
                }, indent=2)

            # Get company facts from SEC
            url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
            headers = {
                'User-Agent': 'CrewAI Finance Research (contact@example.com)'
            }
            
            self._rate_limit()
            response = requests.get(url, headers=headers)
            
            if response.status_code != 200:
                return json.dumps({
                    'success': False,
                    'error': f"SEC API returned status code {response.status_code}",
                    'company_symbol': company_symbol
                }, indent=2)

            data = response.json()
            
            # Extract key financial metrics
            facts = data.get('facts', {})
            us_gaap = facts.get('us-gaap', {})
            dei = facts.get('dei', {})
            
            # Key financial metrics to extract
            key_metrics = {
                # Income Statement
                'Revenues': us_gaap.get('Revenues', {}),
                'RevenueFromContractWithCustomerExcludingAssessedTax': us_gaap.get('RevenueFromContractWithCustomerExcludingAssessedTax', {}),
                'NetIncomeLoss': us_gaap.get('NetIncomeLoss', {}),
                'OperatingIncomeLoss': us_gaap.get('OperatingIncomeLoss', {}),
                'GrossProfit': us_gaap.get('GrossProfit', {}),
                'OperatingExpenses': us_gaap.get('OperatingExpenses', {}),
                'EarningsPerShareBasic': us_gaap.get('EarningsPerShareBasic', {}),
                'EarningsPerShareDiluted': us_gaap.get('EarningsPerShareDiluted', {}),
                
                # Balance Sheet
                'Assets': us_gaap.get('Assets', {}),
                'AssetsCurrent': us_gaap.get('AssetsCurrent', {}),
                'Liabilities': us_gaap.get('Liabilities', {}),
                'LiabilitiesCurrent': us_gaap.get('LiabilitiesCurrent', {}),
                'StockholdersEquity': us_gaap.get('StockholdersEquity', {}),
                'LongTermDebt': us_gaap.get('LongTermDebt', {}),
                'Cash': us_gaap.get('CashAndCashEquivalentsAtCarryingValue', {}),
                
                # Cash Flow
                'NetCashProvidedByUsedInOperatingActivities': us_gaap.get('NetCashProvidedByUsedInOperatingActivities', {}),
                'NetCashProvidedByUsedInInvestingActivities': us_gaap.get('NetCashProvidedByUsedInInvestingActivities', {}),
                'NetCashProvidedByUsedInFinancingActivities': us_gaap.get('NetCashProvidedByUsedInFinancingActivities', {}),
                
                # Company Info
                'EntityCommonStockSharesOutstanding': dei.get('EntityCommonStockSharesOutstanding', {}),
                'EntityPublicFloat': dei.get('EntityPublicFloat', {}),
            }
            
            # Get most recent values for each metric
            recent_metrics = {}
            for metric_name, metric_data in key_metrics.items():
                if metric_data and 'units' in metric_data:
                    # Get USD values (most common)
                    usd_data = metric_data['units'].get('USD', [])
                    if usd_data:
                        # Sort by end date to get most recent
                        sorted_data = sorted(usd_data, key=lambda x: x.get('end', ''), reverse=True)
                        if sorted_data:
                            recent_metrics[metric_name] = {
                                'value': sorted_data[0].get('val'),
                                'end_date': sorted_data[0].get('end'),
                                'filed_date': sorted_data[0].get('filed'),
                                'form': sorted_data[0].get('form')
                            }
            
            return json.dumps({
                'success': True,
                'company_symbol': company_symbol,
                'cik': cik,
                'company_name': data.get('entityName', ''),
                'recent_metrics': recent_metrics,
                'sic_code': data.get('sic', ''),
                'sic_description': data.get('sicDescription', ''),
                'insider_transaction_for_owner_exists': data.get('insiderTransactionForOwnerExists', False),
                'insider_transaction_for_issuer_exists': data.get('insiderTransactionForIssuerExists', False),
                'total_facts_available': len(facts)
            }, indent=2)
            
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error retrieving company facts: {str(e)}",
                'company_symbol': company_symbol
            }, indent=2)


class SECFilingContentTool(BaseTool):
    """Tool for extracting specific content from SEC filings"""
    
    name: str = "SEC Filing Content Extractor"
    description: str = (
        "Extract specific content from SEC filings such as MD&A, financial statements, "
        "and risk factors. Requires filing URL or accession number."
    )

    def __init__(self):
        super().__init__()
        self.sec_api_key = os.getenv("SEC_API_KEY")
        if not self.sec_api_key:
            raise ValueError("SEC_API_KEY environment variable is required")
        
        self.extractor_api = ExtractorApi(api_key=self.sec_api_key)
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1

    def _rate_limit(self):
        """Implement rate limiting for SEC API"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()

    def _run(self, filing_url: str, sections: str = "mda,risk_factors,business") -> str:
        """
        Extract content from SEC filing
        
        Args:
            filing_url: URL to the SEC filing
            sections: Comma-separated sections to extract (mda, risk_factors, business, etc.)
        
        Returns:
            JSON string containing extracted content
        """
        try:
            self._rate_limit()
            
            section_list = [s.strip() for s in sections.split(',')]
            extracted_content = {}
            
            for section in section_list:
                try:
                    if section.lower() == 'mda':
                        # Extract Management Discussion and Analysis
                        content = self.extractor_api.get_section(filing_url, "7", "text")
                        extracted_content['management_discussion_analysis'] = content
                    
                    elif section.lower() == 'risk_factors':
                        # Extract Risk Factors
                        content = self.extractor_api.get_section(filing_url, "1A", "text")
                        extracted_content['risk_factors'] = content
                    
                    elif section.lower() == 'business':
                        # Extract Business Description
                        content = self.extractor_api.get_section(filing_url, "1", "text")
                        extracted_content['business_description'] = content
                    
                    elif section.lower() == 'financial_statements':
                        # Extract Financial Statements (if available)
                        content = self.extractor_api.get_section(filing_url, "8", "text")
                        extracted_content['financial_statements'] = content
                        
                except Exception as section_error:
                    extracted_content[f'{section}_error'] = str(section_error)
            
            return json.dumps({
                'success': True,
                'filing_url': filing_url,
                'extracted_sections': list(extracted_content.keys()),
                'content': extracted_content
            }, indent=2)
            
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error extracting filing content: {str(e)}",
                'filing_url': filing_url
            }, indent=2)


# Export tools for use in CrewAI agents
__all__ = [
    'SECFilingSearchTool',
    'SECCompanyFactsTool', 
    'SECFilingContentTool',
    'SECFilingData',
    'SECCompanyFacts'
]