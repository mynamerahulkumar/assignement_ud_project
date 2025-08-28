# Finance Research CrewAI System - Assignment 1 Solution

## Project Overview

This is a complete solution for **Assignment 1: Multi-Agent Finance Research System** from the CrewAI Complete Course. The system uses three specialized AI agents to analyze publicly traded companies and generate comprehensive investment reports.

### 🎯 System Architecture

The system consists of three specialized agents working in a sequential workflow:

1. **Financial Researcher Agent** - Gathers and analyzes financial data from SEC filings and market sources
2. **Risk Analyst Agent** - Evaluates investment risks across multiple dimensions  
3. **Report Writer Agent** - Synthesizes findings into professional investment recommendations

## 📋 Prerequisites

- Python 3.10+ 
- OpenAI API Key (for GPT-4)
- SEC-API Key (free tier available)
- Optional: Serper API Key for enhanced web search

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Clone or create project directory
mkdir finance_research_crew
cd finance_research_crew

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env file with your API keys
```

### 2. Configuration

Edit `.env` file with your API keys:
```env
OPENAI_API_KEY=sk-your-openai-key-here
SEC_API_KEY=your-sec-api-key-here
SERPER_API_KEY=your-serper-key-here  # Optional
OPENAI_MODEL_NAME=gpt-4-turbo-preview
```

### 3. Run Analysis

```bash
# Analyze a specific company (e.g., Apple)
python main.py --symbol AAPL

# Run with custom output file
python main.py --symbol MSFT --output reports/msft_analysis.md

# Run with verbose logging
python main.py --symbol GOOGL --verbose
```

## 🏗️ Project Structure

```
finance_research_crew/
├── main.py                 # Main execution script
├── crew.py                 # Crew configuration and orchestration
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── README.md              # This file
├── config/
│   ├── agents.yaml        # Agent configurations
│   └── tasks.yaml         # Task definitions
├── tools/
│   ├── __init__.py
│   ├── sec_tools.py       # SEC API integration tools
│   ├── market_tools.py    # Market data tools
│   └── analysis_tools.py  # Financial analysis tools
└── reports/               # Generated reports directory
    └── sample_reports/    # Example outputs
```

## 🔧 Core Components

### Agents Configuration (config/agents.yaml)

- **Financial Researcher**: SEC filings expert, financial data analysis
- **Risk Analyst**: Risk assessment specialist, quantitative analysis
- **Report Writer**: Investment report creation, recommendation synthesis

### Tasks Configuration (config/tasks.yaml)

- **Data Collection Task**: Gather financial data from multiple sources
- **Risk Assessment Task**: Evaluate investment risks and metrics
- **Report Generation Task**: Create comprehensive investment reports

### Custom Tools (tools/)

- **SEC Tools**: SEC filing download and parsing
- **Market Tools**: Stock price data and technical analysis
- **Analysis Tools**: Financial ratio calculations and comparisons

## 📊 Sample Output

The system generates professional investment reports including:

```markdown
# Apple Inc. (AAPL) - Investment Analysis Report

## Executive Summary
**Recommendation: BUY**
**Price Target: $185.00**  
**Current Price: $175.43**
**Upside Potential: 5.5%**

## Financial Highlights
- Revenue Growth: 8.2% YoY
- Net Margin: 25.3%
- ROE: 29.8%
- Debt-to-Equity: 0.31

## Risk Assessment
**Overall Risk Rating: 6/10 (Moderate)**
- Market Risk: 7/10
- Financial Risk: 4/10  
- Operational Risk: 5/10
- Regulatory Risk: 6/10

[... detailed analysis continues ...]
```

## 🛠️ Advanced Usage

### Custom Company Analysis

```python
from crew import FinanceResearchCrew

# Initialize crew
crew = FinanceResearchCrew()

# Analyze specific company
inputs = {
    'company_symbol': 'TSLA',
    'analysis_depth': 'comprehensive',
    'include_peers': True
}

result = crew.crew().kickoff(inputs=inputs)
print(result)
```

### Batch Analysis

```python
# Analyze multiple companies
symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA']

for symbol in symbols:
    inputs = {'company_symbol': symbol}
    result = crew.crew().kickoff(inputs=inputs)
    
    # Save report
    with open(f'reports/{symbol}_analysis.md', 'w') as f:
        f.write(result)
```

## 🧪 Testing

```bash
# Run basic functionality test
python -m pytest tests/

# Test individual agents
python tools/test_sec_tools.py
python tools/test_market_tools.py

# Validate report generation
python tests/test_crew.py
```

## 📈 Features

- **SEC Filing Integration**: Automated 10-K, 10-Q, 8-K parsing
- **Real-time Market Data**: Current stock prices and technical indicators
- **Risk Assessment**: Multi-dimensional risk analysis with quantitative metrics
- **Professional Reports**: Investment-grade analysis reports
- **Configurable Agents**: Easy customization via YAML configuration
- **Error Handling**: Robust error handling and retry mechanisms
- **Batch Processing**: Analyze multiple companies efficiently

## 🔍 API Integrations

### SEC API Features Used:
- Company filings search and download
- Financial statements extraction
- Insider trading data
- Company facts and metrics

### Market Data Sources:
- Yahoo Finance API (yfinance)
- Real-time stock prices
- Historical price data
- Technical indicators

## 🚨 Important Notes

1. **Rate Limits**: SEC API has rate limits - the system includes automatic rate limiting
2. **Data Accuracy**: This is for educational purposes - not financial advice
3. **API Keys**: Keep your API keys secure and don't commit them to version control
4. **Model Costs**: GPT-4 API calls have associated costs

## 🎓 Learning Objectives Achieved

✅ **Multi-Agent Collaboration**: Three specialized agents working together  
✅ **External API Integration**: SEC API and market data integration  
✅ **Task Orchestration**: Sequential workflow with context passing  
✅ **Professional Output**: Investment-grade report generation  
✅ **Error Handling**: Robust error handling and validation  
✅ **Configurable Architecture**: YAML-based agent and task configuration  

## 🤝 Contributing

This is an educational project. Students can:
- Add new financial metrics and ratios
- Integrate additional data sources
- Enhance risk analysis models
- Improve report formatting and visualization
- Add support for different asset classes

## 📚 Resources

- [CrewAI Documentation](https://docs.crewai.com/)
- [SEC API Documentation](https://sec-api.io/docs/)
- [Yahoo Finance API](https://pypi.org/project/yfinance/)
- [OpenAI API Reference](https://platform.openai.com/docs/)

## 📄 License

This project is for educational purposes as part of the CrewAI Complete Course.

---

**Assignment Completion Status**: ✅ **COMPLETE**

**Next Steps**: Review the code, test with different companies, and customize for your specific analysis needs.