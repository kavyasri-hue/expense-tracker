import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import os

# ====================== PAGE CONFIG ======================
st.set_page_config(
    page_title="Expense Tracker Pro",
    page_icon="💰",
    layout="wide"
)

# ====================== SESSION STATE ======================
if "username" not in st.session_state:
    st.session_state.username = None
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(columns=["Date", "Type", "Category", "Amount", "Description"])
if "monthly_budget" not in st.session_state:
    st.session_state.monthly_budget = 10000
if "category_budgets" not in st.session_state:
    st.session_state.category_budgets = {
        "Food": 3000, "Transport": 2000, "Shopping": 2000, "Bills": 2500,
        "Rent": 15000, "Entertainment": 1500, "Healthcare": 1000, "Others": 1000
    }

# ====================== USER DATA HANDLING ======================
def get_user_file(username):
    return f"expenses_{username}.csv"

def load_user_data(username):
    file = get_user_file(username)
    if os.path.exists(file):
        try:
            df = pd.read_csv(file)
            st.session_state.df = df
        except:
            st.session_state.df = pd.DataFrame(columns=["Date", "Type", "Category", "Amount", "Description"])
    else:
        st.session_state.df = pd.DataFrame(columns=["Date", "Type", "Category", "Amount", "Description"])

def save_user_data(username):
    if not st.session_state.df.empty:
        st.session_state.df.to_csv(get_user_file(username), index=False)

# ====================== LOGIN / REGISTER ======================
if st.session_state.username is None:
    st.title("💰 Expense Tracker Pro")
    st.markdown("### Welcome! Please login or create a new account")
    
    tab1, tab2 = st.tabs(["🔑 Login", "✨ Create New Account"])
    
    # Login Tab
    with tab1:
        st.subheader("Login to your account")
        col1, col2 = st.columns([1, 1])
        with col1:
            username = st.text_input("Username", placeholder="Enter your username", key="login_user")
        with col2:
            password = st.text_input("Password", type="password", placeholder="Enter password", key="login_pass")
        
        if st.button("Login", type="primary", use_container_width=True):
            if username and password:
                st.session_state.username = username
                load_user_data(username)
                st.success(f"Welcome back, **{username}**! 👋")
                st.rerun()
            else:
                st.error("Please enter both username and password")

    # Register Tab
    with tab2:
        st.subheader("Create a New Account")
        col1, col2 = st.columns([1, 1])
        with col1:
            new_username = st.text_input("Choose Username", placeholder="Enter a unique username", key="new_user")
        with col2:
            new_password = st.text_input("Choose Password", type="password", placeholder="Enter password", key="new_pass")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password", key="confirm_pass")
        
        if st.button("Create Account", type="primary", use_container_width=True):
            if not new_username or not new_password:
                st.error("Username and password are required")
            elif new_password != confirm_password:
                st.error("Passwords do not match!")
            elif os.path.exists(get_user_file(new_username)):
                st.error("Username already exists! Please choose a different username.")
            else:
                st.session_state.username = new_username
                st.session_state.df = pd.DataFrame(columns=["Date", "Type", "Category", "Amount", "Description"])
                save_user_data(new_username)
                st.success(f"🎉 Account created successfully! Welcome, **{new_username}**!")
                st.rerun()
    
    st.stop()

# ====================== SIDEBAR ======================
st.sidebar.header(f"👤 {st.session_state.username}'s Tracker")

theme = st.sidebar.radio("🌙 Theme", ["Light", "Dark"], horizontal=True)
if theme == "Dark":
    st.markdown("""<style>
        .stApp { background-color: #0e1117; color: white; }
        </style>""", unsafe_allow_html=True)

page = st.sidebar.radio("Go to", [
    "📋 Dashboard",
    "➕ Add Transaction",
    "📊 Visualizations",
    "📜 Transaction History",
    "📈 Insights",
    "⚙️ Settings"
])

st.sidebar.markdown("---")

