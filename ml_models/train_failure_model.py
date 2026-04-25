import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib

df = pd.read_csv("data/datasets/training_data.csv")

X = df[['event_id', 'message_length', 'hour']]
y = (df['level'] == 'Error').astype(int)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

model = RandomForestClassifier()
model.fit(X_train, y_train)

joblib.dump(model, "ml_models/models/failure_model.pkl")
print("Failure prediction model trained")
