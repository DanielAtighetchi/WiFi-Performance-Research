import pandas as pd
import numpy as np

base_path = r'C:\Users\maxin\Desktop\BF\wifi_performanz\data\throughput\security'

USE_DATASET_2 = True

security_modes = ['Open', 'WPA2', 'WPA3']

wifi_configs = {
    'WiFi4': ['2.4GHz'],
    'WiFi5': ['5GHz'],
    'WiFi6': ['2.4GHz', '5GHz']
}

colors = {
    'WiFi4_2.4GHz': '#66c2a5',
    'WiFi5_5GHz': '#fc8d62',
    'WiFi6_2.4GHz': '#8da0cb',
    'WiFi6_5GHz': '#e78ac3'
}

security_colors = {
    'Open': '#8da0cb',
    'WPA2': '#66c2a5',
    'WPA3': '#fc8d62'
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

dfs = {}

for security_mode in security_modes:
    for wifi_type, frequencies in wifi_configs.items():
        for frequency in frequencies:
            config_key = f"{security_mode}_{wifi_type}_{frequency}"
            
            data_suffix = ""
            receiver_suffix = ""
            
            if USE_DATASET_2 and frequency == '5GHz' and wifi_type in ['WiFi5', 'WiFi6'] and security_mode != 'Open':
                data_suffix = "2"
                receiver_suffix = "2"
            
            file_path = f"{base_path}\\{security_mode}\\{wifi_type}\\{frequency}\\data{data_suffix}.txt"
            df = read_throughput_txt(file_path)
            
            receiver_file_path = f"{base_path}\\{security_mode}\\{wifi_type}\\{frequency}\\receiver{receiver_suffix}.txt"
            receiver_df = read_receiver_intervals(receiver_file_path)
            
            if not df.empty:
                df['security_mode'] = security_mode
                df['wifi_type'] = wifi_type
                df['frequency'] = frequency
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
        security_mode = df['security_mode'].iloc[0]
        wifi_type = df['wifi_type'].iloc[0] 
        frequency = df['frequency'].iloc[0]
        
        summary_data.append({
            'config': config,
            'security_mode': security_mode,
            'wifi_type': wifi_type,
            'frequency': frequency, 
            'wifi_config': f"{wifi_type}_{frequency}",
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
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    axes = axes.flatten()
    
    wifi_configs_list = ['WiFi4_2.4GHz', 'WiFi5_5GHz', 'WiFi6_2.4GHz', 'WiFi6_5GHz']
    
    for idx, wifi_config in enumerate(wifi_configs_list):
        ax = axes[idx]
        
        for security_mode in security_modes:
            config_key = f"{security_mode}_{wifi_config}"
            intervals = get_interval_data(config_key)
            if intervals is not None:
                ax.plot(intervals['interval_second'], 
                       intervals['interval_bitrate_mbps'],
                       label=security_mode, 
                       color=security_colors[security_mode],
                       linewidth=1.5,
                       alpha=0.8)
        
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Bitrate (Mbits/sec)')
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        
        y_min, y_max = ax.get_ylim()
        ax.set_ylim(y_min, y_max * 1.2)  
    
    plt.tight_layout()
    plt.show()
    return fig

def plot_interval_data_by_security():
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    for idx, security_mode in enumerate(security_modes):
        ax = axes[idx]
        
        wifi_configs_list = ['WiFi4_2.4GHz', 'WiFi5_5GHz', 'WiFi6_2.4GHz', 'WiFi6_5GHz']
        
        for wifi_config in wifi_configs_list:
            config_key = f"{security_mode}_{wifi_config}"
            intervals = get_interval_data(config_key)
            if intervals is not None:
                ax.plot(intervals['interval_second'], 
                       intervals['interval_bitrate_mbps'],
                       label=wifi_config, 
                       color=colors[wifi_config],
                       linewidth=1.5,
                       alpha=0.8)
        
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Bitrate (Mbits/sec)')
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        
        y_min, y_max = ax.get_ylim()
        ax.set_ylim(y_min, y_max * 1.2)
    
    plt.tight_layout()
    plt.show()
    return fig

def plot_throughput_security():
    pivot_df = summary_df.pivot(index='security_mode', columns='wifi_config', values='receiver_bitrate_mbps')
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    bar_width = 0.2
    security_modes_list = ['Open', 'WPA2', 'WPA3']
    x_positions = np.arange(len(security_modes_list))
    
    wifi_configs_list = ['WiFi4_2.4GHz', 'WiFi5_5GHz', 'WiFi6_2.4GHz', 'WiFi6_5GHz']
    legend_labels = {
        'WiFi4_2.4GHz': 'WiFi4_2.4GHz', 
        'WiFi5_5GHz': 'WiFi5_5GHz', 
        'WiFi6_2.4GHz': 'WiFi6_2.4GHz',
        'WiFi6_5GHz': 'WiFi6_5GHz'
    }
    
    for i, wifi_config in enumerate(wifi_configs_list):
        if wifi_config in pivot_df.columns:
            values = [pivot_df.loc[security_mode, wifi_config] if security_mode in pivot_df.index and not pd.isna(pivot_df.loc[security_mode, wifi_config]) else 0 
                     for security_mode in security_modes_list]
            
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
    
    ax.set_xlabel('Security Mode', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Receiver Bitrate (Mbit/s)', fontsize=12, fontweight='bold')
    
    ax.set_xticks(x_positions + bar_width * 1.5)
    ax.set_xticklabels(security_modes_list)
    
    ax.legend(loc='upper right', frameon=True, shadow=True)
    
    ax.grid(axis='y', alpha=0.6, linestyle='--')
    ax.set_axisbelow(True)
    
    max_value = summary_df['receiver_bitrate_mbps'].max()
    ax.set_ylim(bottom=0, top=max_value * 1.25)
    
    plt.tight_layout()
    plt.show()
    
    return fig, ax

fig_intervals_config = plot_interval_data_subplots()
fig_intervals_security = plot_interval_data_by_security()
fig, ax = plot_throughput_security()

save_path = "plots/throughput/throughput_vs_security.pdf"
try:
    fig.savefig(save_path, format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass

try:
    fig_intervals_config.savefig("plots/throughput/through_sec_by_config.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass

try:
    fig_intervals_security.savefig("plots/throughput/through_sec_by_security.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass
