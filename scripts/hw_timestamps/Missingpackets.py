import pandas as pd


df = pd.read_csv('receiver_log.csv')


received_ids = set(df['ID'])


for i in range(100000):
    if i not in received_ids:
        print(f"Missing packet: {i}")
