import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Read CSV, skip header rows
df = pd.read_csv(r'C:\Users\jakers\Downloads\multiTimeline.csv', skiprows=2)
df.columns = ['Month', 'Interest']

# Handle "<1" values - replace with 0.5 for log scale
df['Interest'] = df['Interest'].replace('<1', 0.5).astype(float)

# Convert Month to datetime
df['Month'] = pd.to_datetime(df['Month'])

# Create the plot
plt.figure(figsize=(14, 6))
plt.plot(df['Month'], df['Interest'], color='#F7931A', linewidth=1.5)
plt.yscale('log')
plt.xlabel('Date')
plt.ylabel('Search Interest (log scale)')
plt.title('Bitcoin Google Trends Interest (US) - Log Scale')
plt.grid(True, alpha=0.3, which='both')
plt.tight_layout()

# Save and show
plt.savefig(r'C:\Users\jakers\Desktop\maths\bitcoin_trends_log.png', dpi=150)
plt.show()
print("Chart saved to bitcoin_trends_log.png")
