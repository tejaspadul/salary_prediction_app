# salary_prediction_app
in this project i use machine learning concept to predict salary of any user

📁 1. Project Folder Structure:-
salary_prediction_project/
│
├── app.py                👉 Main Streamlit app
├── auth.py               👉 Login / Register logic
├── database.py           👉 MongoDB connection
├── train_model.py        👉 Model training (optional if model.pkl exists)
├── data_generation.py    👉 Dataset generator (optional)
├── salary_data.csv       👉 Dataset
├── model.pkl             👉 Trained ML model (IMPORTANT)
├── requirements.txt      👉 Libraries list
└── .venv/                👉 Virtual environment

🧱 2. Install REQUIRED Software (One-Time Setup):
✅ 2.1 Install Python
✅ 2.2 Install MongoDB (MANDATORY)

🐍 3. Create Virtual Environment (Recommended):-
cd Desktop/salary_prediction_project
python -m venv .venv
.\.venv\Scripts\Activate.ps1

📦 4. Install Required Python Libraries:-
pip install -r requirements.txt
streamlit,pymongo,numpy,pandas,scikit-learn,matplotlib,werkzeug,openpyxl

5. python generate_data.py

6. python train_model.py

7. RUN THE PROJECT:-
   streamlit run app.py

http://localhost:8501
done...................................
