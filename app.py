import streamlit as st
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import base64
import io
from datetime import datetime

from auth import register_user, login_user, validate_password_strength, reset_password, change_password, delete_user_account
from database import predictions_collection, users_collection

# ================= SESSION STATE =================
for key, default in {
    "logged_in": False,
    "role": None,
    "username": None,
    "step": 1,
    "otp_sent": False,
    "otp_verified": False
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ================= ADMIN CREDENTIALS =================
ADMIN_USERNAME = "Admin"
ADMIN_PASSWORD = "admin@123"

# ================= UI STYLING =================
st.markdown("""
<style>
/* --- FONTS --- */
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

/* --- MAIN BACKGROUND --- */
.stApp {
    background: radial-gradient(circle at 10% 20%, rgb(0, 0, 0) 0%, rgb(20, 20, 30) 40%, rgb(30, 35, 60) 90.2%);
    color: #f0f2f6;
}

/* --- SIDEBAR --- */
section[data-testid="stSidebar"] {
    background: rgba(15, 15, 20, 0.95);
    border-right: 1px solid rgba(255, 255, 255, 0.1);
}

/* --- HEADERS --- */
h1, h2, h3, h4, h5, h6 {
    color: #ffffff;
    font-weight: 700;
    letter-spacing: 0.5px;
}
h1 {
    background: -webkit-linear-gradient(45deg, #00d2ff, #3a7bd5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* --- CARDS & CONTAINERS --- */
div.stMarkdown > div > div > div.auth-box { /* Targeted custom class */
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border-radius: 20px;
    padding: 40px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
}

div.css-card { /* Custom wrapper if used */
    background: rgba(255, 255, 255, 0.05);
    border-radius: 16px;
    padding: 24px;
    border: 1px solid rgba(255, 255, 255, 0.08);
}

/* --- BUTTONS --- */
.stButton > button {
    background: linear-gradient(92.88deg, #455EB5 9.16%, #5643CC 43.89%, #673FD7 64.72%);
    border-radius: 12px;
    color: white;
    font-weight: 600;
    border: none;
    padding: 0.6rem 1.2rem;
    transition: all 0.3s ease;
    box-shadow: 0 4px 14px 0 rgba(100, 100, 255, 0.39);
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(100, 100, 255, 0.23);
    background: linear-gradient(92.88deg, #5643CC 9.16%, #673FD7 43.89%, #455EB5 64.72%);
}

/* --- INPUTS --- */
.stTextInput > div > div > input, .stSelectbox > div > div > div, .stNumberInput > div > div > input {
    background-color: rgba(255, 255, 255, 0.07);
    color: white;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.1);
}
.stTextInput > div > div > input:focus {
    border-color: #4c51bf;
    box-shadow: 0 0 0 1px #4c51bf;
}

/* --- EXPANDERS --- */
.streamlit-expanderHeader {
    background-color: rgba(255, 255, 255, 0.03);
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.05);
}

/* --- METRICS --- */
[data-testid="stMetricValue"] {
    font-size: 2rem;
    color: #4fd1c5;
}
[data-testid="stMetricLabel"] {
    color: #a0aec0;
}

/* --- DATAFRAME --- */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# ================= LOAD MODEL =================
with open("model.pkl", "rb") as f:
    data = pickle.load(f)

model = data["model"]
company_encoder = data["company_encoder"]
industry_encoder = data["industry_encoder"]
work_encoder = data["work_encoder"]

# ================= SIDEBAR =================
st.sidebar.title("🔐 Authentication")

if not st.session_state.logged_in:
    if "auth_page" not in st.session_state:
        st.session_state.auth_page = "User Register"
    if "nav_version" not in st.session_state:
        st.session_state.nav_version = 0

    options = ["User Register", "User Login", "Forgot Password", "Admin Login"]
    
    # Calculate index based on current auth_page
    try:
        idx = options.index(st.session_state.auth_page)
    except ValueError:
        idx = 0

    # Render widget with versioned key to allow forced resets
    nav_key = f"nav_{st.session_state.nav_version}"
    
    auth_choice = st.sidebar.radio(
        "Select Option",
        options,
        index=idx,
        key=nav_key
    )
    
    # Sync widget selection back to source of truth
    if auth_choice != st.session_state.auth_page:
        st.session_state.auth_page = auth_choice
        st.rerun()
else:
    st.sidebar.success(f"Logged in as {st.session_state.username}")
    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

# ================= AUTH =================
if not st.session_state.logged_in:

    # --- LANDING HEADER ---
    st.markdown("""
    <div style="text-align: center; margin-bottom: 30px;">
        <h1 style="font-size: 3.5rem; background: -webkit-linear-gradient(45deg, #FFD700, #FF8C00); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            🚀 Salary Prediction App
        </h1>
        <h3 style="color: #cbd5e0; font-weight: 300;">Unlock your true market value with precision.</h3>
    </div>
    """, unsafe_allow_html=True)

    _, center, _ = st.columns([2, 3, 2])
    with center:


        if auth_choice == "User Register":
            st.subheader("📝 User Registration")
            u = st.text_input("Username")
            p = st.text_input("Password", type="password", help="Min 8 chars, 1 number, 1 special char")

            if st.button("Register"):
                is_valid, msg = validate_password_strength(p)
                if not is_valid:
                    st.error(msg)
                elif register_user(u, p):
                    st.success("Registered successfully! Redirecting to Login...")
                    st.session_state.auth_page = "User Login"
                    st.session_state.nav_version += 1
                    st.rerun()
                else:
                    st.error("User already exists")

        elif auth_choice == "User Login":
            st.subheader("👤 User Login")
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")

            if st.button("Login"):
                if login_user(u, p):
                    st.session_state.logged_in = True
                    st.session_state.role = "user"
                    st.session_state.username = u
                    st.session_state.step = 1
                    st.rerun()
                else:
                    st.error("Invalid credentials")
        
        elif auth_choice == "Forgot Password":
            st.subheader("🔑 Forgot Password")
            
            if not st.session_state.otp_verified:
                u_reset = st.text_input("Enter Username")
                if st.button("Send OTP"):
                    # Mock Logic
                    if u_reset:
                        st.session_state.otp_sent = True
                        st.session_state.reset_username = u_reset
                        st.success("OTP sent to your email! (Mock: 1234)")
                    else:
                        st.error("Please enter username")
                
                if st.session_state.otp_sent:
                    otp_input = st.text_input("Enter OTP")
                    if st.button("Verify OTP"):
                        if otp_input == "1234":
                            st.session_state.otp_verified = True
                            st.rerun()
                        else:
                            st.error("Invalid OTP")
            else:
                st.success("OTP Verified!")
                new_p = st.text_input("New Password", type="password")
                if st.button("Reset Password"):
                    is_valid, msg = validate_password_strength(new_p)
                    if not is_valid:
                        st.error(msg)
                    else:
                        if reset_password(st.session_state.reset_username, new_p):
                            st.success("Password Reset Successfully! Go to Login.")
                            st.session_state.otp_sent = False
                            st.session_state.otp_verified = False
                        else:
                            st.error("User not found.")

        elif auth_choice == "Admin Login":
            st.subheader("🛡 Admin Login")
            u = st.text_input("Admin Username")
            p = st.text_input("Admin Password", type="password")

            if st.button("Login as Admin"):
                if u == ADMIN_USERNAME and p == ADMIN_PASSWORD:
                    st.session_state.logged_in = True
                    st.session_state.role = "admin"
                    st.session_state.username = "ADMIN"
                    st.rerun()
                else:
                    st.error("Invalid admin credentials")

# ================= USER DASHBOARD =================
elif st.session_state.logged_in and st.session_state.role == "user":

    user_menu = st.sidebar.radio("Menu", ["Predict Salary", "My Profile"])

    if user_menu == "Predict Salary":
        st.title("👤 User Dashboard")
        st.progress(st.session_state.step / 5)

        # ---------- STEP 1 ----------
        if st.session_state.step == 1:
            experience = st.slider("Experience (Years)", 0.0, 20.0, 0.0)
            education = st.selectbox(
                "Education", [0, 1, 2],
                format_func=lambda x: ["Bachelor", "Master", "PhD"][x]
            )

            if st.button("Next"):
                st.session_state.experience = experience
                st.session_state.education = education
                st.session_state.step = 2
                st.rerun()

        # ---------- STEP 2 ----------
        elif st.session_state.step == 2:
            job_field = st.selectbox(
                "Job Field",
                ["Software Development", "Data Science", "AI / ML",
                 "Cyber Security", "Finance", "Management"]
            )

            if st.button("Next"):
                st.session_state.job_field = job_field
                st.session_state.step = 3
                st.rerun()

        # ---------- STEP 3 ----------
        elif st.session_state.step == 3:
            job_level = st.selectbox("Job Level", [1, 2, 3, 4, 5])
            skill_score = st.slider("Skill Score", 50, 100, 70)

            company_type = st.selectbox(
                "Company Type", ["Startup", "MNC", "Product", "Service"]
            )
            industry = st.selectbox(
                "Industry", ["IT", "Finance", "Healthcare", "Ecommerce"]
            )
            work_mode = st.selectbox(
                "Work Mode", ["Remote", "Hybrid", "Onsite"]
            )

            certifications = st.number_input("Certifications Count", 0, 10)
            past_salary = st.number_input("Past Salary (Optional)", 0, step=50000)

            if st.button("Next"):
                st.session_state.job_level = job_level
                st.session_state.skill_score = skill_score
                st.session_state.company_type = company_type
                st.session_state.industry = industry
                st.session_state.work_mode = work_mode
                st.session_state.certifications = certifications
                st.session_state.past_salary = past_salary
                st.session_state.step = 4
                st.rerun()

        # ---------- STEP 4 ----------
        elif st.session_state.step == 4:
            location_tier = st.selectbox("Location Tier", [1, 2, 3])

            if st.button("Predict Salary"):
                st.session_state.location_tier = location_tier
                st.session_state.step = 5
                st.rerun()

        # ---------- STEP 5 ----------
        elif st.session_state.step == 5:

            X = np.array([[
                st.session_state.experience,
                st.session_state.education,
                st.session_state.job_level,
                st.session_state.skill_score,
                st.session_state.location_tier,
                company_encoder.transform([st.session_state.company_type])[0],
                industry_encoder.transform([st.session_state.industry])[0],
                work_encoder.transform([st.session_state.work_mode])[0],
                st.session_state.certifications,
                st.session_state.past_salary
            ]])

            base_salary = model.predict(X)[0]
            base_salary = max(300000, base_salary)
            
            # --- METRICS CALCULATIONS ---
            mae = data.get("mae", 50000) # Default if not found
            r2 = data.get("r2_score", 0.85)
            model_name = data.get("model_name", "Linear Regression")
            
            # Range
            min_sal = max(300000, base_salary - mae)
            max_sal = base_salary + mae
            
            # Confidence Score (using Model Accuracy for now)
            confidence = max(0, min(100, int(r2 * 100)))

            predictions_collection.insert_one({
                "username": st.session_state.username,
                "job_field": st.session_state.job_field,
                "experience": st.session_state.experience, 
                "predicted_salary": round(base_salary, 0),
                "predicted_at": datetime.now().strftime("%d-%m-%Y %I:%M %p")
            })

            st.success(f"💰 Predicted Salary: ₹ {base_salary:,.0f}")
            
            # --- NEW ML METRICS DISPLAY ---
            m1, m2, m3 = st.columns(3)
            m1.metric("Salary Range", f"₹{int(min_sal)/1000:.0f}k - ₹{int(max_sal)/1000:.0f}k")
            m2.metric("Model Confidence", f"{confidence}%")
            m3.metric("Model Used", f"{model_name} (R²: {r2:.2f})")
            
            st.info(f"Generated using **{model_name}** which was selected as the best performing model.")

            # -------- USER HISTORY --------
            with st.expander("📜 View Prediction History & Graph"):
                history = list(predictions_collection.find(
                    {"username": st.session_state.username}, {"_id": 0}
                ))

                if history:
                    df = pd.DataFrame(history)
                    st.dataframe(df)
                    st.caption("Salary Progression")
                    st.line_chart(df["predicted_salary"])
                else:
                    st.info("No history available yet.")

            if st.button("Predict Again"):
                st.session_state.step = 1
                st.rerun()

    elif user_menu == "My Profile":
        st.title(f"👤 {st.session_state.username}'s Profile")
        
        # Fetch latest profile data
        user_doc = users_collection.find_one({"username": st.session_state.username})
        
        # --- EDIT PROFILE SECTION ---
        with st.expander("✏️ Edit Profile Details", expanded=False):
            with st.form("edit_profile_form"):
                st.write("Update your professional details:")
                c1, c2 = st.columns(2)
                
                # Defaults from DB or 0
                curr_exp = user_doc.get("experience", 0.0) if user_doc else 0.0
                curr_job = user_doc.get("job_field", "Software Development") if user_doc else "Software Development"
                curr_skill = user_doc.get("skill_score", 70) if user_doc else 70
                curr_certs = user_doc.get("certifications", 0) if user_doc else 0
                
                with c1:
                    new_exp = st.slider("Experience", 0.0, 25.0, float(curr_exp))
                    # Check if valid index
                    job_opts = ["Software Development", "Data Science", "AI / ML", "Cyber Security", "Finance", "Management"]
                    j_idx = job_opts.index(curr_job) if curr_job in job_opts else 0
                    
                    new_job = st.selectbox("Job Field", job_opts, index=j_idx)

                with c2:
                    new_skill = st.slider("Skill Score", 1, 100, int(curr_skill))
                    new_certs = st.number_input("Certifications", 0, 50, int(curr_certs))
                    
                if st.form_submit_button("💾 Save Changes"):
                    users_collection.update_one(
                        {"username": st.session_state.username},
                        {"$set": {
                            "experience": new_exp,
                            "job_field": new_job,
                            "skill_score": new_skill,
                            "certifications": new_certs
                        }}
                    )
                    st.success("Profile Updated!")
                    st.rerun()

        # --- ACCOUNT SETTINGS ---
        with st.expander("⚙️ Account Settings", expanded=False):
            st.markdown("### 🔐 Security")
            
            # Change Password
            with st.form("change_pass_form"):
                cur_pass = st.text_input("Current Password", type="password")
                new_pass = st.text_input("New Password", type="password", help="Min 8 chars, 1 number, 1 special")
                confirm_pass = st.text_input("Confirm New Password", type="password")
                
                if st.form_submit_button("Update Password"):
                    if new_pass != confirm_pass:
                        st.error("New passwords do not match")
                    else:
                        is_valid, msg = validate_password_strength(new_pass)
                        if not is_valid:
                            st.error(msg)
                        else:
                            success, resp = change_password(st.session_state.username, cur_pass, new_pass)
                            if success:
                                st.success(resp)
                            else:
                                st.error(resp)

            st.markdown("### 🚨 Danger Zone")
            c_d1, c_d2 = st.columns(2)
            
            with c_d1:
                if st.button("🚪 Logout All Sessions", use_container_width=True):
                    # In a real app, we would invalidate tokens here.
                    # For now, we just clear the session.
                    st.session_state.clear()
                    st.rerun()
            
            with c_d2:
                # Double confirmation for delete
                if "confirm_delete" not in st.session_state:
                    st.session_state.confirm_delete = False
                
                if not st.session_state.confirm_delete:
                    if st.button("🗑 Delete Account", type="primary", use_container_width=True):
                        st.session_state.confirm_delete = True
                        st.rerun()
                else:
                    st.warning("Are you sure? This cannot be undone.")
                    col_del1, col_del2 = st.columns(2)
                    if col_del1.button("Yes, Delete", type="primary"):
                        delete_user_account(st.session_state.username)
                        st.session_state.clear()
                        st.rerun()
                    if col_del2.button("Cancel"):
                        st.session_state.confirm_delete = False
                        st.rerun()

        # --- DISPLAY METRICS ---
        st.divider()
        
        # Values from Profile (User Doc) preferred (if exist), else N/A
        d_exp = f"{user_doc.get('experience')} Years" if user_doc and 'experience' in user_doc else "N/A"
        d_job = user_doc.get('job_field', 'N/A') if user_doc else "N/A"
        d_skill = user_doc.get('skill_score', 'N/A') if user_doc else "N/A"
        d_certs = user_doc.get('certifications', 'N/A') if user_doc else "N/A"
        
        # Calculate Avg Salary from Predictions
        user_preds = list(predictions_collection.find({"username": st.session_state.username}))
        if user_preds:
            df_hist = pd.DataFrame(user_preds)
            avg_sal = f"₹{int(df_hist['predicted_salary'].mean()):,}"
        else:
            avg_sal = "No Predictions"

        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Name", st.session_state.username)
        col2.metric("Experience", d_exp)
        col3.metric("Job Field", d_job)
        col4.metric("Skill Score", d_skill)
        col5.metric("Avg Pred. Salary", avg_sal)
        
        st.divider()
        
        # 5. Growth Trend Chart & Report
        st.subheader("📈 Salary Growth Trend & Report")
        
        # Prepare Growth Data
        chart_buf = None
        latest_pred = None
        
        if user_preds:
            try:
                df_hist['date_obj'] = pd.to_datetime(df_hist['predicted_at'], format="%d-%m-%Y %I:%M %p", errors='coerce')
                df_hist = df_hist.dropna(subset=['date_obj']).sort_values('date_obj')
                
                # Plot for UI
                st.line_chart(df_hist.set_index('predicted_at')['predicted_salary'])
                
                # Plot for Report
                fig_rep, ax_rep = plt.subplots(figsize=(10, 6))
                ax_rep.plot(df_hist['predicted_at'], df_hist['predicted_salary'], marker='o', linestyle='-', color='#4c51bf')
                ax_rep.set_title("Salary Growth Trend")
                ax_rep.set_xlabel("Date")
                ax_rep.set_ylabel("Salary (₹)")
                plt.xticks(rotation=45)
                plt.tight_layout()
                
                # Save to buffer
                chart_buf = io.BytesIO()
                fig_rep.savefig(chart_buf, format='png')
                chart_buf.seek(0)
                chart_b64 = base64.b64encode(chart_buf.read()).decode()
                
                # Get Latest Prediction Details
                latest_pred = df_hist.iloc[-1]
                
            except Exception as e:
                st.line_chart(df_hist['predicted_salary'])
                st.error(f"Chart generation error: {e}")
        else:
            st.info("Make some predictions to see your growth chart.")

        # --- DOWNLOAD REPORT SECTION ---
        if user_preds and chart_buf:
            st.write("### 📄 Export Report")
            
            # Retrieve Metrics for Report
            rep_name = st.session_state.username
            rep_date = datetime.now().strftime("%d %B %Y")
            rep_sal = f"₹{int(latest_pred['predicted_salary']):,}"
            
            # Calculate Range/Confidence for Report (using defaults if not stored)
            rep_mae = 50000
            rep_min = f"₹{int(max(300000, latest_pred['predicted_salary'] - rep_mae)):,}"
            rep_max = f"₹{int(latest_pred['predicted_salary'] + rep_mae):,}"
            
            html_content = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: 'Arial', sans-serif; padding: 40px; color: #333; }}
                    .header {{ text-align: center; margin-bottom: 40px; }}
                    .title {{ font-size: 28px; color: #4c51bf; font-weight: bold; }}
                    .subtitle {{ font-size: 16px; color: #666; }}
                    .card {{ background: #f8f9fa; padding: 20px; border-radius: 10px; margin-bottom: 20px; border: 1px solid #ddd; }}
                    .metric-row {{ display: flex; justify-content: space-between; margin-bottom: 10px; }}
                    .metric-label {{ font-weight: bold; color: #555; }}
                    .metric-val {{ font-size: 18px; color: #2d3748; }}
                    .highlight {{ color: #2b6cb0; font-size: 24px; font-weight: bold; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <div class="title">Salary Prediction Report</div>
                    <div class="subtitle">Generated for {rep_name} on {rep_date}</div>
                </div>
                
                <div class="card">
                    <h3>👤 User Profile</h3>
                    <div class="metric-row"><span class="metric-label">Experience:</span> <span class="metric-val">{d_exp}</span></div>
                    <div class="metric-row"><span class="metric-label">Job Field:</span> <span class="metric-val">{d_job}</span></div>
                    <div class="metric-row"><span class="metric-label">Skill Score:</span> <span class="metric-val">{d_skill}</span></div>
                    <div class="metric-row"><span class="metric-label">Certifications:</span> <span class="metric-val">{d_certs}</span></div>
                </div>

                <div class="card">
                    <h3>🚀 Latest Prediction</h3>
                    <div class="metric-row"><span class="metric-label">Predicted Salary:</span> <span class="highlight">{rep_sal}</span></div>
                    <div class="metric-row"><span class="metric-label">Estimated Range:</span> <span class="metric-val">{rep_min} - {rep_max}</span></div>
                    <div class="metric-row"><span class="metric-label">Prediction Confidence:</span> <span class="metric-val">~85% (High)</span></div>
                </div>
                
                <h3>📈 Growth Trajectory</h3>
                <div style="text-align: center;">
                    <img src="data:image/png;base64,{chart_b64}" width="100%" />
                </div>
                
                <p style="text-align: center; margin-top: 50px; font-size: 12px; color: #aaa;">
                    Generated by AI Salary Prediction System
                </p>
            </body>
            </html>
            """
            
            st.download_button(
                label="📥 Download My Salary Report (HTML)",
                data=html_content,
                file_name=f"Salary_Report_{st.session_state.username}.html",
                mime="text/html"
            )

# ================= ADMIN DASHBOARD =================
elif st.session_state.logged_in and st.session_state.role == "admin":

    st.title("🛡 Admin Dashboard")

    # Fetch data WITH _id for reliable deletion
    data = list(predictions_collection.find({}))
    
    # Create DataFrame (empty or filled)
    if data:
        df = pd.DataFrame(data)
        if "_id" in df.columns:
            df["_id"] = df["_id"].astype(str)
    else:
        df = pd.DataFrame(columns=["username", "predicted_salary", "predicted_at", "job_field", "experience", "skill_score"])

    # ---------- KPI ----------
    c1, c2, c3, c4 = st.columns(4)
    
    # Users KPI: Use users_collection for accurate count
    total_users_count = users_collection.count_documents({})
    
    c1.metric("Total Users", total_users_count)
    c2.metric("Total Predictions", len(df))
    
    if not df.empty and "predicted_salary" in df.columns:
        c3.metric("Highest Salary", f"₹{int(df['predicted_salary'].max()):,}")
        c4.metric("Lowest Salary", f"₹{int(df['predicted_salary'].min()):,}")
    else:
        c3.metric("Highest Salary", "₹0")
        c4.metric("Lowest Salary", "₹0")

    st.divider()

    # ---------- UPDATE / DELETE (Moved to Top) ----------
    st.subheader("✏ Modify Record")

    search_term = st.text_input("Search User by Name")

    if search_term:
        filtered_df = df[df["username"].str.contains(search_term, case=False, na=False)]
    else:
        filtered_df = pd.DataFrame() 
        
    if search_term and not filtered_df.empty:
        # If multiple matches, let them select specific one (useful for dates)
        selected_mod = st.selectbox(
            "Select Record",
            filtered_df.index,
            format_func=lambda i: f"{filtered_df.loc[i, 'username']} ({filtered_df.loc[i, 'predicted_at']})"
        )
        
        # Details
        curr_sal = filtered_df.loc[selected_mod, 'predicted_salary']
        st.info(f"Current Salary: ₹{int(curr_sal):,}")
        
        new_salary = st.number_input(
            "New Salary",
            value=int(curr_sal),
            step=10000
        )

        c_mod1, c_mod2 = st.columns(2)
        
        from bson.objectid import ObjectId
        record_id = ObjectId(df.loc[selected_mod, "_id"])

        if c_mod1.button("Update"):
            predictions_collection.update_one(
                {"_id": record_id},
                {"$set": {"predicted_salary": new_salary}}
            )
            st.success("Updated successfully")
            st.rerun()

        if c_mod2.button("Delete"):
            predictions_collection.delete_one(
                {"_id": record_id}
            )
            st.warning("Deleted successfully")
            st.rerun()
            
    elif search_term and filtered_df.empty:
        st.warning("No user found with that name.")
    
    st.divider()

    # ---------- DELETE ALL DATA ----------
    with st.expander("🚨 Danger Zone: Delete All Data"):
        st.warning("This action cannot be undone. Be careful.")
        del_pass = st.text_input("Enter Admin Password to Confirm", type="password")
        
        if st.button("🗑 Delete ALL Records"):
            if del_pass == ADMIN_PASSWORD:
                predictions_collection.delete_many({})
                users_collection.delete_many({})
                st.success("All User Data & Predictions have been deleted.")
                st.rerun()
            else:
                st.error("Incorrect Admin Password")

    st.divider()

    # ---------- USER MANAGEMENT ----------
    st.subheader("👥 User Management")
    
    all_users = list(users_collection.find({}, {"_id": 0, "password": 0})) # Exclude password
    if all_users:
        df_users = pd.DataFrame(all_users)
        st.dataframe(df_users, use_container_width=True)
        
        # User Actions
        st.markdown("#### 🛠 Manage User")
        selected_username = st.selectbox("Select User to Manage", df_users["username"])
        
        if selected_username:
            user_details = users_collection.find_one({"username": selected_username})
            
            with st.expander(f"Edit {selected_username}'s Details"):
                with st.form("admin_edit_user"):
                    # Use .get() with defaults to avoid errors if fields missing
                    a_exp = st.number_input("Experience", value=float(user_details.get("experience", 0.0)))
                    a_job = st.text_input("Job Field", value=user_details.get("job_field", ""))
                    a_skill = st.slider("Skill Score", 1, 100, int(user_details.get("skill_score", 50)))
                    
                    if st.form_submit_button("Update User Profile"):
                        users_collection.update_one(
                            {"username": selected_username},
                            {"$set": {
                                "experience": a_exp,
                                "job_field": a_job,
                                "skill_score": a_skill
                            }}
                        )
                        st.success(f"Updated {selected_username}!")
                        st.rerun()
            
            # Delete User Button
            col_u1, col_u2 = st.columns([1, 4])
            if col_u1.button("❌ Delete User", type="primary"):
                 # Delete from users and predictions
                 users_collection.delete_one({"username": selected_username})
                 predictions_collection.delete_many({"username": selected_username})
                 st.warning(f"User {selected_username} and their data deleted.")
                 st.rerun()

    else:
        st.info("No registered users found.")

    st.divider()

    # ---------- TABLE ----------
    st.subheader("📋 Salary Records")
    # Show dataframe without the _id column for cleaner UI
    st.dataframe(df.drop(columns=["_id"], errors="ignore"))
    st.divider()

    st.divider()
    st.subheader("📊 Salary Analytics")

    # ================= PIE CHART: JOB FIELD =================
    if "job_field" in df.columns:
        with st.expander("View Job Field Distribution (Pie Chart)"):
            st.markdown("### 🍰 Job Field Distribution")
            
            job_counts = df["job_field"].value_counts()
            
            fig_pie, ax_pie = plt.subplots()
            ax_pie.pie(
                job_counts, 
                labels=job_counts.index, 
                autopct='%1.1f%%', 
                startangle=90
            )
            ax_pie.axis('equal')
            st.pyplot(fig_pie)

    # ================= INDUSTRY vs AVG SALARY =================
    if "industry" in df.columns:
        with st.expander("View Industry vs Average Salary (Bar Chart)"):
            st.markdown("### 🏭 Industry vs Average Salary")

            industry_salary = (
                df.groupby("industry")["predicted_salary"]
                .mean()
                .reset_index()
            )

            fig1, ax1 = plt.subplots()
            ax1.bar(
                industry_salary["industry"],
                industry_salary["predicted_salary"]
            )
            ax1.set_xlabel("Industry")
            ax1.set_ylabel("Average Salary")
            ax1.set_title("Average Salary by Industry")

            st.pyplot(fig1)

    # ================= EXPERIENCE vs SALARY =================
    if "experience" in df.columns:
        with st.expander("View Experience vs Salary Trend (Line Chart)"):
            st.markdown("### 📈 Experience vs Salary Trend")

            exp_salary = (
                df.groupby("experience")["predicted_salary"]
                .mean()
                .reset_index()
                .sort_values("experience")
            )

            fig2, ax2 = plt.subplots()
            ax2.plot(
                exp_salary["experience"],
                exp_salary["predicted_salary"]
            )
            ax2.set_xlabel("Experience (Years)")
            ax2.set_ylabel("Average Salary")
            ax2.set_title("Salary Trend by Experience")

            st.pyplot(fig2)

    # ---------- CSV DOWNLOAD ----------
    st.subheader("📥 Export Data")
    csv = df.drop(columns=["_id"], errors="ignore").to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download CSV",
        csv,
        "salary_predictions.csv",
        "text/csv"
    )

# ================= LANDING =================
if not st.session_state.logged_in:
    st.markdown("### 👈 Use sidebar to login or register")

