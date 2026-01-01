import pandas as pd
import pickle
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error

# Load Data
df = pd.read_csv("salary_data.csv")

# ---------------- ENCODING ----------------
le_company = LabelEncoder()
le_industry = LabelEncoder()
le_work = LabelEncoder()

df["CompanyType"] = le_company.fit_transform(df["CompanyType"])
df["Industry"] = le_industry.fit_transform(df["Industry"])
df["WorkMode"] = le_work.fit_transform(df["WorkMode"])

X = df[
    [
        "Experience", "Education", "JobLevel",
        "SkillScore", "LocationTier",
        "CompanyType", "Industry",
        "WorkMode", "Certifications",
        "PastSalary"
    ]
]

y = df["Salary"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ---------------- MULTI-MODEL TRAINING ----------------
models = {
    "Linear Regression": LinearRegression(),
    "Decision Tree": DecisionTreeRegressor(random_state=42),
    "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42)
}

best_model = None
best_name = ""
best_r2 = -1
best_mae = 0

print(f"{'Model':<20} | {'R2 Score':<10} | {'MAE':<10}")
print("-" * 45)

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    
    print(f"{name:<20} | {r2:.4f}     | {mae:.0f}")
    
    if r2 > best_r2:
        best_r2 = r2
        best_model = model
        best_name = name
        best_mae = mae

print("-" * 45)
print(f"🏆 Best Model: {best_name} with R2: {best_r2:.4f}")

# Save Best Model & Encoders & Metrics
with open("model.pkl", "wb") as f:
    pickle.dump(
        {
            "model": best_model,
            "company_encoder": le_company,
            "industry_encoder": le_industry,
            "work_encoder": le_work,
            "model_name": best_name,
            "r2_score": best_r2,
            "mae": best_mae
        },
        f
    )

print("✅ Model saved successfully")

