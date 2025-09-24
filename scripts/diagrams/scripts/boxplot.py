import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd

positions = [2, 4, 6, 8]

def calculate_boxplot(frequencies, paths, dfs, colors, linestyles, unit, factor, max):

    # Boxplot
    fig, axs = plt.subplots(2, 2, figsize=(15, 9))
    for p_i, path in enumerate(paths, 1):
        for f_i, frequency in enumerate(frequencies):
            axs[0][0].boxplot(dfs[frequency][path]['delay'] * factor, whis=[0, 100], positions=[2*p_i + 0.8 * f_i - 0.4], showcaps=True, boxprops=dict(visible=False), medianprops=dict(visible=False), whiskerprops=dict(color='black', linestyle=linestyles[frequency]), showfliers=False)
    axs[0][0].set_xticks(positions)
    axs[0][0].set_xticklabels([path for path in paths])
    axs[0][0].set_xlabel(f'Distance')
    axs[0][0].set_ylabel(f'Delay {unit}')
    axs[0][0].set_title("0-100% Quantile")

    # --- Custom legend for frequencies (linestyles) ---
    freq_handles = [
        Line2D([0], [0], color="black", linestyle=ls, lw=1.5) for ls in linestyles.values()
    ]
    freq_labels = list(linestyles.keys())
    axs[0][0].legend(freq_handles, freq_labels, title="Frequency", loc="best")



    # Boxplot 2
    for p_i, path in enumerate(paths, 1):
        for f_i, frequency in enumerate(frequencies):
            axs[0][1].boxplot(dfs[frequency][path]['delay'] * factor, whis=[1, 99], positions=[2*p_i + 0.8 * f_i - 0.4], showcaps=True, boxprops=dict(visible=False), medianprops=dict(visible=False), whiskerprops=dict(color='black', linestyle=linestyles[frequency]), showfliers=False)
    axs[0][1].set_xticks(positions)
    axs[0][1].set_xticklabels([path for path in paths])
    axs[0][1].set_xlabel(f'Distance')
    axs[0][1].set_ylabel(f'Delay {unit}')
    axs[0][1].set_title("1-99% Quantile")

    # --- Custom legend for frequencies (linestyles) ---
    freq_handles = [
        Line2D([0], [0], color="black", linestyle=ls, lw=1.5) for ls in linestyles.values()
    ]
    freq_labels = list(linestyles.keys())
    axs[0][1].legend(freq_handles, freq_labels, title="Frequency", loc="best")


    #bplot = axs[0][1].boxplot([dfs[path]['delay'] * factor for path in paths], whis=[1, 99], showcaps=True, boxprops=dict(visible=True), medianprops=dict(visible=True, color='black', linestyle='--'), whiskerprops=dict(color='black'), showfliers=False, patch_artist=True)
    ##axs[0][1].set_xticks([1, 2, 3])
    ##axs[0][1].set_xticklabels(paths)
    #axs[0][1].set_xlabel(f'Distance')
    #axs[0][1].set_ylabel(f'Delay {unit}')
    #axs[0][1].set_title("1-99% Quantile")
#
    #for patch, color in zip(bplot['boxes'], colors.values()):
    #    patch.set_facecolor(color)
    #    patch.set_alpha(0.6)
