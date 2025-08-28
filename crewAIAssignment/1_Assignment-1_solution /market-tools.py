"""
Market Data Tools for Finance Research CrewAI System

This module provides tools for retrieving and analyzing market data,
including stock prices, technical indicators, and market sentiment.

Author: CrewAI Course Assignment 1
Dependencies: yfinance, requests, pandas, numpy
"""

import os
import json
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
import numpy as np
import requests
from crewai_tools import BaseTool
from pydantic import BaseModel, Field


class StockData(BaseModel):
    """Data model for stock information"""
    symbol: str
    name: str
    current_price: float
    change: float
    change_percent: float
    volume: int
    market_cap: Optional[float]
    pe_ratio: Optional[float]
    dividend_yield: Optional[float]


class TechnicalIndicators(BaseModel):
    """Data model for technical analysis indicators"""
    symbol: str
    sma_20: float
    sma_50: float
    rsi: float
    macd: float
    macd_signal: float
    bollinger_upper: float
    bollinger_lower: float
    volatility: float


class MarketDataTool(BaseTool):
    """Tool for retrieving current and historical stock market data"""
    
    name: str = "Market Data Retrieval"
    description: str = (
        "Retrieve current stock price, historical data, and basic company information. "
        "Provide stock ticker symbol to get comprehensive market data."
    )

    def __init__(self):
        super().__init__()
        # Rate limiting for API calls
        self.last_request_time = 0
        self.min_request_interval = 0.2  # 5 requests per second max

    def _rate_limit(self):
        """Implement rate limiting for market data API"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()

    def _run(self, symbol: str, period: str = "1y") -> str:
        """
        Get comprehensive market data for a stock
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL')
            period: Data period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
        
        Returns:
            JSON string containing market data and company information
        """
        try:
            self._rate_limit()
            
            # Create ticker object
            ticker = yf.Ticker(symbol)
            
            # Get company info
            try:
                info = ticker.info
            except Exception:
                info = {}
            
            # Get historical data
            hist_data = ticker.history(period=period)
            
            if hist_data.empty:
                return json.dumps({
                    'success': False,
                    'error': f"No historical data found for symbol {symbol}",
                    'symbol': symbol
                }, indent=2)
            
            # Calculate current metrics
            current_price = hist_data['Close'].iloc[-1]
            prev_close = hist_data['Close'].iloc[-2] if len(hist_data) > 1 else current_price
            change = current_price - prev_close
            change_percent = (change / prev_close) * 100 if prev_close != 0 else 0
            
            # Calculate basic statistics
            returns = hist_data['Close'].pct_change().dropna()
            volatility = returns.std() * np.sqrt(252)  # Annualized volatility
            
            # Volume metrics
            avg_volume = hist_data['Volume'].mean()
            current_volume = hist_data['Volume'].iloc[-1]
            volume_ratio = current_volume / avg_volume if avg_volume != 0 else 1
            
            # Price ranges
            week_52_high = hist_data['High'].max()
            week_52_low = hist_data['Low'].min()
            
            # Extract key company information
            company_data = {
                'symbol': symbol.upper(),
                'company_name': info.get('longName', info.get('shortName', 'N/A')),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', None),
                'enterprise_value': info.get('enterpriseValue', None),
                'pe_ratio': info.get('trailingPE', None),
                'forward_pe': info.get('forwardPE', None),
                'peg_ratio': info.get('pegRatio', None),
                'price_to_book': info.get('priceToBook', None),
                'price_to_sales': info.get('priceToSalesTrailing12Months', None),
                'dividend_yield': info.get('dividendYield', None),
                'beta': info.get('beta', None),
                'employees': info.get('fullTimeEmployees', None),
                'business_summary': info.get('longBusinessSummary', 'N/A')[:500] + '...' if info.get('longBusinessSummary') else 'N/A'
            }
            
            # Current market data
            market_data = {
                'current_price': round(current_price, 2),
                'previous_close': round(prev_close, 2),
                'change': round(change, 2),
                'change_percent': round(change_percent, 2),
                'volume': int(current_volume),
                'avg_volume': int(avg_volume),
                'volume_ratio': round(volume_ratio, 2),
                '52_week_high': round(week_52_high, 2),
                '52_week_low': round(week_52_low, 2),
                'price_from_52w_high': round(((current_price - week_52_high) / week_52_high) * 100, 2),
                'price_from_52w_low': round(((current_price - week_52_low) / week_52_low) * 100, 2),
                'volatility_annualized': round(volatility * 100, 2)  # Convert to percentage
            }
            
            # Recent price performance
            performance = {}
            periods = {'1_week': 7, '1_month': 30, '3_months': 90, '6_months': 180, '1_year': 252}
            
            for period_name, days in periods.items():
                if len(hist_data) > days:
                    past_price = hist_data['Close'].iloc[-(days+1)]
                    performance[period_name] = round(((current_price - past_price) / past_price) * 100, 2)
            
            return json.dumps({
                'success': True,
                'data_period': period,
                'last_updated': datetime.now().isoformat(),
                'company_info': company_data,
                'current_market_data': market_data,
                'performance': performance,
                'data_points_retrieved': len(hist_data)
            }, indent=2)
            
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error retrieving market data: {str(e)}",
                'symbol': symbol
            }, indent=2)


class TechnicalAnalysisTool(BaseTool):
    """Tool for calculating technical analysis indicators"""
    
    name: str = "Technical Analysis Indicators"
    description: str = (
        "Calculate technical analysis indicators including moving averages, RSI, MACD, "
        "Bollinger Bands, and other momentum indicators."
    )

    def __init__(self):
        super().__init__()
        self.last_request_time = 0
        self.min_request_interval = 0.2

    def _rate_limit(self):
        """Implement rate limiting for market data API"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()

    def _calculate_rsi(self, prices: pd.Series, window: int = 14) -> float:
        """Calculate Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1]

    def _calculate_macd(self, prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[float, float, float]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        exp1 = prices.ewm(span=fast).mean()
        exp2 = prices.ewm(span=slow).mean()
        macd = exp1 - exp2
        macd_signal = macd.ewm(span=signal).mean()
        macd_histogram = macd - macd_signal
        return macd.iloc[-1], macd_signal.iloc[-1], macd_histogram.iloc[-1]

    def _calculate_bollinger_bands(self, prices: pd.Series, window: int = 20, num_std: float = 2) -> Tuple[float, float, float]:
        """Calculate Bollinger Bands"""
        sma = prices.rolling(window=window).mean()
        std = prices.rolling(window=window).std()
        upper_band = sma + (std * num_std)
        lower_band = sma - (std * num_std)
        return upper_band.iloc[-1], lower_band.iloc[-1], sma.iloc[-1]

    def _run(self, symbol: str, period: str = "1y") -> str:
        """
        Calculate technical analysis indicators for a stock
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL')
            period: Data period for calculations
        
        Returns:
            JSON string containing technical indicators
        """
        try:
            self._rate_limit()
            
            # Get historical data
            ticker = yf.Ticker(symbol)
            hist_data = ticker.history(period=period)
            
            if hist_data.empty or len(hist_data) < 50:
                return json.dumps({
                    'success': False,
                    'error': f"Insufficient data for technical analysis of {symbol}",
                    'symbol': symbol
                }, indent=2)
            
            prices = hist_data['Close']
            
            # Calculate moving averages
            sma_10 = prices.rolling(window=10).mean().iloc[-1]
            sma_20 = prices.rolling(window=20).mean().iloc[-1]
            sma_50 = prices.rolling(window=50).mean().iloc[-1]
            sma_200 = prices.rolling(window=200).mean().iloc[-1] if len(prices) >= 200 else None
            
            # Calculate exponential moving averages
            ema_12 = prices.ewm(span=12).mean().iloc[-1]
            ema_26 = prices.ewm(span=26).mean().iloc[-1]
            
            # Calculate RSI
            rsi = self._calculate_rsi(prices)
            
            # Calculate MACD
            macd, macd_signal, macd_histogram = self._calculate_macd(prices)
            
            # Calculate Bollinger Bands
            bb_upper, bb_lower, bb_middle = self._calculate_bollinger_bands(prices)
            
            # Calculate volatility
            returns = prices.pct_change().dropna()
            volatility_20d = returns.tail(20).std() * np.sqrt(252) * 100
            volatility_60d = returns.tail(60).std() * np.sqrt(252) * 100
            
            # Calculate price momentum
            current_price = prices.iloc[-1]
            momentum_5d = ((current_price - prices.iloc[-6]) / prices.iloc[-6]) * 100 if len(prices) > 5 else 0
            momentum_20d = ((current_price - prices.iloc[-21]) / prices.iloc[-21]) * 100 if len(prices) > 20 else 0
            
            # Support and resistance levels (simplified)
            recent_highs = hist_data['High'].tail(50)
            recent_lows = hist_data['Low'].tail(50)
            resistance_level = recent_highs.quantile(0.95)
            support_level = recent_lows.quantile(0.05)
            
            # Trading signals (basic)
            signals = {
                'trend': 'Bullish' if sma_20 > sma_50 else 'Bearish',
                'momentum': 'Overbought' if rsi > 70 else 'Oversold' if rsi < 30 else 'Neutral',
                'macd_signal': 'Bullish' if macd > macd_signal else 'Bearish',
                'bollinger_position': 'Upper' if current_price > bb_upper else 'Lower' if current_price < bb_lower else 'Middle'
            }
            
            # Compile results
            technical_data = {
                'symbol': symbol.upper(),
                'analysis_date': datetime.now().isoformat(),
                'current_price': round(current_price, 2),
                'moving_averages': {
                    'sma_10': round(sma_10, 2),
                    'sma_20': round(sma_20, 2),
                    'sma_50': round(sma_50, 2),
                    'sma_200': round(sma_200, 2) if sma_200 else None,
                    'ema_12': round(ema_12, 2),
                    'ema_26': round(ema_26, 2)
                },
                'momentum_indicators': {
                    'rsi_14': round(rsi, 2),
                    'macd': round(macd, 4),
                    'macd_signal': round(macd_signal, 4),
                    'macd_histogram': round(macd_histogram, 4),
                    'momentum_5d': round(momentum_5d, 2),
                    'momentum_20d': round(momentum_20d, 2)
                },
                'bollinger_bands': {
                    'upper': round(bb_upper, 2),
                    'middle': round(bb_middle, 2),
                    'lower': round(bb_lower, 2),
                    'width': round(((bb_upper - bb_lower) / bb_middle) * 100, 2)
                },
                'volatility': {
                    'volatility_20d': round(volatility_20d, 2),
                    'volatility_60d': round(volatility_60d, 2)
                },
                'support_resistance': {
                    'resistance_level': round(resistance_level, 2),
                    'support_level': round(support_level, 2),
                    'distance_to_resistance': round(((resistance_level - current_price) / current_price) * 100, 2),
                    'distance_to_support': round(((current_price - support_level) / current_price) * 100, 2)
                },
                'signals': signals
            }
            
            return json.dumps({
                'success': True,
                'technical_analysis': technical_data,
                'data_points_analyzed': len(hist_data)
            }, indent=2)
            
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error calculating technical indicators: {str(e)}",
                'symbol': symbol
            }, indent=2)


class MarketSentimentTool(BaseTool):
    """Tool for gathering market sentiment and news analysis"""
    
    name: str = "Market Sentiment Analysis"
    description: str = (
        "Gather market sentiment, news analysis, and social media sentiment "
        "for a specific stock symbol."
    )

    def __init__(self):
        super().__init__()
        self.last_request_time = 0
        self.min_request_interval = 1.0  # More conservative for news APIs

    def _rate_limit(self):
        """Implement rate limiting for sentiment analysis"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()

    def _run(self, symbol: str) -> str:
        """
        Analyze market sentiment for a stock
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL')
        
        Returns:
            JSON string containing sentiment analysis
        """
        try:
            self._rate_limit()
            
            # Get basic company info
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Calculate recent price action sentiment
            hist_data = ticker.history(period="1mo")
            if not hist_data.empty:
                recent_return = ((hist_data['Close'].iloc[-1] - hist_data['Close'].iloc[0]) / hist_data['Close'].iloc[0]) * 100
                volatility = hist_data['Close'].pct_change().std() * 100
                
                # Simple sentiment scoring based on price action
                if recent_return > 10:
                    price_sentiment = "Very Bullish"
                elif recent_return > 5:
                    price_sentiment = "Bullish"
                elif recent_return > 0:
                    price_sentiment = "Slightly Bullish"
                elif recent_return > -5:
                    price_sentiment = "Slightly Bearish"
                elif recent_return > -10:
                    price_sentiment = "Bearish"
                else:
                    price_sentiment = "Very Bearish"
            else:
                price_sentiment = "Neutral"
                recent_return = 0
                volatility = 0
            
            # Analyst sentiment (from yfinance if available)
            recommendations = {}
            try:
                recommendations_data = ticker.recommendations
                if not recommendations_data.empty:
                    latest_rec = recommendations_data.tail(5)  # Get latest 5 recommendations
                    recommendations = {
                        'total_analysts': len(latest_rec),
                        'strong_buy': len(latest_rec[latest_rec['To Grade'].str.contains('Strong Buy|Buy', case=False, na=False)]),
                        'buy': len(latest_rec[latest_rec['To Grade'].str.contains('^Buy$', case=False, na=False)]),
                        'hold': len(latest_rec[latest_rec['To Grade'].str.contains('Hold|Neutral', case=False, na=False)]),
                        'sell': len(latest_rec[latest_rec['To Grade'].str.contains('Sell', case=False, na=False)]),
                        'latest_grade': latest_rec['To Grade'].iloc[-1] if len(latest_rec) > 0 else 'N/A'
                    }
            except Exception:
                recommendations = {'error': 'Analyst recommendations not available'}
            
            # Volume sentiment
            volume_data = hist_data['Volume']
            avg_volume = volume_data.mean()
            recent_volume = volume_data.iloc[-1]
            volume_trend = "High" if recent_volume > avg_volume * 1.5 else "Normal" if recent_volume > avg_volume * 0.5 else "Low"
            
            sentiment_data = {
                'symbol': symbol.upper(),
                'company_name': info.get('longName', 'N/A'),
                'analysis_date': datetime.now().isoformat(),
                'price_sentiment': {
                    'overall': price_sentiment,
                    'monthly_return': round(recent_return, 2),
                    'volatility': round(volatility, 2),
                    'volume_trend': volume_trend,
                    'volume_ratio': round(recent_volume / avg_volume, 2) if avg_volume > 0 else 0
                },
                'analyst_sentiment': recommendations,
                'market_metrics': {
                    'market_cap': info.get('marketCap', None),
                    'pe_ratio': info.get('trailingPE', None),
                    'forward_pe': info.get('forwardPE', None),
                    'peg_ratio': info.get('pegRatio', None),
                    'beta': info.get('beta', None)
                },
                'news_availability': 'Limited - using price action analysis',
                'sentiment_score': self._calculate_sentiment_score(recent_return, volatility, volume_trend),
                'risk_factors': self._identify_risk_factors(info, recent_return, volatility)
            }
            
            return json.dumps({
                'success': True,
                'sentiment_analysis': sentiment_data
            }, indent=2)
            
        except Exception as e:
            return json.dumps({
                'success': False,
                'error': f"Error analyzing market sentiment: {str(e)}",
                'symbol': symbol
            }, indent=2)

    def _calculate_sentiment_score(self, return_pct: float, volatility: float, volume_trend: str) -> int:
        """Calculate a simple sentiment score from 1-10"""
        score = 5  # Start neutral
        
        # Adjust for returns
        if return_pct > 15:
            score += 3
        elif return_pct > 5:
            score += 2
        elif return_pct > 0:
            score += 1
        elif return_pct < -15:
            score -= 3
        elif return_pct < -5:
            score -= 2
        elif return_pct < 0:
            score -= 1
        
        # Adjust for volatility (high volatility reduces score)
        if volatility > 5:
            score -= 1
        elif volatility > 10:
            score -= 2
        
        # Adjust for volume
        if volume_trend == "High":
            score += 1
        elif volume_trend == "Low":
            score -= 1
        
        return max(1, min(10, score))

    def _identify_risk_factors(self, info: dict, return_pct: float, volatility: float) -> List[str]:
        """Identify potential risk factors"""
        risks = []
        
        if volatility > 5:
            risks.append("High volatility")
        
        if return_pct < -10:
            risks.append("Recent significant decline")
        
        pe_ratio = info.get('trailingPE')
        if pe_ratio and pe_ratio > 30:
            risks.append("High P/E ratio - valuation risk")
        
        beta = info.get('beta')
        if beta and beta > 1.5:
            risks.append("High beta - market sensitive")
        
        debt_to_equity = info.get('debtToEquity')
        if debt_to_equity and debt_to_equity > 1.0:
            risks.append("High debt levels")
        
        return risks


# Export tools for use in CrewAI agents
__all__ = [
    'MarketDataTool',
    'TechnicalAnalysisTool',
    'MarketSentimentTool',
    'StockData',
    'TechnicalIndicators'
]