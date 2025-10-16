import matplotlib.pyplot as plt
import numpy as np

from scripts.utils.colors import *

colors = [ 
    '#66c2a5',
    '#fc8d62', 
    '#8da0cb',
    '#e78ac3',
    '#a6d854',
    '#ffd92f',
    '#e5c494',
    '#b3b3b3',
    '#a1d9ff',
    '#c994c7' 
]



def plot_retransmissions(frequency, paths, dfs, unit, factor, title, type, size):

    for path in paths:
        plt.figure(figsize=(12, 8))
        df_path = dfs[path]

        df = [0] * size
        df_length = [0] * size
        length = 0

        for i in range(1,size + 1):
            df_pc = df_path[df_path['packet_count'] == i]['delay'] * factor

            min = df_pc.min()
            max = df_pc.max()

            df[i - 1] = {'min' : min, 'max' : max}

            length += len(df_pc)
            df_length[i-1] = len(df_pc)

        if (length != len(df_path)):
            print(f'len: {length}, len_sorted: {len(df_path)}')
            print('\n\nERROR: LENGHT DOES NOT MATCH!!!\n\n')
            break
        
        xticks = []
        xlabels = []

        for i in range(0, size):
            if length == 0:
                break
            if (df[i]['min'] == df[i]['max']):
                plt.bar(x=i, height=0.01, bottom=df[i]['min'], color = colors[i])
                plt.text(x=i, y=(df[i]['min'] + 0.005), s=f"{(df_length[i]/length):.3%}", ha='center', va='center', color='black', size=8)
                xticks.append(i)
                xlabels.append(i+1)
            else:
                plt.bar(x=i, height=df[i]['max'] - df[i]['min'], bottom=df[i]['min'], color=colors[i])
                plt.text(x=i, y=(df[i]['min'] + ((df[i]['max'] - df[i]['min']) / 2)), s=f"{(df_length[i]/length):.3%}", ha='center', va='center', color='black', size=8)
                xticks.append(i)
                xlabels.append(i+1)                

        plt.ylim(bottom=0)
        plt.xticks(xticks, xlabels)
        #plt.title(f'{title} [Transmission count for {path}]')
        plt.xlabel('Number of Transmissions', fontsize=12, fontweight='bold')
        plt.ylabel(f'Latency ({unit})', fontsize=12, fontweight='bold')

        plt.grid(axis='y', alpha=0.6, linestyle='--')
        plt.gca().set_axisbelow(True)
        
        plt.savefig(f'./plots/{type}/retransmissions_{frequency}_{path}.pdf')
        print(f'Saved ./plots/{type}/retransmissions_{frequency}_{path}.pdf')

def plot_retransmissions_from_dfs(dfs, unit, factor, title, type, size, title_addon):
    for j in range(len(dfs.values())):
        plt.figure(figsize=(12, 8))
        df_path = list(dfs.values())[j]

        df = [0] * size
        df_length = [0] * size
        length = 0

        for i in range(1,size + 1):
            df_pc = df_path[df_path['packet_count'] == i]['delay'] * factor

            min = df_pc.min()
            max = df_pc.max()

            df[i - 1] = {'min' : min, 'max' : max}

            length += len(df_pc)
            df_length[i-1] = len(df_pc)

        if (length != len(df_path)):
            print(f'len: {length}, len_sorted: {len(df_path)}')
            print('\n\nERROR: LENGHT DOES NOT MATCH!!!\n\n')
            break
        
        xticks = []
        xlabels = []

        for i in range(0, size):
            if length == 0:
                break
            if (df[i]['min'] == df[i]['max']):
                plt.bar(x=i, height=0.01, bottom=df[i]['min'], color=colors[i])
                plt.text(x=i, y=(df[i]['min'] + 0.005), s=f"{(df_length[i]/length):.3%}", ha='center', va='center', color='black', size=8)
                xticks.append(i)
                xlabels.append(i+1)
            else:
                plt.bar(x=i, height=df[i]['max'] - df[i]['min'], bottom=df[i]['min'], color=colors[i])
                plt.text(x=i, y=(df[i]['min'] + ((df[i]['max'] - df[i]['min']) / 2)), s=f"{(df_length[i]/length):.3%}", ha='center', va='center', color='black', size=8)
                xticks.append(i)
                xlabels.append(i+1)                

        plt.ylim(bottom=0)
        plt.xticks(xticks, xlabels)
        #plt.title(f'{title} [Transmission count for {list(dfs.keys())[j]}]')
        plt.xlabel('Number of Transmissions', fontsize=12, fontweight='bold')
        plt.ylabel(f'Latency ({unit})', fontsize=12, fontweight='bold')

        plt.grid(axis='y', alpha=0.6, linestyle='--')
        plt.gca().set_axisbelow(True)

        plt.savefig(f'./plots/{type}/retransmissions_{list(dfs.keys())[j]}_{title_addon}.pdf')
        print(f'Saved ./plots/{type}/retransmissions_{list(dfs.keys())[j]}_{title_addon}.pdf')

