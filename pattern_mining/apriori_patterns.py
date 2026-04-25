import pandas as pd
from mlxtend.frequent_patterns import apriori

df = pd.read_csv("data/datasets/training_data.csv")

event_matrix = pd.crosstab(df.index, df['event_id'])
frequent_patterns = apriori(event_matrix, min_support=0.01, use_colnames=True)

print(frequent_patterns.head())
