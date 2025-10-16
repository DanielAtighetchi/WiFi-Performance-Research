import matplotlib.pyplot as plt
import numpy as np

from scripts.utils.colors import *


def calculate_barchart(frequency, paths, dfs, colors, unit, factor, quantiles, hatch, title, type, ylim_top = None, xlabel=None):
    plt.figure(figsize=(12, 8))
    plt.rcParams['hatch.linewidth'] = .5
    
    x = 0
    for path in paths:       
        bars = []
        delays = dfs[path]['delay'] * factor
        min = np.min(delays)
        mean = np.mean(delays)
        median = np.median(delays)
        for quantile in quantiles:
            bars.append(delays.quantile(quantile))
        for i in range(len(bars)):
            # bars
            color = change_lightness(colors[path], i/(len(bars) + 1) + 1/len(bars))
            hatchcolor = change_saturation(colors[path], 0.6)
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

    plt.xticks(ticks=[i for i in range(len(paths))], labels=[path for path in paths])

    # --- Custom legend for frequencies (linestyles) ---
    #legend_handles = [
    #    Patch(facecolor='white', edgecolor='black', hatch='' if frequency == '2.4GHz' else hatch, label=frequency)
    #]
    if ylim_top != None:
        plt.ylim(bottom=0, top = ylim_top)
    else:
        plt.ylim(bottom=0)
    plt.xlabel(type.capitalize() if xlabel == None else xlabel, fontsize=12, fontweight='bold')
    plt.ylabel(f'Latency ({unit})', fontsize=12, fontweight='bold')
    plt.grid(axis='y', alpha=0.6, linestyle='--')
    plt.gca().set_axisbelow(True)

    #plt.legend(handles=legend_handles, title="Frequency")
    #plt.title(title, size=16)

    plt.savefig(f'./plots/{type}/stacked_bar_{frequency}.pdf')
    print(f'Saved ./plots/{type}/stacked_bar_{frequency}.pdf')



def calculate_barchart_from_dfs(dfs, colors, unit, factor, quantiles, hatch, title, type, save_title_addon, ylim_top = None, xlabel=None):
    plt.figure(figsize=(12, 8))
    plt.rcParams['hatch.linewidth'] = .5
    
    x = 0
    for i in range(len(dfs.values())):
        df = list(dfs.values())[i]
        color = colors[i]       
        bars = []
        delays = df['delay'] * factor
        min = np.min(delays)
        mean = np.mean(delays)
        median = np.median(delays)
        for quantile in quantiles:
            bars.append(delays.quantile(quantile))
        for i in range(len(bars)):
            # bars
            color_lightness = change_lightness(color, i/(len(bars) + 1) + 1/len(bars))
            hatchcolor = change_saturation(color, 0.6)
            hatchcolor = change_lightness(hatchcolor, i/(2*len(bars)))
            hatchcolor = 'black'
            if i == 0:
                plt.bar(x=x, height=bars[i] - min, bottom=min, color=color_lightness)
                #plt.bar(x=x, height=bars[i], color='none', hatch='' if frequency == '2.4GHz' else hatch, edgecolor=hatchcolor, linewidth=0, alpha=1)
            else:
                plt.bar(x=x, height=bars[i] - bars[i - 1], bottom=bars[i - 1], color=color_lightness)
                #plt.bar(x=x, height=bars[i] - bars[i - 1], bottom=bars[i - 1], color='none', hatch='' if frequency == '2.4GHz' else hatch, edgecolor=hatchcolor, linewidth=0, alpha=1)
                
            bottom_val = min if i == 0 else bars[i-1]
            top_val = bars[i]
            plt.text(x, (bottom_val + top_val) / 2, f'{quantiles[i]*100}%', ha='center', va='center', color='grey' if i < 2 else 'black', size=8)
            #plt.plot(x, mean, marker='o', color='red')
            #plt.plot(x, median, marker='x', color='white')
                
        x += 1

    plt.xticks(ticks=[i for i in range(len(dfs.keys()))], labels=[path for path in dfs.keys()])

    # --- Custom legend for frequencies (linestyles) ---
    #legend_handles = [
    #    Patch(facecolor='white', edgecolor='black', hatch='' if frequency == '2.4GHz' else hatch, label=frequency)
    #]

    if ylim_top != None:
        plt.ylim(bottom=0, top = ylim_top)
    else:
        plt.ylim(bottom=0)
    plt.xlabel(type.capitalize() if xlabel == None else xlabel, fontsize=12, fontweight='bold')
    plt.ylabel(f'Latency ({unit})', fontsize=12, fontweight='bold')
    plt.grid(axis='y', alpha=0.6, linestyle='--')
    plt.gca().set_axisbelow(True)

    #plt.legend(handles=legend_handles, title="Frequency")
    #plt.title(title, size=16)

    plt.savefig(f'./plots/{type}/stacked_bar_{save_title_addon}.pdf')
    print(f'Saved ./plots/{type}/stacked_bar_{save_title_addon}.pdf')