import matplotlib.pyplot as plt
import numpy as np

from scripts.utils.colors import *


def calculate_barchart_address(dfs, colors, unit, factor, quantiles, hatch, title, type, xlabel = None):
    plt.figure(figsize=(12, 8))
    plt.rcParams['hatch.linewidth'] = .5
    
    x = 0
    for key, df in dfs.items():      
        bars = []
        delays = df['delay'] * factor
        min = np.min(delays)
        mean = np.mean(delays)
        median = np.median(delays)
        for quantile in quantiles:
            bars.append(delays.quantile(quantile))
        for i in range(len(bars)):
            # bars
            color = change_lightness(colors[key], i/(len(bars) + 1) + 1/len(bars))
            hatchcolor = change_saturation(colors[key], 0.6)
            hatchcolor = change_lightness(hatchcolor, i/(2*len(bars)))
            hatchcolor = 'black'
            if i == 0:
                plt.bar(x=x, height=bars[i] - min, bottom=min, color=color)
                #plt.bar(x=x, height=bars[i], color='none', hatch='' if frequency == '2.4GHz' else hatch, edgecolor=hatchcolor, linewidth=0, alpha=1)
            else:
                plt.bar(x=x, height=bars[i] - bars[i - 1], bottom=bars[i - 1], color=color)
                #plt.bar(x=x, height=bars[i] - bars[i - 1], bottom=bars[i - 1], color='none', hatch='' if frequency == '2.4GHz' else hatch, edgecolor=hatchcolor, linewidth=0, alpha=1)
                
            bottom_val = min if i == 0 else bars[i-1]
            top_val = bars[i]
            plt.text(x, (bottom_val + top_val) / 2, f'{quantiles[i]*100}%', ha='center', va='center', color='grey' if i < 2 else 'black', size=8)
            #plt.plot(x, mean, marker='o', color='red')
            #plt.plot(x, median, marker='x', color='white')
                
        x += 1

    plt.xticks(ticks=[i for i in range(len(dfs.keys()))], labels=[df for df in dfs.keys()])

    # --- Custom legend for frequencies (linestyles) ---
    #legend_handles = [
    #    Patch(facecolor='white', edgecolor='black', hatch='' if frequency == '2.4GHz' else hatch, label=frequency)
    #]

    plt.xlabel(type.capitalize() if xlabel == None else xlabel, fontsize=12, fontweight='bold')
    plt.ylabel(f'Latency ({unit})', fontsize=12, fontweight='bold')
    plt.ylim(bottom=0)
    plt.grid(axis='y', alpha=0.6, linestyle='--')
    plt.gca().set_axisbelow(True)
    #plt.legend(handles=legend_handles, title="Frequency")
    #plt.title(title, size=16)

    plt.savefig(f'./plots/{type}/stacked_bar.pdf')
    print(f'Saved ./plots/{type}/stacked_bar.pdf')

