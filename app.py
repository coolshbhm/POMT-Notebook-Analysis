
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Set Page Configuration
st.set_page_config(
    page_title="POMT Notebook Analysis Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Cleaned Data
@st.cache_data
def load_data():
    df = pd.read_csv('cleaned_pomt_notebook_analysis.csv')
    return df

df = load_data()

# Sidebar - Dashboard Header
st.sidebar.title("POMT Dashboard Filters")
st.sidebar.write("Customize your view of the notebook audit results.")

# Multi-select filters with default selection as all
grades = sorted(df['Grade'].unique().tolist())
selected_grades = st.sidebar.multiselect("Select Grade(s)", grades, default=grades)

sections = sorted(df['Section'].unique().tolist())
selected_sections = st.sidebar.multiselect("Select Section(s)", sections, default=sections)

subjects = sorted(df['Subject'].unique().tolist())
selected_subjects = st.sidebar.multiselect("Select Subject(s)", subjects, default=subjects)

# Filter the dataset dynamically
filtered_df = df[
    (df['Grade'].isin(selected_grades)) &
    (df['Section'].isin(selected_sections)) &
    (df['Subject'].isin(selected_subjects))
]

# Main Dashboard Header
st.title("📝 POMT Notebook Analysis Dashboard")
st.markdown("An interactive executive platform analyzing school notebook collection compliance, quality, and performance.")

if filtered_df.empty:
    st.warning("No data matches the selected filters. Please expand your selections in the sidebar.")
else:
    # Define Tabs
    tab_summary, tab_grade, tab_section, tab_subject = st.tabs([
        "📊 Executive Summary", 
        "🏫 Grade Analysis", 
        "🧩 Section Analysis", 
        "📚 Subject Analysis"
    ])

    # ------------------ TAB 1: EXECUTIVE SUMMARY ------------------
    with tab_summary:
        st.subheader("Key Performance Indicators (KPIs)")
        
        # Compute Aggregated KPIs
        total_collected = filtered_df['Notebooks Collected'].sum()
        total_strength = filtered_df['Total Strength'].sum()
        collection_rate = (total_collected / total_strength) * 100 if total_strength > 0 else 0
        avg_handwriting = filtered_df['Handwriting'].mean() * 100
        avg_presentation = filtered_df['Presentation Quality'].mean() * 100
        avg_compliance = filtered_df['Split-Up Compliance'].mean() * 100
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Notebooks Collected / Total Strength", f"{total_collected:,} / {total_strength:,}", f"{collection_rate:.1f}% Collection")
            
        with col2:
            st.metric("Average Handwriting", f"{avg_handwriting:.1f}%", "Target: >80%")
            
        with col3:
            st.metric("Presentation Quality", f"{avg_presentation:.1f}%", "Target: >80%")
            
        with col4:
            st.metric("Split-Up Compliance", f"{avg_compliance:.1f}%", "Needs Improvement", delta_color="inverse")
            
        st.markdown("--- ")
        
        # Key Insights & Recommendations
        st.subheader("📌 Executive Insights & Key Recommendations")
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.markdown("""
            ### 🔍 Key Findings
            * **Averages at a Glance:** While general **Presentation Quality** sits reasonably at **65.2%**, **Handwriting Quality** (averaging **48.0%**) and **Split-Up Compliance** (averaging **59.4%**) represent severe operational deficits.
            * **Early Education Advantage:** Foundational years (Nursery, K1, K2) exhibit exceptionally high compliance levels (above **85%** across all dimensions), which sharply degrades from Standard 1 onward.
            * **High School Drop-off:** Standard 10 and 12 display critically low Handwriting Quality (falling below **35%**). This highlights potential pressure to complete syllabi rapidly at the expense of meticulous presentation standards.
            """)
            
        with col_right:
            st.markdown("""
            ### 💡 Tactical Recommendations
            1. **Enforce Standardization Protocols:** Institute regular school-wide handwriting and page-layout checks starting from STD-1 to ensure quality practices learned in Kindergarten carry through higher grades.
            2. **Synergy of Curriculum Planners:** Revise curriculum pacing guides where Split-Up Compliance scores drop. The low compliance in STEM subjects suggests content overloads that require administrative pacing support.
            3. **Section Calibration Workshops:** Coordinate section-level alignment meetings for sections like *IOTA* to benchmark and replicate practices from higher-performing sections like *ZETA*.
            """)

    # ------------------ TAB 2: GRADE ANALYSIS ------------------
    with tab_grade:
        st.subheader("Grade-wise Quality and Compliance Trends")
        
        grade_agg = filtered_df.groupby('Grade').agg({
            'Handwriting': 'mean',
            'Presentation Quality': 'mean',
            'Split-Up Compliance': 'mean'
        }).reset_index()
        
        # Pivot/Melt for Plotly
        grade_melted = grade_agg.melt(id_vars='Grade', value_vars=['Handwriting', 'Presentation Quality', 'Split-Up Compliance'],
                                      var_name='Metric', value_name='Score')
        grade_melted['Score'] = grade_melted['Score'] * 100
        
        fig_grade = px.bar(
            grade_melted, 
            x='Grade', 
            y='Score', 
            color='Metric', 
            barmode='group',
            title="Performance Metrics Across Grades",
            labels={'Score': 'Score (%)', 'Grade': 'Grade Level'},
            color_discrete_sequence=['#1F4E78', '#2E75B6', '#BDD7EE']
        )
        fig_grade.update_layout(yaxis_ticksuffix="%", hovermode="x unified", legend_title_text='')
        st.plotly_chart(fig_grade, use_container_width=True)

    # ------------------ TAB 3: SECTION ANALYSIS ------------------
    with tab_section:
        st.subheader("Section-wise Performance Benchmark")
        
        sect_agg = filtered_df.groupby('Section').agg({
            'Handwriting': 'mean',
            'Presentation Quality': 'mean',
            'Split-Up Compliance': 'mean'
        }).reset_index()
        
        sect_melted = sect_agg.melt(id_vars='Section', value_vars=['Handwriting', 'Presentation Quality', 'Split-Up Compliance'],
                                     var_name='Metric', value_name='Score')
        sect_melted['Score'] = sect_melted['Score'] * 100
        
        fig_sect = px.bar(
            sect_melted, 
            x='Section', 
            y='Score', 
            color='Metric', 
            barmode='group',
            title="Performance Metrics Across Sections",
            labels={'Score': 'Score (%)', 'Section': 'Section Name'},
            color_discrete_sequence=['#1F4E78', '#2E75B6', '#BDD7EE']
        )
        fig_sect.update_layout(yaxis_ticksuffix="%", hovermode="x unified", legend_title_text='')
        st.plotly_chart(fig_sect, use_container_width=True)

    # ------------------ TAB 4: SUBJECT ANALYSIS ------------------
    with tab_subject:
        st.subheader("Subject-wise Performance Benchmarking")
        
        sub_agg = filtered_df.groupby('Subject').agg({
            'Handwriting': 'mean',
            'Presentation Quality': 'mean',
            'Split-Up Compliance': 'mean'
        }).reset_index().sort_values(by='Split-Up Compliance', ascending=False)
        
        sub_melted = sub_agg.melt(id_vars='Subject', value_vars=['Handwriting', 'Presentation Quality', 'Split-Up Compliance'],
                                    var_name='Metric', value_name='Score')
        sub_melted['Score'] = sub_melted['Score'] * 100
        
        fig_sub = px.bar(
            sub_melted, 
            x='Subject', 
            y='Score', 
            color='Metric', 
            barmode='group',
            title="Performance Metrics Across Subjects (Sorted by Split-Up Compliance)",
            labels={'Score': 'Score (%)', 'Subject': 'Subject Area'},
            color_discrete_sequence=['#1F4E78', '#2E75B6', '#BDD7EE']
        )
        fig_sub.update_layout(yaxis_ticksuffix="%", hovermode="x unified", legend_title_text='')
        st.plotly_chart(fig_sub, use_container_width=True)
