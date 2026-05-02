import streamlit as st
import pandas as pd

# --- TAX CALCULATION LOGIC ---
def calculate_income_tax(gross_income, age, standard_deduction, regime='new', deductions=0):
    taxable_income = max(0, gross_income - standard_deduction - deductions)
    tax = 0

    if regime == 'new':
        # FY 2026-27 Slabs (New Regime)
        slabs = [
            (400000, 0.00), (800000, 0.05), (1200000, 0.10),
            (1600000, 0.15), (2000000, 0.20), (2400000, 0.25), (float('inf'), 0.30)
        ]
        prev_limit = 0
        for limit, rate in slabs:
            if taxable_income > prev_limit:
                taxable_amount = min(taxable_income, limit) - prev_limit
                tax += taxable_amount * rate
                prev_limit = limit
        
        if taxable_income <= 1200000: # Rebate
            tax = 0
            
    else: # Old Regime
        slabs = [(250000, 0.00), (500000, 0.05), (1000000, 0.20), (float('inf'), 0.30)]
        prev_limit = 0
        for limit, rate in slabs:
            if taxable_income > prev_limit:
                taxable_amount = min(taxable_income, limit) - prev_limit
                tax += taxable_amount * rate
                prev_limit = limit
        if taxable_income <= 500000:
            tax = 0

    return round(tax * 1.04, 2) # Adding 4% Cess

# --- STREAMLIT UI ---
st.set_page_config(page_title="Dhan-Logic : Finance AI Optimizer System", layout="wide")

st.title("💰Dhan-Logic : Personal Finance & Tax Optimizer (FY 2026-27)")
st.markdown("Run this system on your **Localhost** to manage payments and save tax.")

# Sidebar for User Inputs
st.sidebar.header("User Financial Profile")
income = st.sidebar.number_input("Annual Gross Income (₹)", min_value=0, value=1500000, step=50000)
expenses = st.sidebar.number_input("Annual Expenses (₹)", min_value=0, value=400000)
loan = st.sidebar.number_input("Annual Loan EMIs (₹)", min_value=0, value=200000)
age = st.sidebar.slider("Your Age", 18, 100, 30)
goal = st.sidebar.number_input("Annual Savings Goal (₹)", min_value=0, value=500000)

# Calculations
tax_new = calculate_income_tax(income, age, 75000, 'new')
tax_old = calculate_income_tax(income, age, 50000, 'old', deductions=175000) # Assuming 80C + 80D
best_tax = min(tax_new, tax_old)
surplus = income - expenses - loan - best_tax

# Layout Columns
col1, col2, col3 = st.columns(3)
col1.metric("Recommended Regime", "New" if tax_new <= tax_old else "Old")
col2.metric("Annual Tax Liability", f"₹{best_tax}")
col3.metric("Monthly Surplus", f"₹{round(surplus/12, 2)}")

st.divider()

# Action Plan Section[cite: 1]
st.subheader("🚀 Smart Investment Guidance")
if surplus > 0:
    st.success(f"You have a surplus of ₹{round(surplus, 2)} for the year.")
    if age < 40:
        st.write("✅ **Equity & Mutual Funds:** Focus on growth assets given your age[cite: 1].")
    st.write("✅ **PPF (Public Provident Fund):** Invest up to ₹1.5L for safe, tax-free returns[cite: 1].")
    
    if surplus < goal:
        st.warning(f"Note: You are ₹{round(goal - surplus, 2)} short of your desired savings goal.")
else:
    st.error("⚠️ Alert: Expenses exceed income. Prioritize debt consolidation[cite: 1].")

# Visual Chart
st.subheader("Budget Allocation")
chart_data = pd.DataFrame({
    'Category': ['Tax', 'Expenses', 'Loans', 'Surplus'],
    'Amount': [best_tax, expenses, loan, max(0, surplus)]
})
st.bar_chart(data=chart_data, x='Category', y='Amount')