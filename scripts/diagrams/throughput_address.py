import pandas as pd
import numpy as np

# Base path for throughput data
base_path = r'C:\Users\maxin\Desktop\BF\wifi_performanz\data\throughput\address'

# Address types
address_types = ['unicast', 'multicast', 'broadcast']

# WiFi 6 frequencies
frequencies = ['2.4GHz', '5GHz']

colors = {
    'WiFi6_2.4GHz': '#8da0cb',
    'WiFi6_5GHz': '#e78ac3'
}

address_colors = {
    'unicast': '#8da0cb',
    'multicast': '#fc8d62',
    'broadcast': '#66c2a5'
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

def read_receiver_intervals(file_path):
    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        interval_bitrates = []
        start_index = -1
        
        # Find the line with "0.00-1.00" to start reading from
        for i, line in enumerate(lines):
            if '0.00-1.00' in line and 'Mbits/sec' in line:
                start_index = i
                break
        
        if start_index == -1:
            return pd.DataFrame()
        
        for i in range(start_index, len(lines)):
            line = lines[i]
            if 'Mbits/sec' in line and 'receiver' not in line:
                parts = line.split()
                for j, part in enumerate(parts):
                    if part == 'Mbits/sec' and j > 0:
                        try:
                            bitrate = float(parts[j-1])
                            interval_bitrates.append(bitrate)
                            break
                        except ValueError:
                            continue
                
                if len(interval_bitrates) >= 60:
                    break
        
        if interval_bitrates:
            df = pd.DataFrame({
                'interval_second': range(len(interval_bitrates)),
                'interval_bitrate_mbps': interval_bitrates
            })
            return df
        else:
            return pd.DataFrame()
            
    except (FileNotFoundError, Exception):
        return pd.DataFrame()

def read_multicast_broadcast_throughput_txt(file_path):
    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        receiver_bitrate = None
        
        for line in lines:
            if 'Average rate:' in line and 'Mbps' in line:
                parts = line.split()
                for i, part in enumerate(parts):
                    if part == 'Mbps' and i > 0:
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

def read_multicast_broadcast_receiver_intervals(file_path):
    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        interval_bitrates = []
        
        for line in lines:
            if 'sec] Current rate:' in line and 'Mbps' in line:
                try:
                    rate_part = line.split('Current rate: ')[1]
                    bitrate_str = rate_part.split(' Mbps')[0]
                    bitrate = float(bitrate_str)
                    interval_bitrates.append(bitrate)
                except (IndexError, ValueError):
                    continue
                
                if len(interval_bitrates) >= 60:
                    break
        
        if interval_bitrates:
            df = pd.DataFrame({
                'interval_second': range(len(interval_bitrates)),
                'interval_bitrate_mbps': interval_bitrates
            })
            return df
        else:
            return pd.DataFrame()
            
    except (FileNotFoundError, Exception):
        return pd.DataFrame()

dfs = {}

for address_type in address_types:
    for frequency in frequencies:
        config_key = f"{address_type}_{frequency}"
        if address_type == 'unicast':
            file_path = f"{base_path}\\{address_type}\\WiFi6\\{frequency}\\2m\\data.txt"
        else:
            file_path = f"{base_path}\\{address_type}\\WiFi6\\{frequency}\\data.txt"
        
        if address_type in ['multicast', 'broadcast']:
            df = read_multicast_broadcast_throughput_txt(file_path)
        else:
            df = read_throughput_txt(file_path)
        
        if address_type in ['multicast', 'broadcast']:
            receiver_df = read_multicast_broadcast_receiver_intervals(file_path)
        else:
            receiver_file_path = f"{base_path}\\{address_type}\\WiFi6\\{frequency}\\2m\\receiver.txt"
            receiver_df = read_receiver_intervals(receiver_file_path)
        
        if not df.empty:
            df['address_type'] = address_type
            df['frequency'] = frequency
            df['wifi_config'] = f"WiFi6_{frequency}"
            df['config'] = config_key
            
            if not receiver_df.empty:
                df['interval_data'] = [receiver_df.to_dict('records')]
                df['num_intervals'] = len(receiver_df)
            else:
                df['interval_data'] = [None]
                df['num_intervals'] = 0
            
            dfs[config_key] = df

summary_data = []

for config, df in dfs.items():
    if not df.empty:
        bitrate = df['receiver_bitrate_mbps'].iloc[0]
        address_type = df['address_type'].iloc[0]
        frequency = df['frequency'].iloc[0]
        wifi_config = df['wifi_config'].iloc[0]
        
        summary_data.append({
            'config': config,
            'address_type': address_type,
            'frequency': frequency,
            'wifi_config': wifi_config,
            'receiver_bitrate_mbps': bitrate
        })

summary_df = pd.DataFrame(summary_data)

def get_interval_data(config):
    if config in dfs:
        df = dfs[config]
        interval_data = df['interval_data'].iloc[0]
        if interval_data:
            return pd.DataFrame(interval_data)
    return None

import matplotlib.pyplot as plt

def plot_interval_data_subplots():
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    
    for idx, frequency in enumerate(frequencies):
        ax = axes[idx]
        
        for address_type in address_types:
            config_key = f"{address_type}_{frequency}"
            intervals = get_interval_data(config_key)
            if intervals is not None:
                ax.plot(intervals['interval_second'], 
                       intervals['interval_bitrate_mbps'],
                       label=address_type.capitalize(), 
                       color=address_colors[address_type],
                       linewidth=1.5,
                       alpha=0.8)
        
        # ax.set_title(f'WiFi 6 {frequency} Networks', fontsize=12, fontweight='bold')
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Bitrate (Mbits/sec)')
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        
        y_min, y_max = ax.get_ylim()
        ax.set_ylim(y_min, y_max * 1.2)
    
    plt.tight_layout()
    plt.show()
    return fig

def plot_interval_data_by_address():
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    for idx, address_type in enumerate(address_types):
        ax = axes[idx]
        
        for frequency in frequencies:
            config_key = f"{address_type}_{frequency}"
            intervals = get_interval_data(config_key)
            if intervals is not None:
                wifi_config = f"WiFi6_{frequency}"
                ax.plot(intervals['interval_second'], 
                       intervals['interval_bitrate_mbps'],
                       label=f"WiFi 6 {frequency}", 
                       color=colors[wifi_config],
                       linewidth=1.5,
                       alpha=0.8)
        
        # ax.set_title(f'{address_type.capitalize()} Addressing', fontsize=12, fontweight='bold')
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Bitrate (Mbits/sec)')
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        
        y_min, y_max = ax.get_ylim()
        ax.set_ylim(y_min, y_max * 1.2)
    
    plt.tight_layout()
    plt.show()
    return fig

def plot_throughput_address():
    pivot_df = summary_df.pivot(index='address_type', columns='wifi_config', values='receiver_bitrate_mbps')
    
    pivot_df = summary_df.pivot(index='address_type', columns='wifi_config', values='receiver_bitrate_mbps')
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    bar_width = 0.2
    address_types_list = ['unicast', 'multicast', 'broadcast']
    x_positions = np.arange(len(address_types_list))
    
    wifi_configs_list = ['WiFi6_2.4GHz', 'WiFi6_5GHz']
    legend_labels = {
        'WiFi6_2.4GHz': 'WiFi6_2.4GHz',
        'WiFi6_5GHz': 'WiFi6_5GHz'
    }
    for i, wifi_config in enumerate(wifi_configs_list):
        if wifi_config in pivot_df.columns:
            values = [pivot_df.loc[address_type, wifi_config] if address_type in pivot_df.index and not pd.isna(pivot_df.loc[address_type, wifi_config]) else 0 
                     for address_type in address_types_list]
            
            hatch_pattern = '///' if '5GHz' in wifi_config else None
            
            bars = ax.bar(x_positions + i * bar_width, values, 
                         width=bar_width, 
                         label=legend_labels[wifi_config], 
                         color=colors[wifi_config],
                         alpha=1.0,
                         edgecolor='black',
                         linewidth=1,
                         hatch=hatch_pattern)
            
            for j, (bar, value) in enumerate(zip(bars, values)):
                if value > 0:
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                           f'{value:.0f}', ha='center', va='bottom', fontsize=10)
    
    ax.set_xlabel('Addressing Mode', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Receiver Bitrate (Mbit/s)', fontsize=12, fontweight='bold')
    
    ax.set_xticks(x_positions + bar_width / 2)
    ax.set_xticklabels([addr for addr in address_types_list])
    ax.legend(loc='upper right', frameon=True, shadow=True)
    
    ax.grid(axis='y', alpha=0.6, linestyle='--')
    ax.set_axisbelow(True)
    
    max_value = summary_df['receiver_bitrate_mbps'].max()
    ax.set_ylim(bottom=0, top=max_value * 1.10)
    
    plt.tight_layout()
    plt.show()
    
    return fig, ax

fig_intervals_freq = plot_interval_data_subplots()
fig_intervals_address = plot_interval_data_by_address()
fig, ax = plot_throughput_address()

try:
    fig.savefig("plots/throughput/throughput_wifi_address.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass

try:
    fig_intervals_freq.savefig("plots/throughput/wifi_address_intervals_freq.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass

try:
    fig_intervals_address.savefig("plots/throughput/wifi_address_intervals_address.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass
