"""
CrewAI Finance Research System - Main Crew Configuration

This module defines the main crew configuration with three specialized agents
for financial research, risk analysis, and report generation.

Author: CrewAI Course Assignment 1
"""

import os
from typing import List
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool, ScrapeWebsiteTool

# Import custom tools
from tools.sec_tools import SECFilingSearchTool, SECCompanyFactsTool, SECFilingContentTool
from tools.market_tools import MarketDataTool, TechnicalAnalysisTool, MarketSentimentTool
from tools.analysis_tools import FinancialRatioCalculatorTool, PeerComparisonTool, ValuationAnalysisTool


@CrewBase
class FinanceResearchCrew:
    """Finance Research CrewAI System for comprehensive stock analysis"""
    
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    def __init__(self):
        # Ensure API keys are available
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.sec_api_key = os.getenv("SEC_API_KEY")
        
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        if not self.sec_api_key:
            raise ValueError("SEC_API_KEY environment variable is required")

    @agent
    def financial_researcher(self) -> Agent:
        """Financial Data Research Agent"""
        return Agent(
            config=self.agents_config['financial_researcher'],
            verbose=True,
            tools=[
                SECFilingSearchTool(),
                SECCompanyFactsTool(),
                SECFilingContentTool(),
                MarketDataTool(),
                SerperDevTool(),
                ScrapeWebsiteTool()
            ],
            max_iter=15,
            max_execution_time=300,  # 5 minutes max
            allow_delegation=False
        )

    @agent
    def risk_analyst(self) -> Agent:
        """Risk Analysis Agent"""
        return Agent(
            config=self.agents_config['risk_analyst'],
            verbose=True,
            tools=[
                TechnicalAnalysisTool(),
                MarketSentimentTool(),
                FinancialRatioCalculatorTool(),
                PeerComparisonTool(),
                SerperDevTool(),
                ScrapeWebsiteTool()
            ],
            max_iter=15,
            max_execution_time=300,  # 5 minutes max
            allow_delegation=False
        )

    @agent
    def report_writer(self) -> Agent:
        """Investment Report Writer Agent"""
        return Agent(
            config=self.agents_config['report_writer'],
            verbose=True,
            tools=[
                ValuationAnalysisTool(),
                FinancialRatioCalculatorTool(),
                PeerComparisonTool(),
                SerperDevTool()
            ],
            max_iter=10,
            max_execution_time=240,  # 4 minutes max
            allow_delegation=False,
            markdown=True  # Enable markdown output formatting
        )

    @task
    def data_collection_task(self) -> Task:
        """Financial Data Collection Task"""
        return Task(
            config=self.tasks_config['data_collection_task'],
            agent=self.financial_researcher(),
            output_file='data/financial_data_{company_symbol}.json'
        )

    @task
    def risk_assessment_task(self) -> Task:
        """Risk Assessment Task"""
        return Task(
            config=self.tasks_config['risk_assessment_task'],
            agent=self.risk_analyst(),
            context=[self.data_collection_task()],  # Use output from data collection
            output_file='data/risk_analysis_{company_symbol}.json'
        )

    @task
    def report_generation_task(self) -> Task:
        """Investment Report Generation Task"""
        return Task(
            config=self.tasks_config['report_generation_task'],
            agent=self.report_writer(),
            context=[self.data_collection_task(), self.risk_assessment_task()],  # Use both previous outputs
            output_file='reports/{company_symbol}_investment_analysis.md',
            create_directory=True
        )

    @crew
    def crew(self) -> Crew:
        """Create and configure the finance research crew"""
        return Crew(
            agents=[
                self.financial_researcher(),
                self.risk_analyst(),
                self.report_writer()
            ],
            tasks=[
                self.data_collection_task(),
                self.risk_assessment_task(),
                self.report_generation_task()
            ],
            process=Process.sequential,
            verbose=True,
            memory=True,  # Enable crew memory for better context retention
            embedder={
                "provider": "openai",
                "config": {
                    "model": "text-embedding-3-small"
                }
            }
        )

    def analyze_company(self, company_symbol: str, **kwargs) -> str:
        """
        Analyze a specific company and generate investment report
        
        Args:
            company_symbol: Stock ticker symbol (e.g., 'AAPL')
            **kwargs: Additional parameters for analysis
        
        Returns:
            Generated investment analysis report
        """
        inputs = {
            'company_symbol': company_symbol.upper(),
            **kwargs
        }
        
        # Ensure output directories exist
        os.makedirs('data', exist_ok=True)
        os.makedirs('reports', exist_ok=True)
        
        # Execute the crew
        result = self.crew().kickoff(inputs=inputs)
        
        return result


