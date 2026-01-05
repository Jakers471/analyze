import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import mplcursors

# Read the CSV
df = pd.read_csv(r'C:\Users\jakers\Downloads\trades_export (34).csv')

# Parse exit times and sort by exit time
df['ExitedAt'] = pd.to_datetime(df['ExitedAt'].str.replace(r' -\d{2}:\d{2}$', '', regex=True))
df = df.sort_values('ExitedAt').reset_index(drop=True)

# Calculate cumulative PnL
df['CumulativePnL'] = df['PnL'].cumsum()

# Calculate running max and drawdown
df['RunningMax'] = df['CumulativePnL'].cummax()
df['Drawdown'] = df['CumulativePnL'] - df['RunningMax']

# Stats
total_trades = len(df)
winners = len(df[df['PnL'] > 0])
losers = len(df[df['PnL'] < 0])
breakeven = len(df[df['PnL'] == 0])
win_rate = winners / total_trades * 100
total_pnl = df['PnL'].sum()
max_dd = df['Drawdown'].min()
best_trade = df['PnL'].max()
worst_trade = df['PnL'].min()
avg_winner = df[df['PnL'] > 0]['PnL'].mean() if winners > 0 else 0
avg_loser = df[df['PnL'] < 0]['PnL'].mean() if losers > 0 else 0

# Create figure with subplots
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10), height_ratios=[3, 1], sharex=True)
fig.patch.set_facecolor('#1a1a2e')
ax1.set_facecolor('#16213e')
ax2.set_facecolor('#16213e')

# Trade numbers for x-axis
trade_nums = np.arange(1, len(df) + 1)

# Plot equity curve
ax1.fill_between(trade_nums, 0, df['CumulativePnL'],
                  where=(df['CumulativePnL'] >= 0), color='#00d26a', alpha=0.3)
ax1.fill_between(trade_nums, 0, df['CumulativePnL'],
                  where=(df['CumulativePnL'] < 0), color='#ff6b6b', alpha=0.3)
ax1.plot(trade_nums, df['CumulativePnL'], color='#4cc9f0', linewidth=2, label='Equity Curve')

# Plot individual trade markers - store scatter objects for hover
win_mask = df['PnL'] > 0
lose_mask = df['PnL'] < 0
be_mask = df['PnL'] == 0

scatter_win = ax1.scatter(trade_nums[win_mask], df.loc[win_mask, 'CumulativePnL'],
            color='#00d26a', s=30, zorder=5, alpha=0.8, label=f'Winners ({winners})')
scatter_lose = ax1.scatter(trade_nums[lose_mask], df.loc[lose_mask, 'CumulativePnL'],
            color='#ff6b6b', s=30, zorder=5, alpha=0.8, label=f'Losers ({losers})')
scatter_be = ax1.scatter(trade_nums[be_mask], df.loc[be_mask, 'CumulativePnL'],
            color='#ffd93d', s=30, zorder=5, alpha=0.8, label=f'Breakeven ({breakeven})')

# Mark high watermark
hwm_idx = df['CumulativePnL'].idxmax()
ax1.scatter(hwm_idx + 1, df.loc[hwm_idx, 'CumulativePnL'],
            color='#f72585', s=150, marker='*', zorder=6, label='Peak')

# Plot running max (high watermark line)
ax1.plot(trade_nums, df['RunningMax'], color='#7209b7', linewidth=1,
         linestyle='--', alpha=0.7, label='High Water Mark')

# Formatting for main chart
ax1.axhline(y=0, color='white', linewidth=0.5, alpha=0.5)
ax1.set_ylabel('Cumulative P&L ($)', fontsize=12, color='white')
ax1.set_title('Trade-by-Trade Equity Curve', fontsize=16, fontweight='bold', color='white', pad=20)
ax1.legend(loc='upper left', facecolor='#16213e', edgecolor='#4cc9f0', labelcolor='white')
ax1.tick_params(colors='white')
ax1.grid(True, alpha=0.2, color='white')

