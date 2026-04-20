import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from core.agent import get_agent_executor

# ==========================================
# Streamlit UI Configuration
# ==========================================
st.set_page_config(page_title="Stock Insights AI Agent", layout="wide")
st.title("📈 Stock Insights AI Agent")
st.write("Ask me about stock prices, historical data, news, or to show you a trend chart!")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you with stocks today?"}]

# Render existing chat
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# Capture user query
user_query = st.chat_input("E.g., What is the price of Apple? or Show me a chart of TSLA for 1mo")

if user_query:
    # Append user query to UI
    st.session_state.messages.append({"role": "user", "content": user_query})
    st.chat_message("user").write(user_query)

    try:
        # Load the agent from our core module
        agent_executor = get_agent_executor()
    except Exception as e:
        st.error(f"Configuration Error: {e}")
        st.stop()

    with st.chat_message("assistant"):
        with st.spinner("Analyzing and fetching data..."):
            # 1. Execute the Agent
            response = agent_executor.invoke({"messages": [("user", user_query)]})
            
            # 2. Extract text safely
            raw_content = response["messages"][-1].content
            final_answer = raw_content[0].get("text", "") if isinstance(raw_content, list) else raw_content
            
            # 3. Display text and save to history
            st.write(final_answer)
            st.session_state.messages.append({"role": "assistant", "content": final_answer})

            # 4. CRITICAL: Trigger Rerun if a chart was requested
            if 'render_chart' in st.session_state:
                st.rerun()  # Forces Streamlit to refresh and see the new data

# ==========================================
# 5. Chart Rendering Layer (Place this at the very bottom of app.py)
# ==========================================
if 'render_chart' in st.session_state:
    chart_info = st.session_state.pop('render_chart')
    ticker, period = chart_info['ticker'], chart_info['period']
    
    try:
        df = yf.Ticker(ticker).history(period=period)
        if not df.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df.index, y=df['Close'], mode='lines', name='Close Price'))
            fig.update_layout(title=f"{ticker} Trend ({period})", template="plotly_white")
            st.plotly_chart(fig, use_container_width=True) #
        else:
            st.warning(f"No data for {ticker}. Did you forget .NS for Indian stocks?")
    except Exception as e:
        st.error(f"Chart Error: {e}")