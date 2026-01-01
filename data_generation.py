import numpy as np
import pandas as pd

np.random.seed(42)
n = 10000

# ---------------- BASIC FEATURES ----------------
experience = np.random.uniform(0, 20, n)
education = np.random.choice([0, 1, 2], n, p=[0.5, 0.3, 0.2])
skill_score = np.random.uniform(50, 100, n)
location_tier = np.random.choice([1, 2, 3], n, p=[0.4, 0.35, 0.25])

job_level = np.where(
    experience < 2, 1,
    np.where(experience < 5, 2,
    np.where(experience < 10, 3,
    np.where(experience < 15, 4, 5)))
)

# ---------------- NEW FEATURES ----------------
company_type = np.random.choice(
    ["Startup", "MNC", "Product", "Service"], n
)

industry = np.random.choice(
    ["IT", "Finance", "Healthcare", "Ecommerce"], n
)

work_mode = np.random.choice(
    ["Remote", "Hybrid", "Onsite"], n
)

certifications = np.random.randint(0, 6, n)

past_salary = np.where(
    experience == 0,
    0,
    np.random.uniform(200000, 1500000, n)
)

# ---------------- SALARY LOGIC ----------------
salary = (
    300000
    + experience * 60000
    + education * 100000
    + job_level * 60000
    + (skill_score - 50) * 3000
    + (4 - location_tier) * 80000
    + certifications * 50000
)

salary += np.where(company_type == "Startup", -50000, 0)
salary += np.where(company_type == "MNC", 80000, 0)
salary += np.where(company_type == "Product", 100000, 0)

salary += np.where(work_mode == "Remote", 70000, 0)
salary += np.where(industry == "Finance", 90000, 0)

salary += np.random.normal(0, 40000, n)
salary = np.clip(salary, 300000, 3500000)

# ---------------- DATAFRAME ----------------
df = pd.DataFrame({
    "Experience": experience.round(1),
    "Education": education,
    "JobLevel": job_level,
    "SkillScore": skill_score.round(1),
    "LocationTier": location_tier,
    "CompanyType": company_type,
    "Industry": industry,
    "WorkMode": work_mode,
    "Certifications": certifications,
    "PastSalary": past_salary.round(0),
    "Salary": salary.round(0)
})

df.to_csv("salary_data.csv", index=False)

print("✅ Enhanced salary dataset generated")