# Alternative direct instantiation method (without decorators)
class FinanceResearchCrewDirect:
    """Alternative implementation without CrewBase decorators"""
    
    def __init__(self):
        # Load configuration
        import yaml
        
        with open('config/agents.yaml', 'r') as f:
            self.agents_config = yaml.safe_load(f)
        
        with open('config/tasks.yaml', 'r') as f:
            self.tasks_config = yaml.safe_load(f)
        
        # Verify API keys
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.sec_api_key = os.getenv("SEC_API_KEY")
        
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        if not self.sec_api_key:
            raise ValueError("SEC_API_KEY environment variable is required")

    def create_financial_researcher(self) -> Agent:
        """Create Financial Researcher Agent"""
        config = self.agents_config['financial_researcher']
        
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            verbose=True,
            tools=[
                SECFilingSearchTool(),
                SECCompanyFactsTool(), 
                SECFilingContentTool(),
                MarketDataTool(),
                SerperDevTool(),
                ScrapeWebsiteTool()
            ],
            max_iter=15,
            max_execution_time=300,
            allow_delegation=False
        )

    def create_risk_analyst(self) -> Agent:
        """Create Risk Analysis Agent"""
        config = self.agents_config['risk_analyst']
        
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            verbose=True,
            tools=[
                TechnicalAnalysisTool(),
                MarketSentimentTool(),
                FinancialRatioCalculatorTool(),
                PeerComparisonTool(),
                SerperDevTool(),
                ScrapeWebsiteTool()
            ],
            max_iter=15,
            max_execution_time=300,
            allow_delegation=False
        )

    def create_report_writer(self) -> Agent:
        """Create Report Writer Agent"""
        config = self.agents_config['report_writer']
        
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            verbose=True,
            tools=[
                ValuationAnalysisTool(),
                FinancialRatioCalculatorTool(),
                PeerComparisonTool(),
                SerperDevTool()
            ],
            max_iter=10,
            max_execution_time=240,
            allow_delegation=False,
            markdown=True
        )

    def create_data_collection_task(self, agent: Agent, company_symbol: str) -> Task:
        """Create Data Collection Task"""
        config = self.tasks_config['data_collection_task']
        
        return Task(
            description=config['description'].format(company_symbol=company_symbol),
            expected_output=config['expected_output'],
            agent=agent,
            output_file=f'data/financial_data_{company_symbol}.json'
        )

    def create_risk_assessment_task(self, agent: Agent, company_symbol: str, context_tasks: List[Task]) -> Task:
        """Create Risk Assessment Task"""
        config = self.tasks_config['risk_assessment_task']
        
        return Task(
            description=config['description'].format(company_symbol=company_symbol),
            expected_output=config['expected_output'],
            agent=agent,
            context=context_tasks,
            output_file=f'data/risk_analysis_{company_symbol}.json'
        )

    def create_report_generation_task(self, agent: Agent, company_symbol: str, context_tasks: List[Task]) -> Task:
        """Create Report Generation Task"""
        config = self.tasks_config['report_generation_task']
        
        return Task(
            description=config['description'].format(company_symbol=company_symbol),
            expected_output=config['expected_output'],
            agent=agent,
            context=context_tasks,
            output_file=f'reports/{company_symbol}_investment_analysis.md',
            create_directory=True
        )

    def create_crew(self, company_symbol: str) -> Crew:
        """Create the complete crew for analysis"""
        
        # Create agents
        financial_researcher = self.create_financial_researcher()
        risk_analyst = self.create_risk_analyst()
        report_writer = self.create_report_writer()
        
        # Create tasks
        data_task = self.create_data_collection_task(financial_researcher, company_symbol)
        risk_task = self.create_risk_assessment_task(risk_analyst, company_symbol, [data_task])
        report_task = self.create_report_generation_task(report_writer, company_symbol, [data_task, risk_task])
        
        # Create crew
        return Crew(
            agents=[financial_researcher, risk_analyst, report_writer],
            tasks=[data_task, risk_task, report_task],
            process=Process.sequential,
            verbose=True,
            memory=True,
            embedder={
                "provider": "openai",
                "config": {
                    "model": "text-embedding-3-small"
                }
            }
        )

    def analyze_company(self, company_symbol: str, **kwargs) -> str:
        """
        Analyze a specific company and generate investment report
        
        Args:
            company_symbol: Stock ticker symbol (e.g., 'AAPL')
            **kwargs: Additional parameters for analysis
        
        Returns:
            Generated investment analysis report
        """
        # Ensure output directories exist
        os.makedirs('data', exist_ok=True)
        os.makedirs('reports', exist_ok=True)
        
        # Create crew for this specific analysis
        crew = self.create_crew(company_symbol.upper())
        
        # Set up inputs
        inputs = {
            'company_symbol': company_symbol.upper(),
            **kwargs
        }
        
        # Execute analysis
        result = crew.kickoff(inputs=inputs)
        
        return result


# Utility functions for crew management
def load_environment():
    """Load environment variables from .env file"""
    from dotenv import load_dotenv
    load_dotenv()


def validate_requirements():
    """Validate that all requirements are met"""
    required_env_vars = ['OPENAI_API_KEY', 'SEC_API_KEY']
    missing_vars = []
    
    for var in required_env_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
    
    # Check if required directories exist
    required_dirs = ['config', 'tools', 'data', 'reports']
    for directory in required_dirs:
        if not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
    
    print("✅ All requirements validated successfully!")


# Export main classes
__all__ = [
    'FinanceResearchCrew',
    'FinanceResearchCrewDirect', 
    'load_environment',
    'validate_requirements'
]