# Quick Export in Sidebar
if st.sidebar.button("📤 Export Report"):
    if not st.session_state.df.empty:
        csv = st.session_state.df.to_csv(index=False)
        st.sidebar.download_button(
            label="⬇️ Download CSV",
            data=csv,
            file_name=f"expense_report_{st.session_state.username}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

if st.sidebar.button("🚪 Logout"):
    save_user_data(st.session_state.username)
    st.session_state.username = None
    st.rerun()

# ====================== SETTINGS ======================
if page == "⚙️ Settings":
    st.subheader("⚙️ Budget Settings")
    
    st.number_input(
        "Monthly Overall Budget (₹)",
        value=st.session_state.monthly_budget,
        key="monthly_budget_input",
        on_change=lambda: setattr(st.session_state, 'monthly_budget', st.session_state.monthly_budget_input)
    )
    
    st.subheader("Category-wise Budget Limits")
    cols = st.columns(3)
    cat_list = list(st.session_state.category_budgets.keys())
    
    for i, cat in enumerate(cat_list):
        with cols[i % 3]:
            st.session_state.category_budgets[cat] = st.number_input(
                f"{cat} Budget (₹)",
                value=st.session_state.category_budgets[cat],
                step=100
            )
    
    st.success("✅ Budgets updated automatically!")

# ====================== ADD TRANSACTION ======================
elif page == "➕ Add Transaction":
    st.subheader("➕ Add New Transaction")
    
    col1, col2 = st.columns(2)
    with col1:
        trans_type = st.selectbox("Type", ["Expense", "Income"])
        category_options = list(st.session_state.category_budgets.keys()) + ["Salary", "Freelance", "Investment", "Others"]
        category = st.selectbox("Category", category_options)
    with col2:
        amount = st.number_input("Amount (₹)", min_value=0.0, step=0.1)
        description = st.text_input("Description")
    
    date = st.date_input("Date", value=datetime.today())
    
    if st.button("💾 Save Transaction", type="primary"):
        if amount > 0 and description.strip():
            new_entry = {
                "Date": date.strftime("%Y-%m-%d"),
                "Type": trans_type,
                "Category": category,
                "Amount": amount,
                "Description": description
            }
            new_df = pd.DataFrame([new_entry])
            st.session_state.df = pd.concat([st.session_state.df, new_df], ignore_index=True)
            save_user_data(st.session_state.username)
            
            st.success(f"✅ {trans_type} of ₹{amount:,.2f} added successfully!")
            st.rerun()
        else:
            st.error("Please enter valid amount and description.")

# ====================== DASHBOARD ======================
elif page == "📋 Dashboard":
    st.subheader("📋 Dashboard Overview")
    df = st.session_state.df.copy()
    
    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"])
        current_month = datetime.now().strftime("%Y-%m")
        monthly_exp = df[(df["Type"] == "Expense") & 
                        (df["Date"].dt.strftime("%Y-%m") == current_month)]["Amount"].sum()
        
        total_income = df[df["Type"] == "Income"]["Amount"].sum()
        total_expense = df[df["Type"] == "Expense"]["Amount"].sum()
        balance = total_income - total_expense
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Income", f"₹{total_income:,.2f}")
        col2.metric("Total Expenses", f"₹{total_expense:,.2f}")
        col3.metric("Current Balance", f"₹{balance:,.2f}")
        col4.metric("This Month Expense", f"₹{monthly_exp:,.2f}")
        
        if monthly_exp > st.session_state.monthly_budget:
            st.error(f"⚠️ **Budget Exceeded!** Spent ₹{monthly_exp:,.2f} (Budget: ₹{st.session_state.monthly_budget:,})")
        else:
            st.success(f"✅ Remaining Budget: ₹{st.session_state.monthly_budget - monthly_exp:,.2f}")
        
        st.subheader("Recent Transactions")
        st.dataframe(df.sort_values("Date", ascending=False).head(10), use_container_width=True)
    else:
        st.info("No transactions yet. Add some from the 'Add Transaction' page.")

# ====================== INSIGHTS (Smart Insights + Prediction + Export) ======================
elif page == "📈 Insights":
    st.subheader("📈 Smart Insights & Predictions")
    
    df = st.session_state.df.copy()
    
    if df.empty:
        st.warning("No transactions available. Add some to see insights!")
    else:
        df["Date"] = pd.to_datetime(df["Date"])
        
        # Smart Insights
        st.markdown("### 💡 Smart Insights")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            expense_df = df[df["Type"] == "Expense"]
            if not expense_df.empty:
                highest_cat = expense_df.groupby("Category")["Amount"].sum().idxmax()
                highest_amt = expense_df.groupby("Category")["Amount"].sum().max()
                st.metric("Highest Spending Category", highest_cat, f"₹{highest_amt:,.2f}")
        
        with col2:
            if len(df) > 1:
                total_days = (df["Date"].max() - df["Date"].min()).days + 1
                avg_daily = expense_df["Amount"].sum() / total_days
                st.metric("Average Daily Spending", f"₹{avg_daily:,.2f}")
            else:
                st.metric("Average Daily Spending", "₹0.00")
        
        with col3:
            current_month = datetime.now().strftime("%Y-%m")
            monthly_exp = expense_df[expense_df["Date"].dt.strftime("%Y-%m") == current_month]["Amount"].sum()
            if monthly_exp > st.session_state.monthly_budget:
                st.error("⚠️ Budget Exceeded This Month!")
            else:
                st.success("✅ Budget On Track")
        
        # Expense Prediction
        st.markdown("### 🔮 Next Month Expense Prediction")
        df["Month"] = df["Date"].dt.strftime("%Y-%m")
        monthly_expenses = df[df["Type"] == "Expense"].groupby("Month")["Amount"].sum()
        
        if len(monthly_expenses) >= 2:
            avg_monthly = monthly_expenses.mean()
            last_month = monthly_expenses.iloc[-1]
            predicted = avg_monthly * 1.05  # 5% growth assumption
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Average Monthly Expense", f"₹{avg_monthly:,.2f}")
            with col2:
                st.metric("Predicted Next Month", 
                         f"₹{predicted:,.2f}",
                         delta=f"{((predicted - last_month)/last_month * 100):+.1f}%")
            
            st.caption("Prediction based on past monthly average with 5% growth factor.")
        else:
            st.info("Add transactions for at least 2 months to see prediction.")
        
        # Export Report
        st.markdown("### 📤 Export Report")
        csv = df.to_csv(index=False)
        st.download_button(
            label="⬇️ Download Full Expense Report (CSV)",
            data=csv,
            file_name=f"Expense_Report_{st.session_state.username}_{datetime.now().strftime('%Y-%m-%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )

# ====================== PLACEHOLDERS FOR OTHER PAGES ======================
elif page == "📊 Visualizations":
    st.subheader("📊 Visualizations")
    st.info("Visualizations page coming soon... (You can add charts here later)")

elif page == "📜 Transaction History":
    st.subheader("📜 All Transactions")
    if not st.session_state.df.empty:
        df_display = st.session_state.df.copy()
        df_display["Date"] = pd.to_datetime(df_display["Date"]).dt.strftime("%Y-%m-%d")
        st.dataframe(df_display.sort_values("Date", ascending=False), use_container_width=True)
    else:
        st.info("No transactions found.")

# ====================== FOOTER ======================
st.sidebar.caption("Expense Tracker Pro v2.3 | Made with ❤️ using Streamlit")

# Auto Save
if st.session_state.username:
    save_user_data(st.session_state.username)
