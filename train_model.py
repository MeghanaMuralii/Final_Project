import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

# Create folder if it doesn't exist
if not os.path.exists('models'):
    os.makedirs('models')

# Dataset including physical (Age, Sleep, Activity, BMI) 
# and behavioral (Caffeine, Screen Time, Quality, Latency, WASO) metrics
data = {
    'Age': [25, 45, 30, 50, 22, 35, 28, 40, 32, 55],
    'Sleep_Dur': [8, 5, 7, 4, 8, 6, 7, 5, 6, 4],
    'Activity': [60, 20, 50, 10, 60, 30, 45, 15, 40, 10],
    'BMI': [0, 1, 0, 2, 0, 1, 0, 2, 1, 2], 
    'Caffeine': [1, 4, 0, 5, 2, 6, 1, 3, 2, 5],
    'Screen': [3, 8, 4, 10, 5, 9, 2, 7, 5, 12],
    'Quality': [9, 4, 8, 3, 7, 2, 9, 5, 6, 2],
    'Latency': [15, 60, 10, 90, 20, 75, 15, 45, 30, 100],
    'WASO': [10, 50, 5, 60, 15, 45, 10, 30, 20, 70],
    # Result: 0=Healthy/Low Stress, 1=Fair/Medium Stress, 2=Poor/High Stress
    'Health_Code': [0, 2, 0, 2, 0, 2, 0, 1, 0, 2]
}
df = pd.DataFrame(data)

X = df.drop('Health_Code', axis=1)
y = df['Health_Code']

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

# Save the trained model
with open('models/sleep_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("✅ Model Trained Successfully with Behavioral Metrics!")