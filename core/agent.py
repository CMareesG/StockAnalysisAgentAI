from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from config.settings import GOOGLE_API_KEY
from tools.finance_tools import compare_stocks, get_stock_fundamentals, get_stock_price, get_historical_data, get_stock_news, generate_stock_chart

tools = [get_stock_price, get_historical_data, get_stock_news, generate_stock_chart, get_stock_fundamentals, compare_stocks ]
def get_agent_executor():
    system_prompt = "You are a helpful financial assistant. Use your tools to answer questions about stock prices, history, news, and charts. If asked for Indian stocks, remind the user to append '.NS' (e.g., INFY.NS)."

    # Updated to gemini-2.5-flash: The current, active, and highly capable model
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite-preview", 
        temperature=0, 
        google_api_key=GOOGLE_API_KEY,
        system_instruction=system_prompt
    )

    # Return the agent
    return create_react_agent(llm, tools)