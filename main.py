import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

class BacktestingEngine:
    def __init__(self, data, initial_capital=100000):
        self.data = data
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.holdings = 0
        self.trades = []

    def moving_average_strategy(self, short_window, long_window):
        """
        A simple moving average crossover strategy.
        """
        short_ma = self.data['Close'].rolling(window=short_window).mean()
        long_ma = self.data['Close'].rolling(window=long_window).mean()

        for i in range(long_window, len(self.data)):
            if short_ma[i] > long_ma[i] and short_ma[i-1] <= long_ma[i-1] and self.capital > 0:
                # Buy signal
                shares_to_buy = self.capital // self.data['Close'][i]
                self.holdings += shares_to_buy
                self.capital -= shares_to_buy * self.data['Close'][i]
                self.trades.append({'date': self.data.index[i], 'action': 'buy', 'price': self.data['Close'][i], 'shares': shares_to_buy})

            elif short_ma[i] < long_ma[i] and short_ma[i-1] >= long_ma[i-1] and self.holdings > 0:
                # Sell signal
                self.capital += self.holdings * self.data['Close'][i]
                self.trades.append({'date': self.data.index[i], 'action': 'sell', 'price': self.data['Close'][i], 'shares': self.holdings})
                self.holdings = 0

        # Sell all holdings at the end of the backtest
        if self.holdings > 0:
            self.capital += self.holdings * self.data['Close'][len(self.data)-1]
            self.trades.append({'date': self.data.index[len(self.data)-1], 'action': 'sell', 'price': self.data['Close'][len(self.data)-1], 'shares': self.holdings})
            self.holdings = 0

    def calculate_performance(self):
        """
        Calculates the final portfolio value and plots the trades.
        """
        final_portfolio_value = self.capital + self.holdings * self.data['Close'][len(self.data)-1]
        print(f"Initial Capital: ${self.initial_capital}")
        print(f"Final Portfolio Value: ${final_portfolio_value}")
        profit = final_portfolio_value - self.initial_capital
        print(f"Profit: ${profit}")

        # Plotting trades
        buy_trades = [trade for trade in self.trades if trade['action'] == 'buy']
        sell_trades = [trade for trade in self.trades if trade['action'] == 'sell']

        plt.figure(figsize=(12, 6))
        plt.plot(self.data['Close'], label='Stock Price')
        plt.scatter([trade['date'] for trade in buy_trades], [trade['price'] for trade in buy_trades], marker='^', color='green', label='Buy Signal')
        plt.scatter([trade['date'] for trade in sell_trades], [trade['price'] for trade in sell_trades], marker='v', color='red', label='Sell Signal')
        plt.title('Moving Average Crossover Strategy Backtest')
        plt.xlabel('Date')
        plt.ylabel('Price')
        plt.legend()
        plt.grid(True)
        plt.show()

# Generate synthetic data
dates = pd.date_range('2023-01-01', periods=200, freq='B')
prices = np.cumsum(np.random.normal(0.1, 2, len(dates))) + 100
data = pd.DataFrame({'Close': prices}, index=dates)

# Run the backtest
engine = BacktestingEngine(data.copy())
engine.moving_average_strategy(short_window=20, long_window=50)
engine.calculate_performance()