import yfinance as yf
import streamlit as st
from langchain.tools import tool

@tool
def get_stock_price(ticker: str) -> str:
    """Use this to fetch the current price and previous close of a stock. Input should be the stock ticker."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        current_price = info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))
        prev_close = info.get('previousClose', 'N/A')
        return f"{ticker} Current Price: ${current_price}, Previous Close: ${prev_close}"
    except Exception as e:
        return f"Error fetching price for {ticker}: {str(e)}"

@tool
def get_historical_data(ticker: str, period: str = "5d") -> str:
    """Use this to fetch historical price data (Open, Close, High, Low) for the last N days/months (e.g., '5d', '1mo')."""
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)
        if hist.empty:
            return f"No historical data found for {ticker} with period {period}."
        data_str = hist[['Open', 'High', 'Low', 'Close']].tail().to_string()
        return f"Recent historical data for {ticker}:\n{data_str}"
    except Exception as e:
        return f"Error fetching history for {ticker}: {str(e)}"

@tool
def get_stock_news(ticker: str) -> str:
    """Use this to fetch the latest stock-related news headlines, source, and summary for a given ticker."""
    try:
        stock = yf.Ticker(ticker)
        news = stock.news
        if not news:
            return f"No news found for {ticker}."
        
        news_str = ""
        for item in news[:3]:
            title = item.get('title', 'No Title')
            publisher = item.get('publisher', 'Unknown Source')
            link = item.get('link', '')
            news_str += f"- Headline: {title}\n  Source: {publisher}\n  Link: {link}\n\n"
        return news_str
    except Exception as e:
        return f"Error fetching news for {ticker}: {str(e)}"

@tool
def generate_stock_chart(ticker: str, period: str = "1mo") -> str:
    """Use this tool ONLY when the user asks to see a chart, trend, or line graph of a stock."""
    st.session_state['render_chart'] = {'ticker': ticker, 'period': period}
    return f"I have successfully generated the chart for {ticker} over a period of {period}. It is displayed on the screen."

# --- NEW TOOLS ADDED BELOW ---

@tool
def get_stock_fundamentals(ticker: str) -> str:
    """Use this to fetch fundamental data for a stock, including PE Ratio, Market Cap, and EPS."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        pe_ratio = info.get('trailingPE', info.get('forwardPE', 'N/A'))
        market_cap = info.get('marketCap', 'N/A')
        eps = info.get('trailingEps', info.get('forwardEps', 'N/A'))

        # Format market cap for readability
        if isinstance(market_cap, (int, float)):
            if market_cap >= 1e12:
                market_cap_str = f"${market_cap/1e12:.2f} Trillion"
            elif market_cap >= 1e9:
                market_cap_str = f"${market_cap/1e9:.2f} Billion"
            else:
                market_cap_str = f"${market_cap/1e6:.2f} Million"
        else:
            market_cap_str = str(market_cap)

        return f"Fundamentals for {ticker}:\n- P/E Ratio: {pe_ratio}\n- Market Cap: {market_cap_str}\n- EPS (Earnings Per Share): {eps}"
    except Exception as e:
        return f"Error fetching fundamentals for {ticker}: {str(e)}"

@tool
def compare_stocks(tickers: list[str], period: str = "1mo") -> str:
    """Use this to compare multiple stocks based on their percentage change and performance summary over a given period (e.g., '1mo', '1y'). Input should be a list of stock tickers."""
    try:
        if isinstance(tickers, str):
            # Fallback string parsing in case the LLM passes a comma-separated string instead of a list
            tickers = [t.strip() for t in tickers.split(',')]

        results = []
        for ticker in tickers:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            
            if hist.empty:
                results.append(f"**{ticker}**: No data available for period {period}.")
                continue

            start_price = hist['Close'].iloc[0]
            end_price = hist['Close'].iloc[-1]
            pct_change = ((end_price - start_price) / start_price) * 100

            results.append(f"**{ticker}**: Started at ${start_price:.2f}, Ended at ${end_price:.2f} | **Change: {pct_change:.2f}%**")

        summary = "\n".join(results)
        return f"Stock Comparison over the last {period}:\n{summary}"
    except Exception as e:
        return f"Error comparing stocks: {str(e)}"