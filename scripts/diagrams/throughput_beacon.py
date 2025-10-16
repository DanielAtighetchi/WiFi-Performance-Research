import pandas as pd
import numpy as np

# Base path for throughput data
base_path = r'C:\Users\maxin\Desktop\BF\wifi_performanz\data\throughput\beacon'

# WiFi technologies with their frequency bands
wifi_configs = {
    'WiFi4': ['2.4GHz'],
    'WiFi5': ['5GHz'],
    'WiFi6': ['2.4GHz', '5GHz']
}

beacon_intervals = ['20ms', '100ms', '1000ms']

colors = {
    'WiFi4_2.4GHz': '#66c2a5',
    'WiFi5_5GHz': '#fc8d62',
    'WiFi6_2.4GHz': '#8da0cb',
    'WiFi6_5GHz': '#e78ac3'
}


def read_throughput_txt(file_path):
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        
        lines = content.split('\n')
        receiver_bitrate = None
        
        in_receiver_section = False
        for line in lines:
            if line.strip().startswith('Receiver'):
                in_receiver_section = True
                continue
            elif line.strip().startswith('Sender'):
                in_receiver_section = False
                continue
            
            if in_receiver_section and 'receiver' in line and 'Mbits/sec' in line:
                parts = line.split()
                for i, part in enumerate(parts):
                    if part == 'Mbits/sec' and i > 0:
                        try:
                            receiver_bitrate = float(parts[i-1])
                            break
                        except ValueError:
                            continue
                break
        
        if receiver_bitrate is not None:
            df = pd.DataFrame({
                'receiver_bitrate_mbps': [receiver_bitrate]
            })
            return df
        else:
            return pd.DataFrame()
            
    except (FileNotFoundError, Exception):
        return pd.DataFrame()

dfs = {}

for wifi_type, frequencies in wifi_configs.items():
    for frequency in frequencies:
        config_key = f"{wifi_type}_{frequency}"
        frequency_data = {}
        
        for beacon_interval in beacon_intervals:
            file_path = f"{base_path}\\{wifi_type}\\{frequency}\\{beacon_interval}\\data.txt"
            df = read_throughput_txt(file_path)
            
            if not df.empty:
                df['wifi_type'] = wifi_type
                df['frequency'] = frequency
                df['beacon_interval'] = beacon_interval
                df['config'] = config_key
                frequency_data[beacon_interval] = df
        
        if frequency_data:
            dfs[config_key] = frequency_data

summary_data = []

for config, intervals_data in dfs.items():
    for beacon_interval, df in intervals_data.items():
        if not df.empty:
            bitrate = df['receiver_bitrate_mbps'].iloc[0]
            wifi_type = df['wifi_type'].iloc[0] 
            frequency = df['frequency'].iloc[0]
            
            beacon_numeric = int(beacon_interval.replace('ms', ''))
            
            summary_data.append({
                'config': config,
                'wifi_type': wifi_type,
                'frequency': frequency, 
                'beacon_interval': beacon_interval,
                'beacon_numeric': beacon_numeric,
                'receiver_bitrate_mbps': bitrate
            })

summary_df = pd.DataFrame(summary_data)

import matplotlib.pyplot as plt

def plot_throughput_beacon():
    pivot_df = summary_df.pivot(index='beacon_numeric', columns='config', values='receiver_bitrate_mbps')
    pivot_df = pivot_df.sort_index()
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    bar_width = 0.2
    beacon_intervals_numeric = sorted(summary_df['beacon_numeric'].unique())
    x_positions = np.arange(len(beacon_intervals_numeric))
    
    configs = ['WiFi4_2.4GHz', 'WiFi5_5GHz', 'WiFi6_2.4GHz', 'WiFi6_5GHz']
    
    for i, config in enumerate(configs):
        if config in pivot_df.columns:
            values = [pivot_df.loc[interval, config] if interval in pivot_df.index and not pd.isna(pivot_df.loc[interval, config]) else 0 
                     for interval in beacon_intervals_numeric]
            
            hatch_pattern = '///' if '5GHz' in config else None
            
            bars = ax.bar(x_positions + i * bar_width, values, 
                         width=bar_width, 
                         label=config, 
                         color=colors[config],
                         alpha=1.0,
                         edgecolor='black',
                         linewidth=1,
                         hatch=hatch_pattern)
            for j, (bar, value) in enumerate(zip(bars, values)):
                if value > 0:
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                           f'{value:.0f}', ha='center', va='bottom', fontsize=10)
    
    ax.set_xlabel('Beacon Interval (ms)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Receiver Bitrate (Mbit/s)', fontsize=12, fontweight='bold')
    
    ax.set_xticks(x_positions + bar_width * 1.5)
    ax.set_xticklabels([f'{interval}' for interval in beacon_intervals_numeric])
    
    ax.legend(loc='upper right', frameon=True, shadow=True)
    
    ax.grid(axis='y', alpha=0.6, linestyle='--')
    ax.set_axisbelow(True)
    
    max_value = summary_df['receiver_bitrate_mbps'].max()
    ax.set_ylim(bottom=0, top=max_value * 1.25)
    plt.tight_layout()
    plt.show()
    
    return fig, ax

fig, ax = plot_throughput_beacon()

try:
    fig.savefig("plots/throughput/throughput_vs_beacon.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass
