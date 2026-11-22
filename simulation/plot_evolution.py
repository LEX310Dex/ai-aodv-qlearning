import matplotlib.pyplot as plt

# Input data for Default AODV and Enhanced AODV
# Replace these example values with your actual simulation results
default_aodv_runs = {
    "": [2697561,5361666],
    #"Run 2": [6855, 5550],
   # "Run 3": [8060,9620]
}

enhanced_aodv_runs = {
    "": [2682833, 5360525]
    #"Run 2": [6847, 1080],
   #"Run 3": [6510,9740]
}

time_intervals = [15,20]  # Example time intervals (e.g., minutes)

# Plot the results
plt.figure(figsize=(10, 6))

# Plot Default AODV runs
for run, values in default_aodv_runs.items():
    plt.plot(time_intervals, values, label=f"Default AODV - {run}", linestyle='--')

# Plot Enhanced AODV runs
for run, values in enhanced_aodv_runs.items():
    plt.plot(time_intervals, values, label=f"Enhanced AODV - {run}", linestyle='-')

# Customize the plot
plt.title("Evolution de Performance  de 15--30 minutes de Simulations 500N ")
plt.xlabel("Time (minutes)")
plt.ylabel(" Total Packet lost ")
plt.legend()
plt.grid(True)

# Show or save the plot
plt.tight_layout()
plt.show()
