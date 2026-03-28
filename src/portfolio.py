import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ----------------------------
# Load Data
# ----------------------------
data_path = os.path.join(os.getcwd(), "data")

file_names = [f for f in os.listdir(data_path) if f.endswith('.csv')]
dataframes = [pd.read_csv(os.path.join(data_path, f)) for f in file_names]

cleaned_prices = []

for i, df in enumerate(dataframes):
    df['Date'] = pd.to_datetime(df['Date'])
    df.set_index('Date', inplace=True)
    df = df.sort_index()

    df = df[['Price']]
    df.columns = [f'Asset_{i+1}']

    cleaned_prices.append(df)

prices = pd.concat(cleaned_prices, axis=1)
prices.dropna(inplace=True)

prices = prices.replace(',', '', regex=True).astype(float)

# ----------------------------
# Returns
# ----------------------------
returns = np.log(prices / prices.shift(1))
returns.dropna(inplace=True)

mean_returns = returns.mean()
cov_matrix = returns.cov()

# ----------------------------
# Portfolio Simulation
# ----------------------------
num_portfolios = 5000
results = np.zeros((3, num_portfolios))
all_weights = []

for i in range(num_portfolios):
    weights = np.random.random(len(returns.columns))
    weights /= np.sum(weights)

    all_weights.append(weights)

    portfolio_return = np.dot(weights, mean_returns)
    portfolio_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))

    results[0, i] = portfolio_return
    results[1, i] = portfolio_std
    results[2, i] = portfolio_return / portfolio_std

results_df = pd.DataFrame(results.T, columns=['Return', 'Volatility', 'Sharpe'])

# ----------------------------
# Optimal Portfolios
# ----------------------------
max_sharpe_idx = results_df['Sharpe'].idxmax()
min_vol_idx = results_df['Volatility'].idxmin()

max_sharpe_weights = all_weights[max_sharpe_idx]
min_vol_weights = all_weights[min_vol_idx]

print("Max Sharpe Portfolio Weights:\n", max_sharpe_weights)
print("\nMin Volatility Portfolio Weights:\n", min_vol_weights)

# ----------------------------
# Efficient Frontier Plot
# ----------------------------
plt.figure(figsize=(10,6))
plt.scatter(results_df['Volatility'], results_df['Return'], c=results_df['Sharpe'], cmap='viridis')
plt.xlabel('Volatility')
plt.ylabel('Return')
plt.title('Efficient Frontier')
plt.colorbar(label='Sharpe Ratio')
plt.show()
