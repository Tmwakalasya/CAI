# File: app.py

import sys
from pathlib import Path

# --- FIX: Add project root to Python's path ---
# This ensures that Python can find the 'src' folder
sys.path.append(str(Path(__file__).resolve().parent))
# -----------------------------------------------

import streamlit as st
import pandas as pd
import csv

# Import your backend functions
from src.preprocessing import cleaner
from src.algorithms import apriori, Eclat

# --- Page Configuration ---
st.set_page_config(
    page_title="Supermarket Association Rule Mining",
    page_icon="🛒",
    layout="wide"
)

# --- File Paths ---
DATA_DIR = Path("data")
PRODUCTS_FILE = DATA_DIR / "products.csv"
SAMPLE_TRANSACTIONS_FILE = DATA_DIR / "sample_transactions.csv"

# --- Helper Functions ---

@st.cache_data
def load_product_list(product_file_path):
    """Loads product names from products.csv for the UI."""
    try:
        with open(product_file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            # Use title case for display
            return sorted([row['product_name'].title() for row in reader if row.get('product_name')])
    except FileNotFoundError:
        st.error(f"Fatal Error: {product_file_path} not found.")
        return []

@st.cache_data
def load_sample_transactions(sample_file_path):
    """Loads raw transactions from sample_transactions.csv."""
    try:
        with open(sample_file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            return [row['items'] for row in reader if 'items' in row]
    except FileNotFoundError:
        st.error(f"Error: {sample_file_path} not found.")
        return []

def get_strength_label(confidence: float) -> str:
    """Returns a user-friendly strength label."""
    if confidence >= 0.75:
        return "💪 Strong"
    elif confidence >= 0.50:
        return "👍 Moderate"
    else:
        return "Slight"

# --- Session State Initialization ---
# This holds all the data for the app
if "manual_transactions" not in st.session_state:
    st.session_state.manual_transactions = [] # List of raw item strings
if "current_cart" not in st.session_state:
    st.session_state.current_cart = set() # Set of items in cart
if "all_transactions" not in st.session_state:
    st.session_state.all_transactions = [] # List of all raw item strings
if "cleaned_transactions" not in st.session_state:
    st.session_state.cleaned_transactions = [] # List of frozensets
if "preprocessing_report" not in st.session_state:
    st.session_state.preprocessing_report = ""
if "mining_results" not in st.session_state:
    st.session_state.mining_results = None # Will store rules, perf, etc.
if "all_products" not in st.session_state:
    st.session_state.all_products = [] # List of unique, cleaned product names


# --- Load Initial Data ---
PRODUCT_LIST = load_product_list(PRODUCTS_FILE)

# =====================================================================================
# --- UI: Sidebar (Data Input) ---
# =====================================================================================
st.sidebar.title("🛒 Supermarket Simulation")

st.sidebar.header("1. Create Transactions")
st.sidebar.write("Click items to add to cart, then add the transaction.")

# Display current cart
cart_display = ", ".join(st.session_state.current_cart) if st.session_state.current_cart else "Empty"
st.sidebar.info(f"**Current Cart:** {cart_display}")

# Add to Cart / Clear Cart Buttons
col1, col2 = st.sidebar.columns(2)
if col1.button("Add Transaction to List", use_container_width=True, type="primary"):
    if st.session_state.current_cart:
        new_transaction = ",".join(st.session_state.current_cart)
        st.session_state.manual_transactions.append(new_transaction)
        st.session_state.all_transactions.append(new_transaction)
        st.session_state.current_cart = set() # Clear cart
        st.sidebar.success("Transaction added!")
        st.rerun()

if col2.button("Clear Cart", use_container_width=True):
    st.session_state.current_cart = set()
    st.rerun()

# Product Buttons
st.sidebar.subheader("Products")
cols = st.sidebar.columns(4)
for i, product in enumerate(PRODUCT_LIST):
    if cols[i % 4].button(product, use_container_width=True):
        st.session_state.current_cart.add(product) # Will handle standardization later
        st.rerun()

st.sidebar.divider()

# --- CSV Data Import ---
st.sidebar.header("2. Import Data")
uploaded_file = st.sidebar.file_uploader("Upload a CSV file", type=["csv"])

if st.sidebar.button("Load Data from Upload", use_container_width=True):
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            if 'items' not in df.columns:
                st.sidebar.error("CSV must have an 'items' column.")
            else:
                raw_txns = df['items'].dropna().astype(str).tolist()
                st.session_state.all_transactions.extend(raw_txns)
                st.sidebar.success(f"Added {len(raw_txns)} transactions from file.")
        except Exception as e:
            st.sidebar.error(f"Error reading file: {e}")

if st.sidebar.button("Load Sample Data (sample_transactions.csv)", use_container_width=True):
    sample_txns = load_sample_transactions(SAMPLE_TRANSACTIONS_FILE)
    st.session_state.all_transactions.extend(sample_txns)
    st.sidebar.success(f"Loaded {len(sample_txns)} sample transactions.")

# =====================================================================================
# --- UI: Main Page ---
# =====================================================================================

st.title("🛍️ Interactive Supermarket Association Rule Mining")

# --- Section 1: Data & Preprocessing ---
st.header("1. Data & Preprocessing")

col1, col2 = st.columns([1, 1])

# Column 1: Raw Data
with col1:
    st.subheader("All Raw Transactions")
    if not st.session_state.all_transactions:
        st.info("No transactions loaded. Add manually or import from the sidebar.")
    else:
        st.dataframe(st.session_state.all_transactions, height=200, use_container_width=True, column_config={"value": "Items"})

    if st.button("Run Preprocessing", type="primary", use_container_width=True):
        if st.session_state.all_transactions:
            with st.spinner("Cleaning data..."):
                report, cleaned, all_products = cleaner.run_preprocessing(
                    st.session_state.all_transactions,
                    PRODUCTS_FILE
                )
                st.session_state.preprocessing_report = report
                st.session_state.cleaned_transactions = cleaned
                st.session_state.all_products = sorted(list(all_products))
        else:
            st.warning("Please load transactions before preprocessing.")

# Column 2: Cleaned Data & Report
with col2:
    st.subheader("Preprocessing Report")
    if st.session_state.preprocessing_report:
        st.text(st.session_state.preprocessing_report)
    else:
        st.info("Run preprocessing to see the report.")

st.subheader("Cleaned, Valid Transactions")
if st.session_state.cleaned_transactions:
    # Convert list of frozensets back to strings for display
    display_data = [", ".join(sorted(list(t))) for t in st.session_state.cleaned_transactions]
    st.dataframe(display_data, height=200, use_container_width=True, column_config={"value": "Items"})
else:
    st.info("No cleaned transactions yet.")

st.divider()

# --- Section 2: Association Rule Mining ---
st.header("2. ⛏️ Association Rule Mining")

if not st.session_state.cleaned_transactions:
    st.warning("You must run preprocessing before you can mine for rules.")
else:
    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Mining Parameters")
        min_support = st.slider(
            "Minimum Support",
            min_value=0.01,
            max_value=1.0,
            value=0.05,  # Lower default for better results
            step=0.01,
            format="%.2f"
        )
        min_confidence = st.slider(
            "Minimum Confidence",
            min_value=0.01,
            max_value=1.0,
            value=0.2, # Lower default for better results
            step=0.01,
            format="%.2f"
        )

        if st.button("Run Mining Algorithms", type="primary", use_container_width=True):
            with st.spinner("Running Apriori..."):
                apriori_perf, apriori_rules, support_data = apriori.run_apriori(
                    st.session_state.cleaned_transactions,
                    min_support,
                    min_confidence
                )
            with st.spinner("Running Eclat..."):
                eclat_perf, _ = Eclat.run_eclat(
                    st.session_state.cleaned_transactions,
                    min_support,
                    min_confidence
                )

            # Store results
            st.session_state.mining_results = {
                "apriori_perf": apriori_perf,
                "eclat_perf": eclat_perf,
                "rules": apriori_rules,
                "support_data": support_data # For query system
            }
            st.success("Mining complete!")

    with col2:
        st.subheader("Performance Comparison")
        if st.session_state.mining_results:
            perf_data = {
                "Algorithm": ["Apriori", "Eclat"],
                "Runtime (ms)": [
                    f"{st.session_state.mining_results['apriori_perf']['runtime_ms']:.2f}",
                    f"{st.session_state.mining_results['eclat_perf']['runtime_ms']:.2f}"
                ],
                "Rules Generated": [
                    st.session_state.mining_results['apriori_perf']['rules_generated'],
                    st.session_state.mining_results['eclat_perf']['rules_generated']
                ]
            }
            st.dataframe(pd.DataFrame(perf_data), use_container_width=True, hide_index=True)
        else:
            st.info("Run mining to see performance.")

st.divider()

# --- Section 3: Interactive Recommendations ---
st.header("3. 💡 Interactive Recommendations")

if not st.session_state.mining_results:
    st.info("Run mining to generate recommendations.")
else:
    # Filter rules for user-friendly query (single item -> X)
    query_rules = {}
    for (ant, con, conf, sup) in st.session_state.mining_results['rules']:
        if ',' not in ant: # Antecedent is a single item
            if ant not in query_rules:
                query_rules[ant] = []
            query_rules[ant].append((con, conf))

    # Sort rules for each item by confidence
    for item in query_rules:
        query_rules[item].sort(key=lambda x: x[1], reverse=True)

    # --- UI for Query ---
    query_item = st.selectbox(
        "Select a product to see recommendations:",
        options=st.session_state.all_products,
        format_func=lambda x: x.title(), # Show 'Milk' instead of 'milk'
        index=None,
        placeholder="Choose an item..."
    )

    if query_item:
        st.subheader(f"Customers who bought {query_item.title()} also bought...")

        if query_item in query_rules:
            recommendations = query_rules[query_item]

            cols = st.columns(3)
            for i, (consequent, confidence) in enumerate(recommendations[:3]): # Show top 3
                with cols[i % 3]:
                    st.metric(
                        label=consequent.title(),
                        value=f"{confidence:.0%} of the time",
                        delta=get_strength_label(confidence)
                    )

            # --- Business Recommendation ---
            st.subheader("📈 Business Recommendation")
            top_item = recommendations[0][0].title()
            rec_text = f"**Recommendation:** Consider placing **{top_item}** near **{query_item.title()}** in the store layout.\n"
            rec_text += f"**Potential Bundle:** {query_item.title()} + {top_item}"
            if len(recommendations) > 1:
                rec_text += f" + {recommendations[1][0].title()}"
            st.success(rec_text)

        else:
            st.warning(f"No strong associations found for {query_item.title()} with the current settings.")