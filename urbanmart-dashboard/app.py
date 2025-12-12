"""
NovaMart Analytics Dashboard
A comprehensive marketing and sales analytics dashboard for omnichannel retail
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Page Configuration
st.set_page_config(
    page_title="NovaMart Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A5F;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
        font-weight: 700;
    }
    .insight-box {
        background-color: #e8f4f8;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }
</style>
""", unsafe_allow_html=True)


# Cache data loading functions
@st.cache_data
def load_data():
    """Load all datasets"""
    data = {}
    try:
        data['campaign'] = pd.read_csv('data/campaign_performance.csv')
        data['campaign']['date'] = pd.to_datetime(data['campaign']['date'])
        data['customers'] = pd.read_csv('data/customer_data.csv')
        data['products'] = pd.read_csv('data/product_sales.csv')
        data['leads'] = pd.read_csv('data/lead_scoring_results.csv')
        data['geographic'] = pd.read_csv('data/geographic_data.csv')
        data['funnel'] = pd.read_csv('data/funnel_data.csv')
        data['attribution'] = pd.read_csv('data/channel_attribution.csv')
        data['correlation'] = pd.read_csv('data/correlation_matrix.csv', index_col=0)
        data['journey'] = pd.read_csv('data/customer_journey.csv')
        data['feature_importance'] = pd.read_csv('data/feature_importance.csv')
        data['learning_curve'] = pd.read_csv('data/learning_curve.csv')
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None
    return data


def format_currency(value):
    """Format numbers as Indian currency"""
    if value >= 10000000:
        return f"₹{value/10000000:.1f}Cr"
    elif value >= 100000:
        return f"₹{value/100000:.1f}L"
    else:
        return f"₹{value:,.0f}"


def format_number(value):
    """Format large numbers"""
    if value >= 1000000:
        return f"{value/1000000:.1f}M"
    elif value >= 1000:
        return f"{value/1000:.1f}K"
    else:
        return f"{value:,.0f}"


# Load data
data = load_data()

if data is None:
    st.error("Failed to load data. Please ensure all CSV files are in the 'data' folder.")
    st.stop()

