import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Base path for throughput data
base_path = r'C:\Users\maxin\Desktop\BF\wifi_performanz\data\throughput\bandwidth'

# WiFi technologies with their frequency bands and supported channel widths
wifi_configs = {
    'WiFi4': {
        '2.4GHz': ['20MHz', '40MHz']
    },
    'WiFi5': {
        '5GHz': ['20MHz', '40MHz', '80MHz']
    },
    'WiFi6': {
        '2.4GHz': ['20MHz', '40MHz'],
        '5GHz': ['20MHz', '40MHz', '80MHz']
    }
}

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


for wifi_type, frequency_bandwidths in wifi_configs.items():
    
    
    for frequency, bandwidths in frequency_bandwidths.items():
        config_key = f"{wifi_type}_{frequency}"
        
        frequency_data = {}
        
        for bandwidth in bandwidths:
            file_path = f"{base_path}\\{wifi_type}\\{frequency}\\{bandwidth}\\data.txt"
            
            df = read_throughput_txt(file_path)
            
            if not df.empty:
                df['wifi_type'] = wifi_type
                df['frequency'] = frequency
                df['bandwidth'] = bandwidth
                df['config'] = config_key
                frequency_data[bandwidth] = df
        
        if frequency_data:
            dfs[config_key] = frequency_data





summary_data = []

for config, bandwidths_data in dfs.items():
    for bandwidth, df in bandwidths_data.items():
        if not df.empty:
            bitrate = df['receiver_bitrate_mbps'].iloc[0]
            wifi_type = df['wifi_type'].iloc[0] 
            frequency = df['frequency'].iloc[0]
            
            bandwidth_numeric = int(bandwidth.replace('MHz', ''))
            
            summary_data.append({
                'config': config,
                'wifi_type': wifi_type,
                'frequency': frequency, 
                'bandwidth': bandwidth,
                'bandwidth_numeric': bandwidth_numeric,  
                'receiver_bitrate_mbps': bitrate
            })


summary_df = pd.DataFrame(summary_data)




def plot_throughput_bandwidth():
    all_bandwidths = sorted(summary_df['bandwidth_numeric'].unique())
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    bar_width = 0.2
    x_positions = np.arange(len(all_bandwidths))
    configs = ['WiFi4_2.4GHz', 'WiFi5_5GHz', 'WiFi6_2.4GHz', 'WiFi6_5GHz']
    
    for i, config in enumerate(configs):
        if config in summary_df['config'].values:
            config_data = summary_df[summary_df['config'] == config]
            values = []
            
            for bandwidth_num in all_bandwidths:
                matching_rows = config_data[config_data['bandwidth_numeric'] == bandwidth_num]
                if not matching_rows.empty:
                    values.append(matching_rows['receiver_bitrate_mbps'].iloc[0])
                else:
                    values.append(0)
            
            hatch_pattern = '///' if '5GHz' in config else None
            
            bars = ax.bar(x_positions + i * bar_width, values, 
                         width=bar_width, 
                         label=config, 
                         color=colors[config],
                         alpha=1.0,
                         edgecolor='black',
                         linewidth=1,
                         hatch=hatch_pattern)
            
            # Add value labels on top of bars
            for j, (bar, value) in enumerate(zip(bars, values)):
                if value > 0:
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                           f'{value:.0f}', ha='center', va='bottom', fontsize=10)
    
    ax.set_xlabel('Channel Width (MHz)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Receiver Bitrate (Mbit/s)', fontsize=12, fontweight='bold')
    
    ax.set_xticks(x_positions + bar_width * 1.5)
    ax.set_xticklabels([f'{bw}' for bw in all_bandwidths])
    
    ax.legend(loc='upper left', frameon=True, shadow=True)
    
    ax.grid(axis='y', alpha=0.6, linestyle='--')
    ax.set_axisbelow(True)
    
    max_value = summary_df['receiver_bitrate_mbps'].max()
    ax.set_ylim(bottom=0, top=max_value * 1.15)
    
    plt.tight_layout()
    plt.show()
    
    return fig, ax

fig, ax = plot_throughput_bandwidth()

try:
    fig.savefig("plots/throughput/throughput_vs_channel_width.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass
