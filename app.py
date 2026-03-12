import streamlit as st
import pandas as pd
import time
from datetime import datetime, timedelta
import json
import os
from pathlib import Path

# Page Configuration
st.set_page_config(
    page_title="Professional English Speaking Trainer",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Professional English Speaking Trainer v1.0"
    }
)

# Custom CSS
st.markdown("""
    <style>
    .main-title {
        text-align: center;
        color: #1E88E5;
        font-size: 2.5em;
        margin-bottom: 10px;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.2em;
        margin-bottom: 30px;
    }
    .block-header {
        background-color: #E3F2FD;
        padding: 10px;
        border-radius: 5px;
        border-left: 4px solid #1E88E5;
    }
    .progress-text {
        font-size: 1.1em;
        font-weight: bold;
        color: #1E88E5;
    }
    .metric-card {
        background-color: #F5F5F5;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Title and Description
st.markdown('<h1 class="main-title">🎯 Professional English Speaking Trainer</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Master professional English conversation for Tech Professionals</p>', unsafe_allow_html=True)

# Data Path
csv_path = "data/English_Professional_Training_Full.csv"

# Load Data
@st.cache_data
def load_data():
    """Load training data from CSV"""
    if not os.path.exists(csv_path):
        st.error(f"❌ File not found: {csv_path}")
        st.info("Please ensure the CSV file exists in the data folder")
        return None
    return pd.read_csv(csv_path)

df = load_data()

if df is None:
    st.stop()

# Initialize Session State
if 'checklist' not in st.session_state:
    st.session_state.checklist = {}

if 'start_times' not in st.session_state:
    st.session_state.start_times = {}

if 'user_data' not in st.session_state:
    st.session_state.user_data = {}

# Sidebar - User Profile
st.sidebar.title("👤 Your Profile")
user_name = st.sidebar.text_input("Enter your name:", value="Professional")

st.sidebar.markdown("---")
st.sidebar.title("📊 Training Options")

# Day Selection
max_days = df['Day'].max() if 'Day' in df.columns else 42
current_day = st.sidebar.slider(
    "Select Training Day",
    min_value=1,
    max_value=int(max_days),
    value=1,
    step=1
)

# Filter data by day
df_day = df[df['Day'] == current_day].reset_index(drop=True)

if df_day.empty:
    st.error(f"❌ No training data found for Day {current_day}")
    st.stop()

# Display Day Info
st.sidebar.markdown("---")
col1, col2 = st.sidebar.columns(2)
with col1:
    st.metric("📅 Current Day", current_day)
with col2:
    st.metric("📝 Total Phrases", len(df_day))

# Main Content Area
st.markdown("---")

# Get unique blocks
blocks = df_day['Block'].unique() if 'Block' in df_day.columns else ['Meeting', 'Technical', 'Small Talk']

# Statistics tracking
total_phrases_day = len(df_day)
completed_phrases = 0

# Function to display training block
def display_block(block_name):
    """Display training block with phrases and tracking"""
    df_block = df_day[df_day['Block'] == block_name].reset_index(drop=True)
    
    if df_block.empty:
        return 0, 0
    
    with st.container():
        st.markdown(f'<div class="block-header"><h3>📚 {block_name} Block</h3></div>', unsafe_allow_html=True)
        
        total_block = len(df_block)
        completed_block = 0
        total_time_block = 0
        
        for idx, row in df_block.iterrows():
            # Get phrase from dataframe
            phrase = row.get('Example', '') or row.get('Filled Example', '') or row.get('Phrase', '')
            
            # Create unique key for this phrase
            key = f"{block_name}_{idx}_{current_day}"
            
            # Initialize timer for this phrase
            if key not in st.session_state.start_times:
                st.session_state.start_times[key] = None
            
            # Create columns for better layout
            col1, col2 = st.columns([0.1, 0.9])
            
            with col1:
                # Checkbox for completion
                checkbox = st.checkbox(
                    "✓",
                    key=key,
                    label_visibility="collapsed"
                )
            
            with col2:
                # Display phrase with better formatting
                if checkbox:
                    st.markdown(f"<span style='color: green; text-decoration: line-through;'>{phrase}</span>", unsafe_allow_html=True)
                    if st.session_state.start_times[key] is None:
                        st.session_state.start_times[key] = time.time()
                else:
                    st.markdown(f"<span>{phrase}</span>", unsafe_allow_html=True)
            
            # Update tracking
            st.session_state.checklist[key] = checkbox
            if checkbox:
                completed_block += 1
                if st.session_state.start_times[key]:
                    total_time_block = time.time() - st.session_state.start_times[key]
        
        # Block Summary
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("✅ Completed", f"{completed_block}/{total_block}")
        
        with col2:
            completion_rate = int((completed_block / total_block * 100)) if total_block > 0 else 0
            st.metric("📊 Progress", f"{completion_rate}%")
        
        with col3:
            if completed_block > 0 and st.session_state.start_times:
                st.metric("⏱️ Time Spent", f"{int(total_time_block)}s")
        
        st.progress(completed_block / total_block if total_block > 0 else 0)
        
        return completed_block, total_block

# Display all training blocks
col1, col2, col3 = st.columns(3)

block_results = {}
total_completed = 0
total_block_count = 0

for i, block in enumerate(blocks):
    completed, total = display_block(block)
    block_results[block] = (completed, total)
    total_completed += completed
    total_block_count += total
    
    if i % 3 == 0 and i > 0:
        col1, col2, col3 = st.columns(3)

st.markdown("---")

# Daily Progress Summary
st.subheader("📈 Daily Progress Summary")

# Create metrics in columns
metric_col1, metric_col2, metric_col3 = st.columns(3)

with metric_col1:
    st.metric(
        "Total Completed",
        total_completed,
        f"{int(total_completed)}/{total_block_count}"
    )

with metric_col2:
    completion_percentage = int((total_completed / total_block_count * 100)) if total_block_count > 0 else 0
    st.metric("Completion Rate", f"{completion_percentage}%")

with metric_col3:
    status = "🎉 Great job!" if completion_percentage == 100 else "💪 Keep going!"
    st.metric("Status", status)

# Overall progress bar
st.progress(total_completed / total_block_count if total_block_count > 0 else 0)

# Tips Section
st.markdown("---")
st.subheader("💡 Speaking Tips")

tips = """
**Proven Techniques to Improve Your English Speaking:**

1. **The 2-Second Rule** 🕐
   - Wait 2 seconds before speaking each phrase
   - This helps your brain process the English
   - Practice natural thinking speed

2. **Record Yourself** 🎤
   - Use your phone or computer to record
   - Listen to your pronunciation
   - Compare with native speakers

3. **Speak Out Loud** 🗣️
   - Don't just read silently
   - Pronounce every word clearly
   - Record audio to track improvements

4. **Daily Consistency** 📅
   - Complete all blocks every day
   - 30 minutes minimum per session
   - Track your 42-day journey

5. **Focus on Fluency** ⚡
   - Speed comes with repetition
   - Accuracy improves naturally
   - Confidence builds over time

6. **Professional Context** 💼
   - Practice in realistic scenarios
   - Use these phrases in real meetings
   - Apply vocabulary to your work

**Complete 42 days of training to unlock professional English speaking!**
"""

st.info(tips)

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("Professional English Speaking Trainer v1.0")
with col2:
    st.caption(f"Current Date: {datetime.now().strftime('%Y-%m-%d')}")
with col3:
    st.caption(f"Progress Saved: {user_name}")