#

    # Boxplot 3
    for p_i, path in enumerate(paths, 1):
        for f_i, frequency in enumerate(frequencies):
            bp = axs[1][0].boxplot(dfs[frequency][path]['delay'] * factor, whis=[10, 90], positions=[2*p_i + 0.8 * f_i - 0.4], showcaps=True, boxprops=dict(visible=True), medianprops=dict(visible=True, color='black', linestyle='--'), whiskerprops=dict(color='black', linestyle=linestyles[frequency]), showfliers=False, patch_artist=True)
            box = bp['boxes'][0]
            box.set_facecolor(colors[path])
            box.set_alpha(0.6)
            if f_i % 2 == 0:
                box.set_hatch('///')
            box.set_edgecolor('black')
            box.set_linewidth(0)
    axs[1][0].set_xticks(positions)
    axs[1][0].set_xticklabels([path for path in paths])
    axs[1][0].set_xlabel(f'Distance')
    axs[1][0].set_ylabel(f'Delay {unit}')
    axs[1][0].set_title("10-90% Quantile")

    # --- Custom legend for frequencies (linestyles) ---
    legend_handles = [
        Patch(facecolor='white', edgecolor='black', hatch=h, label=freq)
        for h, freq in zip(['///', ''], frequencies)
    ]

    axs[1][0].legend(handles=legend_handles, title="Frequency")
    #bplot = axs[1][0].boxplot([dfs[path]['delay'] * factor for path in paths], whis=[5, 95], showcaps=True, boxprops=dict(visible=True), medianprops=dict(visible=True, color='black', linestyle='--'), whiskerprops=dict(color='black'), showfliers=False, patch_artist=True)
    ##axs[1][0].set_xticks([1, 2, 3])
    ##axs[1][0].set_xticklabels(paths)
    #axs[1][0].set_xlabel(f'Distance')
    #axs[1][0].set_ylabel(f'Delay {unit}')
    #axs[1][0].set_title("5-95% Quantile")
#
    #for patch, color in zip(bplot['boxes'], colors.values()):
    #    patch.set_facecolor(color)
    #    patch.set_alpha(0.6)
#
    #bplot = axs[1][1].boxplot([dfs[path]['delay'] * factor for path in paths], whis=[10, 90], showcaps=True, boxprops=dict(visible=True), medianprops=dict(visible=True, color='black', linestyle='--'), whiskerprops=dict(color='black'), showfliers=False, patch_artist=True)
    ##axs[1][1].set_xticks([1, 2, 3])
    ##axs[1][1].set_xticklabels(paths)
    #axs[1][1].set_xlabel(f'Distance')
    #axs[1][1].set_ylabel(f'Delay {unit}')
    #axs[1][1].set_title("10-90% Quantile")
#
    #for patch, color in zip(bplot['boxes'], colors.values()):
    #    patch.set_facecolor(color)
    #    patch.set_alpha(0.6)

    # Boxplot 4
    for p_i, path in enumerate(paths, 1):
        for f_i, frequency in enumerate(frequencies):
            bp = axs[1][1].boxplot(dfs[frequency][path]['delay'] * factor, whis=[20, 80], positions=[2*p_i + 0.8 * f_i - 0.4], showcaps=True, boxprops=dict(visible=True), medianprops=dict(visible=True, color='black', linestyle='--'), whiskerprops=dict(color='black', linestyle=linestyles[frequency]), showfliers=False, patch_artist=True)
            box = bp['boxes'][0]
            box.set_facecolor(colors[path])
            box.set_alpha(0.6)
            if f_i % 2 == 0:
                box.set_hatch('///')
            box.set_edgecolor('black')
            box.set_linewidth(0)
    axs[1][1].set_xticks(positions)
    axs[1][1].set_xticklabels([path for path in paths])
    axs[1][1].set_xlabel(f'Distance')
    axs[1][1].set_ylabel(f'Delay {unit}')
    axs[1][1].set_title("20-80% Quantile")

    # --- Custom legend for frequencies (linestyles) ---
    #freq_handles = [
    #    Line2D([0], [0], color="black", linestyle=ls, lw=1.5) for ls in linestyles.values()
    #]
    #freq_labels = list(linestyles.keys())
    #axs[1][1].legend(freq_handles, freq_labels, title="Frequency", loc="best")

    legend_handles = [
        Patch(facecolor='white', edgecolor='black', hatch=h, label=freq)
        for h, freq in zip(['///', ''], frequencies)
    ]

    axs[1][1].legend(handles=legend_handles, title="Frequency")

    fig.suptitle('Effect of Distance on Latency in 2.4GHz and 5GHz Wi-Fi Networks', size=16)
    fig.tight_layout()
    fig.savefig('plots/boxplot.pdf')