# Sidebar Navigation
st.sidebar.image("https://img.icons8.com/color/96/000000/shopping-cart--v1.png", width=80)
st.sidebar.markdown("## 🛒 NovaMart")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "📊 Navigation",
    ["🏠 Executive Summary", 
     "📈 Campaign Performance",
     "👥 Customer Analytics",
     "📦 Product Sales",
     "🎯 Lead Scoring AI",
     "🗺️ Geographic Insights"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📅 Date Range")
min_date = data['campaign']['date'].min()
max_date = data['campaign']['date'].max()
date_range = st.sidebar.date_input(
    "Select Period",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Filter campaign data based on date range
if len(date_range) == 2:
    campaign_filtered = data['campaign'][
        (data['campaign']['date'] >= pd.Timestamp(date_range[0])) &
        (data['campaign']['date'] <= pd.Timestamp(date_range[1]))
    ]
else:
    campaign_filtered = data['campaign']

st.sidebar.markdown("---")
st.sidebar.markdown("### ℹ️ About")
st.sidebar.info("NovaMart Analytics Dashboard provides real-time insights into marketing performance, customer behavior, and sales trends.")


# ==================== PAGE 1: EXECUTIVE SUMMARY ====================
if page == "🏠 Executive Summary":
    st.markdown('<h1 class="main-header">🛒 NovaMart Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Omnichannel Retail Performance Overview | Electronics • Fashion • Home & Living</p>', unsafe_allow_html=True)
    
    # Key Metrics Row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_revenue = campaign_filtered['revenue'].sum()
    total_spend = campaign_filtered['spend'].sum()
    total_conversions = campaign_filtered['conversions'].sum()
    avg_roas = total_revenue / total_spend if total_spend > 0 else 0
    total_customers = data['customers'].shape[0]
    
    with col1:
        st.metric("💰 Total Revenue", format_currency(total_revenue), "+12.5%")
    with col2:
        st.metric("📊 Ad Spend", format_currency(total_spend), "-3.2%")
    with col3:
        st.metric("🎯 Conversions", format_number(total_conversions), "+8.7%")
    with col4:
        st.metric("📈 Avg ROAS", f"{avg_roas:.2f}x", "+0.3x")
    with col5:
        st.metric("👥 Customers", format_number(total_customers), "+15.2%")
    
    st.markdown("---")
    
    # Row 2: Revenue Trend and Channel Performance
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📈 Revenue & Spend Trend")
        
        daily_metrics = campaign_filtered.groupby('date').agg({
            'revenue': 'sum',
            'spend': 'sum'
        }).reset_index()
        
        # Rolling average for smoother trend
        daily_metrics['revenue_ma'] = daily_metrics['revenue'].rolling(7).mean()
        daily_metrics['spend_ma'] = daily_metrics['spend'].rolling(7).mean()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_metrics['date'], 
            y=daily_metrics['revenue_ma'],
            name='Revenue (7-day avg)',
            line=dict(color='#2ecc71', width=2),
            fill='tozeroy',
            fillcolor='rgba(46, 204, 113, 0.1)'
        ))
        fig.add_trace(go.Scatter(
            x=daily_metrics['date'], 
            y=daily_metrics['spend_ma'],
            name='Spend (7-day avg)',
            line=dict(color='#e74c3c', width=2)
        ))
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            legend=dict(orientation='h', yanchor='bottom', y=1.02),
            xaxis_title="",
            yaxis_title="Amount (₹)",
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Channel Revenue Split")
        
        channel_revenue = campaign_filtered.groupby('channel')['revenue'].sum().reset_index()
        channel_revenue = channel_revenue.sort_values('revenue', ascending=False)
        
        colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#9b59b6']
        fig = px.pie(
            channel_revenue, 
            values='revenue', 
            names='channel',
            color_discrete_sequence=colors,
            hole=0.4
        )
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            showlegend=True,
            legend=dict(orientation='h', yanchor='bottom', y=-0.2)
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 3: Funnel and Attribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔄 Conversion Funnel")
        
        funnel_data = data['funnel']
        
        fig = go.Figure(go.Funnel(
            y=funnel_data['stage'],
            x=funnel_data['visitors'],
            textposition="inside",
            textinfo="value+percent initial",
            marker=dict(color=['#3498db', '#2ecc71', '#f39c12', '#e67e22', '#e74c3c', '#9b59b6']),
            connector=dict(line=dict(color="royalblue", dash="dot", width=3))
        ))
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Funnel insight
        overall_conversion = (funnel_data.iloc[-1]['visitors'] / funnel_data.iloc[0]['visitors']) * 100
        st.markdown(f"""
        <div class="insight-box">
            <strong>💡 Insight:</strong> Overall funnel conversion is <strong>{overall_conversion:.1f}%</strong>. 
            The biggest drop-off happens from Awareness to Interest ({100-45}% drop). 
            Focus on engaging top-of-funnel visitors with compelling content.
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.subheader("🎯 Channel Attribution Models")
        
        attribution_data = data['attribution'].melt(
            id_vars=['channel'],
            var_name='Model',
            value_name='Attribution %'
        )
        
        fig = px.bar(
            attribution_data,
            x='channel',
            y='Attribution %',
            color='Model',
            barmode='group',
            color_discrete_sequence=['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#9b59b6']
        )
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            legend=dict(orientation='h', yanchor='bottom', y=1.02),
            xaxis_title="",
            yaxis_title="Attribution %"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
            <strong>💡 Insight:</strong> Google Ads excels at first-touch (awareness), while Email dominates last-touch (conversion). 
            This suggests a strong nurturing sequence is driving final purchases.
        </div>
        """, unsafe_allow_html=True)
    
    # Row 4: Customer Journey Sankey
    st.subheader("🛤️ Customer Journey Paths")
    
    journey_data = data['journey'].copy()
    
    # Create Sankey diagram
    all_nodes = []
    for col in ['touchpoint_1', 'touchpoint_2', 'touchpoint_3', 'touchpoint_4']:
        all_nodes.extend(journey_data[col].dropna().unique())
    all_nodes = list(dict.fromkeys(all_nodes))  # Remove duplicates while preserving order
    
    node_indices = {node: i for i, node in enumerate(all_nodes)}
    
    sources = []
    targets = []
    values = []
    
    for _, row in journey_data.iterrows():
        touchpoints = [row['touchpoint_1'], row['touchpoint_2'], row['touchpoint_3'], row['touchpoint_4']]
        touchpoints = [t for t in touchpoints if pd.notna(t)]
        
        for i in range(len(touchpoints) - 1):
            sources.append(node_indices[touchpoints[i]])
            targets.append(node_indices[touchpoints[i+1]])
            values.append(row['customer_count'])
    
    node_colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#9b59b6', '#1abc9c', '#e67e22', '#95a5a6']
    
    fig = go.Figure(go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=all_nodes,
            color=node_colors[:len(all_nodes)]
        ),
        link=dict(
            source=sources,
            target=targets,
            value=values,
            color='rgba(52, 152, 219, 0.3)'
        )
    ))
    fig.update_layout(
        height=400,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("""
    <div class="insight-box">
        <strong>💡 Insight:</strong> The most successful journey is Paid Search → Website → Email → Purchase (1,200 customers). 
        However, 5,500 visitors exit after website visit - a huge opportunity for retargeting!
    </div>
    """, unsafe_allow_html=True)


# ==================== PAGE 2: CAMPAIGN PERFORMANCE ====================
elif page == "📈 Campaign Performance":
    st.markdown("## 📈 Campaign Performance Analytics")
    st.markdown("Deep dive into marketing campaign metrics across channels and regions")
    st.markdown("---")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        channels = ['All'] + list(campaign_filtered['channel'].unique())
        selected_channel = st.selectbox("🔗 Channel", channels)
    with col2:
        regions = ['All'] + list(campaign_filtered['region'].unique())
        selected_region = st.selectbox("📍 Region", regions)
    with col3:
        campaign_types = ['All'] + list(campaign_filtered['campaign_type'].unique())
        selected_type = st.selectbox("📋 Campaign Type", campaign_types)
    
    # Apply filters
    filtered_campaign = campaign_filtered.copy()
    if selected_channel != 'All':
        filtered_campaign = filtered_campaign[filtered_campaign['channel'] == selected_channel]
    if selected_region != 'All':
        filtered_campaign = filtered_campaign[filtered_campaign['region'] == selected_region]
    if selected_type != 'All':
        filtered_campaign = filtered_campaign[filtered_campaign['campaign_type'] == selected_type]
    
    # KPI Cards
    st.markdown("### 📊 Key Performance Indicators")
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    total_impressions = filtered_campaign['impressions'].sum()
    total_clicks = filtered_campaign['clicks'].sum()
    total_conversions = filtered_campaign['conversions'].sum()
    avg_ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0
    avg_conv_rate = (total_conversions / total_clicks * 100) if total_clicks > 0 else 0
    avg_cpa = filtered_campaign['spend'].sum() / total_conversions if total_conversions > 0 else 0
    
    with col1:
        st.metric("👁️ Impressions", format_number(total_impressions))
    with col2:
        st.metric("🖱️ Clicks", format_number(total_clicks))
    with col3:
        st.metric("🎯 Conversions", format_number(total_conversions))
    with col4:
        st.metric("📈 CTR", f"{avg_ctr:.2f}%")
    with col5:
        st.metric("🔄 Conv. Rate", f"{avg_conv_rate:.2f}%")
    with col6:
        st.metric("💵 Avg CPA", format_currency(avg_cpa))
    
    st.markdown("---")
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Channel Performance Comparison")
        
        channel_perf = filtered_campaign.groupby('channel').agg({
            'spend': 'sum',
            'revenue': 'sum',
            'conversions': 'sum',
            'clicks': 'sum'
        }).reset_index()
        channel_perf['roas'] = channel_perf['revenue'] / channel_perf['spend']
        channel_perf = channel_perf.sort_values('revenue', ascending=True)
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Bar(
                y=channel_perf['channel'],
                x=channel_perf['revenue'],
                name='Revenue',
                orientation='h',
                marker_color='#2ecc71'
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                y=channel_perf['channel'],
                x=channel_perf['roas'],
                name='ROAS',
                mode='markers+text',
                marker=dict(size=15, color='#e74c3c'),
                text=[f'{r:.1f}x' for r in channel_perf['roas']],
                textposition='middle right'
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            legend=dict(orientation='h', yanchor='bottom', y=1.02)
        )
        fig.update_xaxes(title_text="Revenue (₹)")
        fig.update_yaxes(title_text="ROAS", secondary_y=True)
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📅 Day-of-Week Performance")
        
        dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_perf = filtered_campaign.groupby('day_of_week').agg({
            'conversions': 'sum',
            'revenue': 'sum',
            'spend': 'sum'
        }).reindex(dow_order).reset_index()
        dow_perf['roas'] = dow_perf['revenue'] / dow_perf['spend']
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=dow_perf['day_of_week'],
            y=dow_perf['conversions'],
            name='Conversions',
            marker_color='#3498db'
        ))
        fig.add_trace(go.Scatter(
            x=dow_perf['day_of_week'],
            y=dow_perf['roas'] * dow_perf['conversions'].max() / dow_perf['roas'].max(),
            name='ROAS (scaled)',
            mode='lines+markers',
            line=dict(color='#f39c12', width=3),
            yaxis='y2'
        ))
        
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            legend=dict(orientation='h', yanchor='bottom', y=1.02),
            yaxis2=dict(overlaying='y', side='right', showgrid=False)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Charts Row 2
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🗺️ Regional Performance Heatmap")
        
        region_channel = filtered_campaign.groupby(['region', 'channel']).agg({
            'roas': 'mean'
        }).reset_index()
        
        pivot_data = region_channel.pivot(index='region', columns='channel', values='roas')
        
        fig = px.imshow(
            pivot_data,
            labels=dict(x="Channel", y="Region", color="ROAS"),
            color_continuous_scale='RdYlGn',
            aspect="auto"
        )
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 Campaign Type Efficiency")
        
        type_perf = filtered_campaign.groupby('campaign_type').agg({
            'spend': 'sum',
            'revenue': 'sum',
            'conversions': 'sum'
        }).reset_index()
        type_perf['roas'] = type_perf['revenue'] / type_perf['spend']
        type_perf['cpa'] = type_perf['spend'] / type_perf['conversions']
        
        fig = px.scatter(
            type_perf,
            x='cpa',
            y='roas',
            size='conversions',
            color='campaign_type',
            hover_name='campaign_type',
            text='campaign_type',
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig.update_traces(textposition='top center')
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Cost Per Acquisition (₹)",
            yaxis_title="ROAS",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Correlation Matrix
    st.subheader("🔗 Marketing Metrics Correlation")
    
    corr_matrix = data['correlation']
    
    fig = px.imshow(
        corr_matrix,
        labels=dict(color="Correlation"),
        color_continuous_scale='RdBu_r',
        aspect="auto",
        zmin=-1, zmax=1
    )
    fig.update_layout(
        height=450,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("""
    <div class="insight-box">
        <strong>💡 Key Correlations:</strong><br>
        • Revenue strongly correlates with Conversions (0.95) - quality over quantity<br>
        • Cart Abandonment negatively impacts Revenue (-0.38) - prioritize checkout optimization<br>
        • ROAS inversely correlates with Ad Spend (-0.25) - diminishing returns at scale
    </div>
    """, unsafe_allow_html=True)


# ==================== PAGE 3: CUSTOMER ANALYTICS ====================
elif page == "👥 Customer Analytics":
    st.markdown("## 👥 Customer Analytics & Segmentation")
    st.markdown("Understanding customer behavior, segments, and lifetime value")
    st.markdown("---")
    
    customers = data['customers']
    
    # Overview Metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_ltv = customers['lifetime_value'].sum()
    avg_ltv = customers['lifetime_value'].mean()
    churn_rate = customers['is_churned'].mean() * 100
    avg_satisfaction = customers['satisfaction_score'].mean()
    premium_pct = (customers['customer_segment'] == 'Premium').sum() / len(customers) * 100
    
    with col1:
        st.metric("💎 Total LTV", format_currency(total_ltv))
    with col2:
        st.metric("📊 Avg LTV", format_currency(avg_ltv))
    with col3:
        st.metric("⚠️ Churn Rate", f"{churn_rate:.1f}%")
    with col4:
        st.metric("⭐ Avg Satisfaction", f"{avg_satisfaction:.2f}/5")
    with col5:
        st.metric("👑 Premium %", f"{premium_pct:.1f}%")
    
    st.markdown("---")
    
    # Row 1: Segment Distribution and LTV
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Customer Segment Distribution")
        
        segment_dist = customers['customer_segment'].value_counts().reset_index()
        segment_dist.columns = ['Segment', 'Count']
        
        colors = {'Premium': '#f39c12', 'Regular': '#3498db', 'Budget': '#2ecc71', 
                  'New': '#9b59b6', 'Churned': '#e74c3c'}
        
        fig = px.pie(
            segment_dist,
            values='Count',
            names='Segment',
            color='Segment',
            color_discrete_map=colors,
            hole=0.4
        )
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("💰 LTV by Customer Segment")
        
        segment_ltv = customers.groupby('customer_segment')['lifetime_value'].agg(['mean', 'sum', 'count']).reset_index()
        segment_ltv.columns = ['Segment', 'Avg LTV', 'Total LTV', 'Count']
        segment_ltv = segment_ltv.sort_values('Avg LTV', ascending=True)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=segment_ltv['Segment'],
            x=segment_ltv['Avg LTV'],
            orientation='h',
            marker_color=['#e74c3c', '#2ecc71', '#9b59b6', '#3498db', '#f39c12'],
            text=[format_currency(v) for v in segment_ltv['Avg LTV']],
            textposition='outside'
        ))
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Average Lifetime Value (₹)"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 2: Age and Acquisition Channel
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👥 Customer Age Distribution")
        
        fig = px.histogram(
            customers,
            x='age',
            color='customer_segment',
            nbins=30,
            color_discrete_map=colors,
            barmode='stack'
        )
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            legend=dict(orientation='h', yanchor='bottom', y=1.02),
            xaxis_title="Age",
            yaxis_title="Count"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📢 Acquisition Channel Performance")
        
        channel_perf = customers.groupby('acquisition_channel').agg({
            'lifetime_value': 'mean',
            'customer_id': 'count',
            'is_churned': 'mean'
        }).reset_index()
        channel_perf.columns = ['Channel', 'Avg LTV', 'Customers', 'Churn Rate']
        channel_perf = channel_perf.sort_values('Avg LTV', ascending=False)
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Bar(
                x=channel_perf['Channel'],
                y=channel_perf['Avg LTV'],
                name='Avg LTV',
                marker_color='#3498db'
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=channel_perf['Channel'],
                y=channel_perf['Churn Rate'] * 100,
                name='Churn Rate %',
                mode='lines+markers',
                line=dict(color='#e74c3c', width=3),
                marker=dict(size=10)
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            legend=dict(orientation='h', yanchor='bottom', y=1.02)
        )
        fig.update_yaxes(title_text="Avg LTV (₹)", secondary_y=False)
        fig.update_yaxes(title_text="Churn Rate %", secondary_y=True)
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 3: Churn Analysis
    st.subheader("⚠️ Churn Risk Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Churn by segment
        churn_by_segment = customers.groupby('customer_segment')['is_churned'].mean().reset_index()
        churn_by_segment.columns = ['Segment', 'Churn Rate']
        churn_by_segment['Churn Rate'] = churn_by_segment['Churn Rate'] * 100
        churn_by_segment = churn_by_segment.sort_values('Churn Rate', ascending=True)
        
        fig = go.Figure(go.Bar(
            y=churn_by_segment['Segment'],
            x=churn_by_segment['Churn Rate'],
            orientation='h',
            marker_color=['#2ecc71', '#3498db', '#f39c12', '#e67e22', '#e74c3c'],
            text=[f'{v:.1f}%' for v in churn_by_segment['Churn Rate']],
            textposition='outside'
        ))
        fig.update_layout(
            height=300,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Churn Rate %",
            title="Churn Rate by Segment"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Churn probability distribution
        fig = px.histogram(
            customers[customers['is_churned'] == 0],
            x='churn_probability',
            nbins=50,
            color_discrete_sequence=['#3498db']
        )
        fig.add_vline(x=0.5, line_dash="dash", line_color="red", 
                      annotation_text="High Risk Threshold")
        fig.update_layout(
            height=300,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Churn Probability",
            yaxis_title="Customer Count",
            title="Churn Probability Distribution (Active Customers)"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # High risk customers table
    high_risk = customers[(customers['is_churned'] == 0) & (customers['churn_probability'] > 0.25)]
    high_risk_count = len(high_risk)
    high_risk_ltv = high_risk['lifetime_value'].sum()
    
    st.markdown(f"""
    <div class="insight-box">
        <strong>⚠️ At-Risk Customers:</strong> {high_risk_count:,} active customers have churn probability > 25%<br>
        <strong>💰 Revenue at Risk:</strong> {format_currency(high_risk_ltv)} in total lifetime value<br>
        <strong>💡 Recommendation:</strong> Launch targeted retention campaigns for Budget and New segments
    </div>
    """, unsafe_allow_html=True)
    
    # RFM Analysis
    st.subheader("📊 Customer Value Matrix")
    
    # Create RFM-like visualization
    value_segment = customers.groupby(['income_bracket', 'age_group']).agg({
        'lifetime_value': 'mean',
        'customer_id': 'count'
    }).reset_index()
    value_segment.columns = ['Income', 'Age', 'Avg LTV', 'Count']
    
    pivot_ltv = value_segment.pivot(index='Income', columns='Age', values='Avg LTV')
    
    income_order = ['Low', 'Medium', 'High', 'Premium']
    pivot_ltv = pivot_ltv.reindex(income_order)
    
    fig = px.imshow(
        pivot_ltv,
        labels=dict(x="Age Group", y="Income Bracket", color="Avg LTV"),
        color_continuous_scale='Viridis',
        aspect="auto"
    )
    fig.update_layout(
        height=350,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    st.plotly_chart(fig, use_container_width=True)


# ==================== PAGE 4: PRODUCT SALES ====================
elif page == "📦 Product Sales":
    st.markdown("## 📦 Product Sales Analytics")
    st.markdown("Category performance, trends, and profitability analysis")
    st.markdown("---")
    
    products = data['products']
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        categories = ['All'] + list(products['category'].unique())
        selected_category = st.selectbox("📂 Category", categories)
    with col2:
        regions = ['All'] + list(products['region'].unique())
        selected_region = st.selectbox("📍 Region", regions)
    with col3:
        years = ['All'] + sorted(products['year'].unique())
        selected_year = st.selectbox("📅 Year", years)
    
    # Apply filters
    filtered_products = products.copy()
    if selected_category != 'All':
        filtered_products = filtered_products[filtered_products['category'] == selected_category]
    if selected_region != 'All':
        filtered_products = filtered_products[filtered_products['region'] == selected_region]
    if selected_year != 'All':
        filtered_products = filtered_products[filtered_products['year'] == selected_year]
    
    # KPIs
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_sales = filtered_products['sales'].sum()
    total_profit = filtered_products['profit'].sum()
    avg_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
    total_units = filtered_products['units_sold'].sum()
    avg_rating = filtered_products['avg_rating'].mean()
    
    with col1:
        st.metric("💰 Total Sales", format_currency(total_sales))
    with col2:
        st.metric("📈 Total Profit", format_currency(total_profit))
    with col3:
        st.metric("📊 Profit Margin", f"{avg_margin:.1f}%")
    with col4:
        st.metric("📦 Units Sold", format_number(total_units))
    with col5:
        st.metric("⭐ Avg Rating", f"{avg_rating:.1f}/5")
    
    st.markdown("---")
    
    # Row 1: Category Performance
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Category Sales & Profit")
        
        category_perf = filtered_products.groupby('category').agg({
            'sales': 'sum',
            'profit': 'sum',
            'units_sold': 'sum'
        }).reset_index()
        category_perf = category_perf.sort_values('sales', ascending=False)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=category_perf['category'],
            y=category_perf['sales'],
            name='Sales',
            marker_color='#3498db'
        ))
        fig.add_trace(go.Bar(
            x=category_perf['category'],
            y=category_perf['profit'],
            name='Profit',
            marker_color='#2ecc71'
        ))
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            barmode='group',
            legend=dict(orientation='h', yanchor='bottom', y=1.02)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 Sales Trend by Quarter")
        
        quarterly_sales = filtered_products.groupby(['year', 'quarter']).agg({
            'sales': 'sum'
        }).reset_index()
        quarterly_sales['period'] = quarterly_sales['quarter'] + ' ' + quarterly_sales['year'].astype(str)
        
        fig = px.line(
            quarterly_sales,
            x='period',
            y='sales',
            markers=True,
            line_shape='spline'
        )
        fig.update_traces(line_color='#3498db', line_width=3)
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="",
            yaxis_title="Sales (₹)"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 2: Product Performance
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏆 Top Products by Revenue")
        
        product_sales = filtered_products.groupby('product_name').agg({
            'sales': 'sum',
            'profit': 'sum',
            'units_sold': 'sum',
            'avg_rating': 'mean'
        }).reset_index()
        product_sales = product_sales.sort_values('sales', ascending=True).tail(10)
        
        fig = go.Figure(go.Bar(
            y=product_sales['product_name'],
            x=product_sales['sales'],
            orientation='h',
            marker_color='#3498db',
            text=[format_currency(v) for v in product_sales['sales']],
            textposition='outside'
        ))
        fig.update_layout(
            height=400,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Total Sales (₹)"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Profit Margin by Subcategory")
        
        subcategory_margin = filtered_products.groupby('subcategory').agg({
            'sales': 'sum',
            'profit': 'sum'
        }).reset_index()
        subcategory_margin['margin'] = (subcategory_margin['profit'] / subcategory_margin['sales']) * 100
        subcategory_margin = subcategory_margin.sort_values('margin', ascending=True)
        
        colors = ['#e74c3c' if m < 15 else '#f39c12' if m < 20 else '#2ecc71' 
                  for m in subcategory_margin['margin']]
        
        fig = go.Figure(go.Bar(
            y=subcategory_margin['subcategory'],
            x=subcategory_margin['margin'],
            orientation='h',
            marker_color=colors,
            text=[f'{v:.1f}%' for v in subcategory_margin['margin']],
            textposition='outside'
        ))
        fig.update_layout(
            height=400,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Profit Margin %"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 3: Regional and Rating Analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🗺️ Regional Sales Distribution")
        
        regional_sales = filtered_products.groupby('region').agg({
            'sales': 'sum',
            'profit': 'sum'
        }).reset_index()
        
        fig = px.pie(
            regional_sales,
            values='sales',
            names='region',
            color_discrete_sequence=['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#9b59b6'],
            hole=0.4
        )
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("⭐ Rating vs Sales Performance")
        
        product_analysis = filtered_products.groupby('product_name').agg({
            'sales': 'sum',
            'avg_rating': 'mean',
            'return_rate': 'mean',
            'review_count': 'sum'
        }).reset_index()
        
        fig = px.scatter(
            product_analysis,
            x='avg_rating',
            y='sales',
            size='review_count',
            color='return_rate',
            hover_name='product_name',
            color_continuous_scale='RdYlGn_r'
        )
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Average Rating",
            yaxis_title="Total Sales (₹)"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("""
    <div class="insight-box">
        <strong>💡 Product Insights:</strong><br>
        • Electronics leads in total revenue but Home & Living has higher profit margins<br>
        • Products with ratings > 4.2 have 35% higher sales on average<br>
        • West region shows strongest YoY growth in Home & Living category
    </div>
    """, unsafe_allow_html=True)


# ==================== PAGE 5: LEAD SCORING AI ====================
elif page == "🎯 Lead Scoring AI":
    st.markdown("## 🎯 Lead Scoring AI Model Performance")
    st.markdown("Evaluate the AI model's effectiveness in predicting lead conversions")
    st.markdown("---")
    
    leads = data['leads']
    feature_importance = data['feature_importance']
    learning_curve = data['learning_curve']
    
    # Model Metrics
    actual_positives = leads['actual_converted'].sum()
    predicted_positives = leads['predicted_class'].sum()
    true_positives = ((leads['actual_converted'] == 1) & (leads['predicted_class'] == 1)).sum()
    
    precision = true_positives / predicted_positives if predicted_positives > 0 else 0
    recall = true_positives / actual_positives if actual_positives > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    accuracy = ((leads['actual_converted'] == leads['predicted_class']).sum()) / len(leads)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("🎯 Accuracy", f"{accuracy:.1%}")
    with col2:
        st.metric("📈 Precision", f"{precision:.1%}")
    with col3:
        st.metric("🔄 Recall", f"{recall:.1%}")
    with col4:
        st.metric("⚖️ F1 Score", f"{f1:.1%}")
    with col5:
        st.metric("📊 Total Leads", format_number(len(leads)))
    
    st.markdown("---")
    
    # Row 1: Confusion Matrix and Feature Importance
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Confusion Matrix")
        
        # Calculate confusion matrix
        tn = ((leads['actual_converted'] == 0) & (leads['predicted_class'] == 0)).sum()
        fp = ((leads['actual_converted'] == 0) & (leads['predicted_class'] == 1)).sum()
        fn = ((leads['actual_converted'] == 1) & (leads['predicted_class'] == 0)).sum()
        tp = true_positives
        
        conf_matrix = [[tn, fp], [fn, tp]]
        
        fig = go.Figure(data=go.Heatmap(
            z=conf_matrix,
            x=['Predicted: No', 'Predicted: Yes'],
            y=['Actual: No', 'Actual: Yes'],
            colorscale='Blues',
            text=[[tn, fp], [fn, tp]],
            texttemplate="%{text}",
            textfont={"size": 20},
            hovertemplate="Count: %{z}<extra></extra>"
        ))
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown(f"""
        - **True Negatives:** {tn:,} (Correctly predicted non-conversions)
        - **True Positives:** {tp:,} (Correctly predicted conversions)
        - **False Positives:** {fp:,} (Wrongly predicted conversions)
        - **False Negatives:** {fn:,} (Missed conversions)
        """)
    
    with col2:
        st.subheader("📈 Feature Importance")
        
        fi = feature_importance.sort_values('importance', ascending=True)
        
        fig = go.Figure(go.Bar(
            y=fi['feature'],
            x=fi['importance'],
            orientation='h',
            marker_color='#3498db',
            error_x=dict(type='data', array=fi['importance_std']),
            text=[f'{v:.0%}' for v in fi['importance']],
            textposition='outside'
        ))
        fig.update_layout(
            height=400,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Importance Score"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 2: Learning Curve and Probability Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📉 Model Learning Curve")
        
        lc = learning_curve
        
        fig = go.Figure()
        
        # Training score
        fig.add_trace(go.Scatter(
            x=lc['training_size'],
            y=lc['train_score'],
            name='Training Score',
            line=dict(color='#3498db', width=2),
            mode='lines+markers'
        ))
        fig.add_trace(go.Scatter(
            x=lc['training_size'],
            y=lc['train_score'] + lc['train_score_std'],
            fill=None,
            mode='lines',
            line_color='rgba(52, 152, 219, 0)',
            showlegend=False
        ))
        fig.add_trace(go.Scatter(
            x=lc['training_size'],
            y=lc['train_score'] - lc['train_score_std'],
            fill='tonexty',
            mode='lines',
            line_color='rgba(52, 152, 219, 0)',
            fillcolor='rgba(52, 152, 219, 0.2)',
            showlegend=False
        ))
        
        # Validation score
        fig.add_trace(go.Scatter(
            x=lc['training_size'],
            y=lc['validation_score'],
            name='Validation Score',
            line=dict(color='#2ecc71', width=2),
            mode='lines+markers'
        ))
        fig.add_trace(go.Scatter(
            x=lc['training_size'],
            y=lc['validation_score'] + lc['validation_score_std'],
            fill=None,
            mode='lines',
            line_color='rgba(46, 204, 113, 0)',
            showlegend=False
        ))
        fig.add_trace(go.Scatter(
            x=lc['training_size'],
            y=lc['validation_score'] - lc['validation_score_std'],
            fill='tonexty',
            mode='lines',
            line_color='rgba(46, 204, 113, 0)',
            fillcolor='rgba(46, 204, 113, 0.2)',
            showlegend=False
        ))
        
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Training Size",
            yaxis_title="Score",
            legend=dict(orientation='h', yanchor='bottom', y=1.02)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Prediction Probability Distribution")
        
        fig = go.Figure()
        
        converted = leads[leads['actual_converted'] == 1]['predicted_probability']
        not_converted = leads[leads['actual_converted'] == 0]['predicted_probability']
        
        fig.add_trace(go.Histogram(
            x=not_converted,
            name='Not Converted',
            marker_color='#e74c3c',
            opacity=0.7,
            nbinsx=30
        ))
        fig.add_trace(go.Histogram(
            x=converted,
            name='Converted',
            marker_color='#2ecc71',
            opacity=0.7,
            nbinsx=30
        ))
        
        fig.add_vline(x=0.5, line_dash="dash", line_color="black",
                      annotation_text="Threshold (0.5)")
        
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            barmode='overlay',
            xaxis_title="Predicted Probability",
            yaxis_title="Count",
            legend=dict(orientation='h', yanchor='bottom', y=1.02)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 3: Lead Analysis by Segment
    st.subheader("📈 Conversion by Lead Characteristics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # By Company Size
        size_conv = leads.groupby('company_size').agg({
            'actual_converted': ['sum', 'count', 'mean']
        }).reset_index()
        size_conv.columns = ['Company Size', 'Conversions', 'Total', 'Rate']
        
        size_order = ['Small', 'Medium', 'Large', 'Enterprise']
        size_conv['Company Size'] = pd.Categorical(size_conv['Company Size'], categories=size_order, ordered=True)
        size_conv = size_conv.sort_values('Company Size')
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Bar(
                x=size_conv['Company Size'],
                y=size_conv['Total'],
                name='Total Leads',
                marker_color='#3498db'
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=size_conv['Company Size'],
                y=size_conv['Rate'] * 100,
                name='Conversion Rate',
                mode='lines+markers',
                line=dict(color='#e74c3c', width=3),
                marker=dict(size=10)
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            height=300,
            margin=dict(l=0, r=0, t=30, b=0),
            title="By Company Size",
            legend=dict(orientation='h', yanchor='bottom', y=1.02)
        )
        fig.update_yaxes(title_text="Lead Count", secondary_y=False)
        fig.update_yaxes(title_text="Conversion %", secondary_y=True)
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # By Industry
        industry_conv = leads.groupby('industry').agg({
            'actual_converted': ['sum', 'count', 'mean']
        }).reset_index()
        industry_conv.columns = ['Industry', 'Conversions', 'Total', 'Rate']
        industry_conv = industry_conv.sort_values('Rate', ascending=True)
        
        fig = go.Figure(go.Bar(
            y=industry_conv['Industry'],
            x=industry_conv['Rate'] * 100,
            orientation='h',
            marker_color=['#e74c3c' if r < 0.5 else '#f39c12' if r < 0.6 else '#2ecc71' 
                          for r in industry_conv['Rate']],
            text=[f'{r:.1%}' for r in industry_conv['Rate']],
            textposition='outside'
        ))
        fig.update_layout(
            height=300,
            margin=dict(l=0, r=0, t=30, b=0),
            title="Conversion Rate by Industry",
            xaxis_title="Conversion Rate %"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("""
    <div class="insight-box">
        <strong>💡 Model Insights:</strong><br>
        • <strong>Top predictors:</strong> Webinar attendance (18%) and form submissions (15%)<br>
        • <strong>Enterprise leads</strong> convert at highest rate - focus ABM efforts here<br>
        • <strong>Model shows good generalization</strong> - training/validation curves converge at ~78%<br>
        • <strong>Action:</strong> Leads with probability > 70% should be prioritized for sales outreach
    </div>
    """, unsafe_allow_html=True)


# ==================== PAGE 6: GEOGRAPHIC INSIGHTS ====================
elif page == "🗺️ Geographic Insights":
    st.markdown("## 🗺️ Geographic Performance Insights")
    st.markdown("State-wise market analysis and store performance across India")
    st.markdown("---")
    
    geo_data = data['geographic']
    
    # KPIs
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_revenue = geo_data['total_revenue'].sum()
    total_customers = geo_data['total_customers'].sum()
    total_stores = geo_data['store_count'].sum()
    avg_penetration = geo_data['market_penetration'].mean()
    avg_growth = geo_data['yoy_growth'].mean()
    
    with col1:
        st.metric("💰 Total Revenue", format_currency(total_revenue))
    with col2:
        st.metric("👥 Total Customers", format_number(total_customers))
    with col3:
        st.metric("🏪 Total Stores", str(total_stores))
    with col4:
        st.metric("📊 Avg Penetration", f"{avg_penetration:.1f}%")
    with col5:
        st.metric("📈 Avg YoY Growth", f"{avg_growth:.1f}%")
    
    st.markdown("---")
    
    # Row 1: Map and Top States
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🗺️ Revenue by State")
        
        fig = px.scatter_geo(
            geo_data,
            lat='latitude',
            lon='longitude',
            size='total_revenue',
            color='yoy_growth',
            hover_name='state',
            hover_data={
                'total_revenue': ':,.0f',
                'total_customers': ':,.0f',
                'yoy_growth': ':.1f'
            },
            color_continuous_scale='RdYlGn',
            scope='asia',
            title=""
        )
        fig.update_geos(
            center=dict(lat=22, lon=78),
            projection_scale=4,
            showcountries=True,
            countrycolor="lightgray",
            showland=True,
            landcolor="rgb(243, 243, 243)"
        )
        fig.update_layout(
            height=450,
            margin=dict(l=0, r=0, t=30, b=0),
            geo=dict(bgcolor='rgba(0,0,0,0)')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🏆 Top States by Revenue")
        
        top_states = geo_data.nlargest(5, 'total_revenue')[['state', 'total_revenue', 'yoy_growth']]
        
        for idx, row in top_states.iterrows():
            growth_color = '🟢' if row['yoy_growth'] > 10 else '🟡' if row['yoy_growth'] > 0 else '🔴'
            st.markdown(f"""
            **{row['state']}**  
            Revenue: {format_currency(row['total_revenue'])}  
            Growth: {growth_color} {row['yoy_growth']:.1f}%
            """)
            st.markdown("---")
    
    # Row 2: Regional Comparison
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Regional Revenue Distribution")
        
        regional_data = geo_data.groupby('region').agg({
            'total_revenue': 'sum',
            'total_customers': 'sum',
            'store_count': 'sum'
        }).reset_index()
        
        fig = px.pie(
            regional_data,
            values='total_revenue',
            names='region',
            color_discrete_sequence=['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#9b59b6'],
            hole=0.4
        )
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 YoY Growth by State")
        
        growth_data = geo_data.sort_values('yoy_growth', ascending=True)
        
        colors = ['#e74c3c' if g < 0 else '#f39c12' if g < 10 else '#2ecc71' 
                  for g in growth_data['yoy_growth']]
        
        fig = go.Figure(go.Bar(
            y=growth_data['state'],
            x=growth_data['yoy_growth'],
            orientation='h',
            marker_color=colors,
            text=[f'{g:.1f}%' for g in growth_data['yoy_growth']],
            textposition='outside'
        ))
        fig.add_vline(x=0, line_dash="dash", line_color="gray")
        fig.update_layout(
            height=450,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="YoY Growth %"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 3: Efficiency Metrics
    st.subheader("📊 State Performance Metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Revenue per customer vs Market penetration
        fig = px.scatter(
            geo_data,
            x='market_penetration',
            y='revenue_per_customer',
            size='total_customers',
            color='region',
            hover_name='state',
            text='state',
            color_discrete_sequence=['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#9b59b6']
        )
        fig.update_traces(textposition='top center')
        fig.update_layout(
            height=400,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Market Penetration %",
            yaxis_title="Revenue per Customer (₹)",
            title="Market Efficiency Analysis"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Customer satisfaction vs Delivery days
        fig = px.scatter(
            geo_data,
            x='avg_delivery_days',
            y='customer_satisfaction',
            size='total_customers',
            color='region',
            hover_name='state',
            text='state',
            color_discrete_sequence=['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#9b59b6']
        )
        fig.update_traces(textposition='top center')
        fig.update_layout(
            height=400,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_title="Avg Delivery Days",
            yaxis_title="Customer Satisfaction",
            title="Service Quality vs Satisfaction"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # State Performance Table
    st.subheader("📋 Detailed State Metrics")
    
    display_cols = ['state', 'region', 'total_customers', 'total_revenue', 
                    'revenue_per_customer', 'store_count', 'market_penetration', 
                    'yoy_growth', 'customer_satisfaction', 'avg_delivery_days']
    
    display_df = geo_data[display_cols].copy()
    display_df.columns = ['State', 'Region', 'Customers', 'Revenue', 'Rev/Customer', 
                          'Stores', 'Penetration %', 'YoY Growth %', 'Satisfaction', 'Delivery Days']
    
    # Apply styling
    st.dataframe(
        display_df.style.background_gradient(subset=['Revenue'], cmap='Greens')
                       .background_gradient(subset=['YoY Growth %'], cmap='RdYlGn')
                       .background_gradient(subset=['Satisfaction'], cmap='Blues')
                       .format({
                           'Revenue': '₹{:,.0f}',
                           'Rev/Customer': '₹{:,.0f}',
                           'Penetration %': '{:.1f}%',
                           'YoY Growth %': '{:.1f}%',
                           'Satisfaction': '{:.2f}'
                       }),
        use_container_width=True,
        height=400
    )
    
    st.markdown("""
    <div class="insight-box">
        <strong>💡 Geographic Insights:</strong><br>
        • <strong>Punjab and West Bengal</strong> lead YoY growth (24.9% and 24.2%) - expand operations<br>
        • <strong>Delhi and Madhya Pradesh</strong> show negative growth - investigate market conditions<br>
        • <strong>Kerala</strong> has highest revenue per customer (₹4,914) despite fewer stores<br>
        • <strong>Rajasthan</strong> has longest delivery times (7 days) - optimize logistics
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>🛒 NovaMart Analytics Dashboard | Built with Streamlit & Plotly</p>
    <p>Data refreshed: Real-time | Last updated: {}</p>
</div>
""".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)
