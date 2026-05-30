import pandas as pd

df = pd.read_csv("./results/philippines_mountain_evaluation.csv")

df.to_excel("./results/converted.xlsx", index=False)
