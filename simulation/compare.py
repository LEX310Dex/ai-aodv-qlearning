import os
import re
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# Function to parse a result file and extract the relevant metrics
def parse_result_file(file_path):
    metrics = {
        "Throughput (kbps)": [],
        "Total Packet Loss": [],
        "Average End-to-End Delay (ms)": [],
        "Routing Overhead": [],
        "Total Errors": []
    }

    with open(file_path, 'r') as file:
        content = file.read()
        
        # awk prints large non-integer values in scientific notation (e.g. 1.0094e+07):
    # keep the exponent, otherwise throughput is under-read by orders of magnitude.
    patterns = {
            "Throughput (kbps)": r"Throughput \(kbps\):\s*([\d\.]+(?:[eE][+-]?\d+)?)",
            "Total Packet Loss": r"Total Packet Loss:\s*(\d+)",
            "Average End-to-End Delay (ms)": r"Average End-to-End Delay \(ms\):\s*([\d\.]+(?:[eE][+-]?\d+)?)",
            "Routing Overhead": r"Routing Overhead \(Request \+ Reply packets / Total packets\):\s*([\d\.]+(?:[eE][+-]?\d+)?)",
            "Total Errors": r"Total Errors:\s*(\d+)"
        }

        for metric, pattern in patterns.items():
            match = re.search(pattern, content)
            if match:
                metrics[metric].append(float(match.group(1)) if metric != "Total Packet Loss" and metric != "Total Errors" else int(match.group(1)))

    return metrics

# Function to process result files and create DataFrames
def process_result_files(file_paths):
    dfs = []
    for file_path in file_paths:
        metrics = parse_result_file(file_path)
        dfs.append(pd.DataFrame(metrics))
    return dfs

# Function to scale values for visibility
def scale_values(df):
    scaled_df = df.copy()
    for column in scaled_df.columns:
        for i, value in enumerate(scaled_df[column]):
            if value >= 1e3:
                scaled_df[column].iloc[i] = np.log10(value)
            elif value < 1:
                scaled_df[column].iloc[i] = value * 10
    return scaled_df

# Function to generate comparison plots with annotations
def generate_comparison_plots(dfs, labels):
    plt.figure(figsize=(12, 8))

    metrics = dfs[0].columns
    x_positions = np.arange(len(metrics))
    bar_width = 0.35

    for idx, df in enumerate(dfs):
        scaled_df = scale_values(df)
        bars = plt.bar(
            x_positions + (idx * bar_width),
            scaled_df.iloc[0],
            bar_width,
            label=labels[idx],
            color=np.random.rand(3,)
        )

        # Annotate each bar with its original (unscaled) value
        for bar, value in zip(bars, df.iloc[0]):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.05,
                f'{value:.4f}' if value < 1e3 else f'{value}',
                ha='center',
                va='bottom',
                fontsize=10
            )

    plt.xlabel('Metrics')
    plt.ylabel('Scaled Value')
    plt.title('Comparison of Default AODV vs Enhanced AODV \n 30min \n 500N')
    plt.xticks(x_positions + bar_width / 2, metrics, rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.show()

# Main function to compare AODV protocols
def main():
    result_files = ['DEF_test.txt', 'IA_test_15min.txt']  # Replace with actual file paths
    labels = ['Default AODV', 'Enhanced AODV']

    dfs = process_result_files(result_files)
    generate_comparison_plots(dfs, labels)

if __name__ == "__main__":
    main()