# Add stats text box - positioned outside chart
stats_text = (
    f"Total Trades: {total_trades}\n"
    f"Win Rate: {win_rate:.1f}%\n"
    f"Total P&L: ${total_pnl:,.2f}\n"
    f"Max Drawdown: ${max_dd:,.2f}\n"
    f"Best Trade: ${best_trade:,.2f}\n"
    f"Worst Trade: ${worst_trade:,.2f}\n"
    f"Avg Winner: ${avg_winner:,.2f}\n"
    f"Avg Loser: ${avg_loser:,.2f}"
)
props = dict(boxstyle='round', facecolor='#0f3460', edgecolor='#4cc9f0', alpha=0.9)
fig.text(0.88, 0.75, stats_text, fontsize=10, verticalalignment='top',
         horizontalalignment='left', bbox=props, color='white', family='monospace')

# Plot drawdown
ax2.fill_between(trade_nums, 0, df['Drawdown'], color='#ff6b6b', alpha=0.5)
ax2.plot(trade_nums, df['Drawdown'], color='#ff6b6b', linewidth=1.5)
ax2.set_xlabel('Trade Number', fontsize=12, color='white')
ax2.set_ylabel('Drawdown ($)', fontsize=12, color='white')
ax2.tick_params(colors='white')
ax2.grid(True, alpha=0.2, color='white')
ax2.axhline(y=0, color='white', linewidth=0.5, alpha=0.5)

# Mark max drawdown point
max_dd_idx = df['Drawdown'].idxmin()
ax2.scatter(max_dd_idx + 1, max_dd, color='#f72585', s=100, marker='v', zorder=5)
ax2.annotate(f'Max DD: ${max_dd:,.0f}', (max_dd_idx + 1, max_dd),
             xytext=(10, -20), textcoords='offset points',
             color='white', fontsize=9,
             arrowprops=dict(arrowstyle='->', color='#f72585'))

# Add date annotations for sessions
session_breaks = []
prev_date = None
for i, row in df.iterrows():
    trade_date = row['ExitedAt'].date()
    if prev_date is not None and trade_date != prev_date:
        session_breaks.append((i, trade_date))
    prev_date = trade_date

for idx, date in session_breaks:
    ax1.axvline(x=idx + 1, color='#e94560', linewidth=1, linestyle=':', alpha=0.5)
    ax2.axvline(x=idx + 1, color='#e94560', linewidth=1, linestyle=':', alpha=0.5)

plt.subplots_adjust(left=0.06, right=0.85, top=0.92, bottom=0.08, hspace=0.1)

# Add click functionality - one tooltip at a time, click to toggle
all_scatters = [scatter_win, scatter_lose, scatter_be]
all_masks = [win_mask, lose_mask, be_mask]

cursor = mplcursors.cursor(all_scatters, hover=False, multiple=False)

@cursor.connect("add")
def on_add(sel):
    # Figure out which scatter and get the right index
    scatter_idx = all_scatters.index(sel.artist)
    mask = all_masks[scatter_idx]
    indices = df.index[mask].tolist()
    idx = indices[sel.index]
    row = df.loc[idx]
    trade_num = idx + 1

    sel.annotation.set(
        text=f"Trade #{trade_num}\n"
             f"{row['ContractName']}\n"
             f"P&L: ${row['PnL']:,.2f}\n"
             f"Type: {row['Type']}\n"
             f"Size: {row['Size']}\n"
             f"Cum P&L: ${row['CumulativePnL']:,.2f}",
        fontsize=9
    )
    sel.annotation.get_bbox_patch().set(facecolor='#0f3460', edgecolor='#4cc9f0', alpha=0.95)
    sel.annotation.set_color('white')

plt.savefig(r'C:\Users\jakers\Desktop\maths\equity_curve.png', dpi=150, facecolor='#1a1a2e', edgecolor='none')
print("Chart saved. Opening interactive view...")
plt.show()
