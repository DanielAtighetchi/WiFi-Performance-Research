import pandas as pd
import numpy as np

# Base path for throughput data
base_path = r'C:\Users\maxin\Desktop\BF\wifi_performanz\data\throughput\devices'

wifi_configs = {
    'WiFi4': ['active'],
    'WiFi5': ['active'],
    'WiFi6_5GHz': ['active'],
    'WiFi6_2.4GHz': ['active']
}

devices = ['0', '2', '4']

colors = {
    'WiFi4_active': '#66c2a5',
    'WiFi5_active': '#fc8d62',
    'WiFi6_5GHz_active': '#e78ac3',
    'WiFi6_2.4GHz_active': '#8da0cb'
}

device_colors = {
    '0': '#66c2a5',
    '2': '#fc8d62',
    '4': '#e78ac3'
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

for wifi_type, modes in wifi_configs.items():
    for mode in modes:
        config_key = f"{wifi_type}_{mode}"
        mode_data = {}
        
        for device in devices:
            if wifi_type == 'WiFi6_2.4GHz':
                file_path = f"{base_path}\\WiFi6\\2.4GHz\\{mode}\\{device}\\data.txt"
            elif wifi_type == 'WiFi6_5GHz':
                file_path = f"{base_path}\\WiFi6\\5GHz\\{mode}\\{device}\\data.txt"
            else:
                file_path = f"{base_path}\\{wifi_type}\\{mode}\\{device}\\data.txt"
            
            df = read_throughput_txt(file_path)
            
            if wifi_type == 'WiFi6_2.4GHz':
                receiver_file_path = f"{base_path}\\WiFi6\\2.4GHz\\{mode}\\{device}\\receiver.txt"
            elif wifi_type == 'WiFi6_5GHz':
                receiver_file_path = f"{base_path}\\WiFi6\\5GHz\\{mode}\\{device}\\receiver.txt"
            else:
                receiver_file_path = f"{base_path}\\{wifi_type}\\{mode}\\{device}\\receiver.txt"
            
            receiver_df = read_receiver_intervals(receiver_file_path)
            
            if not df.empty:
                df['wifi_type'] = wifi_type
                df['mode'] = mode
                df['device'] = device
                df['config'] = config_key
                
                if not receiver_df.empty:
                    df['interval_data'] = [receiver_df.to_dict('records')]
                    df['num_intervals'] = len(receiver_df)
                else:
                    df['interval_data'] = [None]
                    df['num_intervals'] = 0
                
                mode_data[device] = df
        
        if mode_data:
            dfs[config_key] = mode_data

summary_data = []

for config, devices_data in dfs.items():
    for device, df in devices_data.items():
        if not df.empty:
            bitrate = df['receiver_bitrate_mbps'].iloc[0]
            wifi_type = df['wifi_type'].iloc[0] 
            mode = df['mode'].iloc[0]
            
            summary_data.append({
                'config': config,
                'wifi_type': wifi_type,
                'mode': mode, 
                'device': device,
                'device_numeric': int(device),
                'receiver_bitrate_mbps': bitrate
            })

summary_df = pd.DataFrame(summary_data)

def get_interval_data(config, device):
    if config in dfs and device in dfs[config]:
        df = dfs[config][device]
        interval_data = df['interval_data'].iloc[0]
        if interval_data:
            return pd.DataFrame(interval_data)
    return None

import matplotlib.pyplot as plt

def plot_interval_data_subplots():
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    axes = axes.flatten()
    
    configs = ['WiFi4_active', 'WiFi5_active', 'WiFi6_2.4GHz_active', 'WiFi6_5GHz_active']
    config_titles = {
        'WiFi4_active': 'WiFi 4 2.4GHz', 
        'WiFi5_active': 'WiFi 5 5GHz', 
        'WiFi6_5GHz_active': 'WiFi 6 5GHz',
        'WiFi6_2.4GHz_active': 'WiFi 6 2.4GHz'
    }
    
    for idx, config in enumerate(configs):
        ax = axes[idx]
        
        for device in devices:
            intervals = get_interval_data(config, device)
            if intervals is not None:
                device_label = f'{device} Devices'
                ax.plot(intervals['interval_second'], 
                       intervals['interval_bitrate_mbps'],
                       label=device_label, 
                       color=device_colors[device],
                       linewidth=1.5,
                       alpha=0.8)
        
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Bitrate (Mbits/sec)')
        ax.legend(loc="lower right")
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    return fig

def plot_interval_data_by_device():
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    for idx, device in enumerate(devices):
        ax = axes[idx]
        
        for config in dfs.keys():
            intervals = get_interval_data(config, device)
            if intervals is not None:
                ax.plot(intervals['interval_second'], 
                       intervals['interval_bitrate_mbps'],
                       label=config, 
                       color=colors[config],
                       linewidth=1.5,
                       alpha=0.8)
        
        if device == '0':
            device_title = '0 Devices'
        elif device == '1':
            device_title = '1 Device'
        else:
            device_title = f'{device} Devices'
        
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Bitrate (Mbits/sec)')
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        
        y_min, y_max = ax.get_ylim()
        ax.set_ylim(y_min, y_max * 1.2)
    
    plt.tight_layout()
    plt.show()
    return fig

def plot_throughput_devices():
    pivot_df = summary_df.pivot(index='device_numeric', columns='config', values='receiver_bitrate_mbps')
    pivot_df = pivot_df.sort_index()
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    bar_width = 0.2
    devices_numeric = sorted(summary_df['device_numeric'].unique())
    x_positions = np.arange(len(devices_numeric))
    
    configs = ['WiFi4_active', 'WiFi5_active', 'WiFi6_2.4GHz_active', 'WiFi6_5GHz_active']
    legend_labels = {
        'WiFi4_active': 'WiFi4_2.4GHz', 
        'WiFi5_active': 'WiFi5_5GHz', 
        'WiFi6_2.4GHz_active': 'WiFi6_2.4GHz',
        'WiFi6_5GHz_active': 'WiFi6_5GHz'
    }
    
    for i, config in enumerate(configs):
        if config in pivot_df.columns:
            values = [pivot_df.loc[dev, config] if dev in pivot_df.index and not pd.isna(pivot_df.loc[dev, config]) else 0 
                     for dev in devices_numeric]
            
            hatch_pattern = '///' if '5GHz' in config or 'WiFi5' in config else None
            
            bars = ax.bar(x_positions + i * bar_width, values, 
                         width=bar_width, 
                         label=legend_labels[config], 
                         color=colors[config],
                         alpha=1.0,
                         edgecolor='black',
                         linewidth=1,
                         hatch=hatch_pattern)
            
            for j, (bar, value) in enumerate(zip(bars, values)):
                if value > 0:
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                           f'{value:.0f}', ha='center', va='bottom', fontsize=10)
    
    ax.set_xlabel('Number of Devices (active)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Receiver Bitrate (Mbit/s)', fontsize=12, fontweight='bold')
    
    ax.set_xticks(x_positions + bar_width * 1.5)
    device_labels = []
    for dev in devices_numeric:
        if dev == 0:
            device_labels.append('0')
        else:
            device_labels.append(f'{dev}')
    ax.set_xticklabels(device_labels)
    
    ax.legend(loc='upper right', frameon=True, shadow=True)
    
    ax.grid(axis='y', alpha=0.6, linestyle='--')
    ax.set_axisbelow(True)
    
    max_value = summary_df['receiver_bitrate_mbps'].max()
    ax.set_ylim(bottom=0, top=max_value * 1.15)
    
    plt.tight_layout()
    plt.show()
    
    return fig, ax

fig_intervals_config = plot_interval_data_subplots()
fig_intervals_device = plot_interval_data_by_device()
fig, ax = plot_throughput_devices()

save_path = "plots/throughput/throughput_vs_devices_active.pdf"
try:
    fig.savefig(save_path, format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass

try:
    fig_intervals_config.savefig("plots/throughput/through_dev_active_by_version.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass

try:
    fig_intervals_device.savefig("plots/throughput/through_dev_active_by_device.pdf", format='pdf', dpi=300, bbox_inches='tight')
except Exception:
    pass
