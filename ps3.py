from flask import Flask, render_template
import pandas as pd
import yfinance as yf
from datetime import datetime

# Initialize the Flask application
app = Flask(__name__)

# --- DATA PROCESSING FUNCTIONS ---

def get_investment_portfolio():
    """Reads investment holdings and fetches their current market value."""
    try:
        investments_df = pd.read_csv('investments.csv')
        portfolio = {}
        total_value = 0
        
        for index, row in investments_df.iterrows():
            ticker_symbol = row['Ticker']
            shares = row['Shares']
            stock_info = yf.Ticker(ticker_symbol)
            current_price = stock_info.history(period='1d')['Close'].iloc[0]
            market_value = shares * current_price
            portfolio[ticker_symbol] = {
                'shares': shares,
                'current_price': round(current_price, 2),
                'market_value': round(market_value, 2)
            }
            total_value += market_value
            
        return portfolio, round(total_value, 2)
    except FileNotFoundError:
        return {}, 0

def get_monthly_cash_flow():
    """Reads transactions and calculates monthly income vs. expenses."""
    try:
        transactions_df = pd.read_csv('transactions.csv')
        transactions_df['Date'] = pd.to_datetime(transactions_df['Date'])
        transactions_df['Month'] = transactions_df['Date'].dt.to_period('M').astype(str)
        
        monthly_summary = transactions_df.groupby('Month')['Amount'].agg(
            Income=lambda x: x[x > 0].sum(),
            Expenses=lambda x: abs(x[x < 0].sum())
        ).reset_index()
        
        return monthly_summary.to_dict('records')
    except FileNotFoundError:
        return []

def get_net_worth_trend():
    """Reads net worth data and calculates net worth for each period."""
    try:
        net_worth_df = pd.read_csv('net_worth.csv')
        net_worth_df['NetWorth'] = net_worth_df['Assets'] - net_worth_df['Liabilities']
        return net_worth_df.to_dict('records')
    except FileNotFoundError:
        return []

# --- FLASK ROUTE ---

@app.route('/')
def dashboard():
    """Main route to display the finance dashboard."""
    # Fetch all the data
    portfolio, portfolio_total_value = get_investment_portfolio()
    cash_flow_data = get_monthly_cash_flow()
    net_worth_data = get_net_worth_trend()
    
    # Prepare data for Chart.js
    # We pass the full dictionaries/lists and let JavaScript handle them
    
    return render_template('index.html', 
                           portfolio=portfolio,
                           portfolio_total_value=portfolio_total_value,
                           cash_flow_data=cash_flow_data,
                           net_worth_data=net_worth_data
                          )

# --- RUN THE APP ---
if __name__ == '__main__':
    app.run(debug=True)