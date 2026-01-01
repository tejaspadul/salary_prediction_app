from pymongo import MongoClient

# ✅ LOCAL MongoDB connection
client = MongoClient("mongodb://localhost:27017/")

# ✅ Database name (you can keep salary_prediction)
db = client["salary_prediction"]

# ✅ Collections
users_collection = db["users"]
predictions_collection = db["predictions"]

print("✅ MongoDB connected successfully")
