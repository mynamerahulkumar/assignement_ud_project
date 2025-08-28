#!/usr/bin/env python3
"""
Main execution script for Finance Research CrewAI System

This script provides a command-line interface for running financial analysis
on publicly traded companies using the CrewAI framework.

Usage:
    python main.py --symbol AAPL
    python main.py --symbol MSFT --output reports/custom_report.md --verbose

Author: CrewAI Course Assignment 1
"""

import os
import sys
import argparse
import json
import time
from datetime import datetime
from dotenv import load_dotenv

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from crew import FinanceResearchCrewDirect, load_environment, validate_requirements


def setup_logging(verbose: bool = False):
    """Setup logging configuration"""
    import logging
    
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('finance_analysis.log')
        ]
    )
    
    return logging.getLogger(__name__)


def validate_symbol(symbol: str) -> str:
    """Validate and normalize stock symbol"""
    if not symbol:
        raise ValueError("Stock symbol cannot be empty")
    
    # Basic validation - should be 1-5 characters, alphanumeric
    symbol = symbol.upper().strip()
    if not symbol.isalnum() or len(symbol) > 5:
        raise ValueError(f"Invalid stock symbol: {symbol}")
    
    return symbol


def create_output_filename(symbol: str, output_dir: str = "reports") -> str:
    """Create output filename with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{symbol}_investment_analysis_{timestamp}.md"
    return os.path.join(output_dir, filename)


def print_analysis_summary(symbol: str, start_time: float, output_file: str):
    """Print analysis summary"""
    duration = time.time() - start_time
    
    print("\n" + "="*60)
    print("📊 FINANCIAL ANALYSIS COMPLETE")
    print("="*60)
    print(f"Company Symbol: {symbol}")
    print(f"Analysis Duration: {duration:.1f} seconds")
    print(f"Report Generated: {output_file}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if output file exists and show size
    if os.path.exists(output_file):
        file_size = os.path.getsize(output_file)
        print(f"Report Size: {file_size:,} bytes")
    
    print("="*60)


def main():
    """Main execution function"""
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="Finance Research CrewAI System - Comprehensive Stock Analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --symbol AAPL
  python main.py --symbol MSFT --verbose
  python main.py --symbol GOOGL --output custom_report.md
  python main.py --symbol TSLA --no-cache --verbose

For more information, visit: https://github.com/crewai-finance-research
        """
    )
    
    parser.add_argument(
        '--symbol', '-s',
        type=str,
        required=True,
        help='Stock ticker symbol (e.g., AAPL, MSFT, GOOGL)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='Output file path for the analysis report'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Disable caching for fresh analysis'
    )
    
    parser.add_argument(
        '--config-check',
        action='store_true',
        help='Check configuration and exit'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging(args.verbose)
    
    try:
        # Load environment variables
        load_environment()
        logger.info("Environment variables loaded")
        
        # Validate requirements
        validate_requirements()
        logger.info("Requirements validation passed")
        
        # Configuration check mode
        if args.config_check:
            print("✅ Configuration check passed!")
            print("✅ All required environment variables are set")
            print("✅ All required directories exist")
            print("✅ System ready for analysis")
            return 0
        
        # Validate stock symbol
        symbol = validate_symbol(args.symbol)
        logger.info(f"Analyzing company: {symbol}")
        
        # Setup output file
        if args.output:
            output_file = args.output
            # Ensure output directory exists
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
        else:
            output_file = create_output_filename(symbol)
        
        logger.info(f"Output file: {output_file}")
        
        # Initialize the crew
        print(f"🚀 Initializing Finance Research Crew for {symbol}...")
        crew_system = FinanceResearchCrewDirect()
        
        # Start analysis
        print(f"📈 Starting comprehensive financial analysis of {symbol}...")
        start_time = time.time()
        
        # Configure analysis parameters
        analysis_params = {
            'use_cache': not args.no_cache,
            'verbose': args.verbose,
            'output_file': output_file
        }
        
        # Run the analysis
        try:
            result = crew_system.analyze_company(symbol, **analysis_params)
            
            # Save result to file if not already saved by crew
            if result and not os.path.exists(output_file):
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(str(result))
            
            # Print success summary
            print_analysis_summary(symbol, start_time, output_file)
            
            # Show preview of report
            if os.path.exists(output_file):
                print("\n📄 REPORT PREVIEW:")
                print("-" * 40)
                with open(output_file, 'r', encoding='utf-8') as f:
                    preview = f.read()[:500]
                    print(preview + ("..." if len(preview) >= 500 else ""))
                print("-" * 40)
                print(f"\n📁 Full report available at: {output_file}")
            
            return 0
            
        except Exception as analysis_error:
            logger.error(f"Analysis failed: {str(analysis_error)}")
            print(f"❌ Analysis failed: {str(analysis_error)}")
            
            # Try to provide helpful error messages
            if "SEC_API_KEY" in str(analysis_error):
                print("\n💡 Make sure you have a valid SEC API key in your .env file")
                print("   Get a free key at: https://sec-api.io/")
            elif "OPENAI_API_KEY" in str(analysis_error):
                print("\n💡 Make sure you have a valid OpenAI API key in your .env file")
                print("   Get an API key at: https://platform.openai.com/api-keys")
            elif "rate limit" in str(analysis_error).lower():
                print("\n💡 API rate limit exceeded. Try again in a few minutes.")
            
            return 1
    
    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user")
        print("\n⚠️  Analysis interrupted by user")
        return 1
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        print(f"❌ Unexpected error: {str(e)}")
        
        if args.verbose:
            import traceback
            traceback.print_exc()
        
        return 1


def run_batch_analysis(symbols: list, output_dir: str = "reports/batch"):
    """Run analysis for multiple symbols (utility function)"""
    
    load_environment()
    validate_requirements()
    
    os.makedirs(output_dir, exist_ok=True)
    crew_system = FinanceResearchCrewDirect()
    
    results = {}
    
    for symbol in symbols:
        try:
            print(f"\n🔄 Analyzing {symbol}...")
            
            output_file = os.path.join(output_dir, f"{symbol}_analysis.md")
            result = crew_system.analyze_company(symbol, output_file=output_file)
            
            results[symbol] = {
                'status': 'success',
                'output_file': output_file,
                'result': str(result)[:200] + "..." if result else None
            }
            
            print(f"✅ {symbol} analysis complete")
            
        except Exception as e:
            results[symbol] = {
                'status': 'error',
                'error': str(e)
            }
            print(f"❌ {symbol} analysis failed: {str(e)}")
    
    # Save batch summary
    summary_file = os.path.join(output_dir, "batch_summary.json")
    with open(summary_file, 'w') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'symbols_analyzed': len(symbols),
            'successful': len([r for r in results.values() if r['status'] == 'success']),
            'failed': len([r for r in results.values() if r['status'] == 'error']),
            'results': results
        }, f, indent=2)
    
    print(f"\n📊 Batch analysis complete. Summary saved to {summary_file}")
    return results


if __name__ == "__main__":
    # Run main function and exit with appropriate code
    exit_code = main()
    sys.exit(exit_code)