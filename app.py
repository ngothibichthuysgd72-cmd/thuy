import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import io

# --- Page Configurations ---
st.set_page_config(
    page_title="Hệ thống Phát hiện Giao dịch Bất thường",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Inject Premium Custom CSS (Dark Theme & Glassmorphism) ---
st.markdown("""
    <style>
    /* Main Background and Fonts */
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
    }
    h1, h2, h3 {
        color: #f8fafc !important;
        font-family: 'Inter', sans-serif;
        font-weight: 700;
    }
    
    /* Metrics Custom Styling */
    [data-testid="metric-container"] {
        background: rgba(17, 25, 40, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        backdrop-filter: blur(10px);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    [data-testid="metric-container"]:hover {
        transform: translateY(-4px);
        border-color: rgba(0, 180, 216, 0.5);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #0f172a;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Tabs custom design */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #0f172a;
        padding: 10px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: rgba(255, 255, 255, 0.03);
        border-radius: 8px;
        padding: 10px 20px;
        color: #94a3b8;
        font-weight: 600;
        border: 1px solid transparent;
        transition: all 0.3s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #f8fafc;
        background-color: rgba(255, 255, 255, 0.08);
        border-color: rgba(255, 255, 255, 0.1);
    }
    .stTabs [aria-selected="true"] {
        color: #38bdf8 !important;
        background-color: rgba(56, 189, 248, 0.1) !important;
        border-color: rgba(56, 189, 248, 0.3) !important;
    }
    
    /* Custom buttons */
    .stButton>button {
        background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.3);
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(2, 132, 199, 0.5);
        background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
    }
    </style>
""", unsafe_allow_html=True)

# --- Helper Functions ---
@st.cache_data
def load_data(file_path_or_buffer):
    """Loads and preprocesses the transaction data."""
    try:
        if isinstance(file_path_or_buffer, str):
            df = pd.read_csv(file_path_or_buffer)
        else:
            df = pd.read_csv(file_path_or_buffer)
            
        # Parse transaction date
        df['transaction_date'] = pd.to_datetime(df['transaction_date'], errors='coerce')
        # Fill missing dates if any
        df['transaction_date'] = df['transaction_date'].ffill().bfill()
        
        # Extract hour
        df['hour'] = df['transaction_date'].dt.hour
        
        # Encode employee status safely
        if 'is_employee' in df.columns:
            if df['is_employee'].dtype == object:
                df['co_nhan_vien'] = df['is_employee'].str.upper().map({'TRUE': 1, 'FALSE': 0}).fillna(0).astype(int)
            else:
                df['co_nhan_vien'] = df['is_employee'].astype(int)
        else:
            df['co_nhan_vien'] = 0
            
        return df
    except Exception as e:
        st.error(f"Lỗi khi đọc file: {e}")
        return None

def to_excel(df_to_export):
    """Converts a DataFrame into an Excel file bytes buffer."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_to_export.to_excel(writer, index=False, sheet_name='Anomalies')
    return output.getvalue()

# --- Title Header ---
st.write("""
    <div style='text-align: center; margin-bottom: 2rem;'>
        <h1 style='font-size: 2.5rem; background: linear-gradient(135deg, #38bdf8 0%, #0284c7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>
            🛡️ HỆ THỐNG PHÁT HIỆN GIAO DỊCH BẤT THƯỜNG AI
        </h1>
        <p style='color: #94a3b8; font-size: 1.1rem;'>
            Giải pháp thông minh sử dụng học máy (Isolation Forest) để giám sát và phát hiện gian lận giao dịch.
        </p>
    </div>
""", unsafe_allow_html=True)

# --- Sidebar Controls ---
st.sidebar.markdown("<h2 style='text-align: center; color: #38bdf8;'>⚙️ Cấu Hình Mô Hình</h2>", unsafe_allow_html=True)

# 1. File Upload
uploaded_file = st.sidebar.file_uploader("Tải lên file giao dịch (CSV)", type=["csv"])

# Define default data path
default_file_path = "transactions_Q1_demo (1).csv"

# Load the dataset
if uploaded_file is not None:
    df = load_data(uploaded_file)
    st.sidebar.success("Tải tệp tin lên thành công!")
else:
    # Try to load default file from local workspace
    try:
        df = load_data(default_file_path)
        st.sidebar.info(f"Đang sử dụng dữ liệu mặc định: `{default_file_path}`")
    except Exception:
        df = None
        st.sidebar.warning("Không tìm thấy dữ liệu mặc định. Vui lòng tải file CSV lên để bắt đầu.")

if df is not None:
    # 2. Hyperparameters
    contamination = st.sidebar.slider(
        "Tỷ lệ bất thường giả định (Contamination)", 
        min_value=0.001, 
        max_value=0.050, 
        value=0.010, 
        step=0.001,
        format="%.3f"
    )
    n_estimators = st.sidebar.slider(
        "Số cây quyết định (n_estimators)", 
        min_value=50, 
        max_value=500, 
        value=200, 
        step=50
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("<h3 style='color: #38bdf8;'>⚠️ Phân Ngưỡng Nguy Cơ</h3>", unsafe_allow_html=True)
    
    emergency_threshold = st.sidebar.slider(
        "Ngưỡng Khẩn cấp (Emergency Percentile)", 
        min_value=0.05, 
        max_value=0.50, 
        value=0.25, 
        step=0.05,
        help="Chọn phân vị điểm bất thường để tách nhóm Khẩn cấp khỏi nhóm Cảnh báo."
    )
    
    # Run Anomaly Detection Model
    st.sidebar.markdown("---")
    run_model_btn = st.sidebar.button("⚡ Chạy Phân Tích AI")

    # --- Initialize Tabs ---
    tab_eda, tab_model, tab_profiles = st.tabs([
        "📊 Tổng Quan Dữ Liệu", 
        "🤖 Phát Hiện Bất Thường AI", 
        "📋 Hồ Sơ Rủi Ro & Hành Động"
    ])

    # ==========================================
    # TAB 1: DATA OVERVIEW
    # ==========================================
    with tab_eda:
        st.subheader("📌 Tổng quan các chỉ số giao dịch (Q1)")
        
        # Calculate KPI metrics
        total_txns = len(df)
        total_amount = df['amount'].sum()
        avg_amount = df['amount'].mean()
        num_customers = df['customer_id_hash'].nunique()
        employee_rate = (df['co_nhan_vien'].sum() / total_txns) * 100
        
        # Display KPI Grid
        col_m1, col_m2, col_m3, col_m4, col_m5 = st.columns(5)
        col_m1.metric("Tổng Số Giao Dịch", f"{total_txns:,}")
        col_m2.metric("Tổng Doanh Số", f"{total_amount:,.0f} VND")
        col_m3.metric("Giao Dịch Trung Bình", f"{avg_amount:,.0f} VND")
        col_m4.metric("Số Khách Hàng", f"{num_customers:,}")
        col_m5.metric("Tỷ Lệ Nhân Viên", f"{employee_rate:.2f}%")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Row of charts
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.write("##### 🕒 Số lượng giao dịch theo khung giờ")
            hour_counts = df['hour'].value_counts().sort_index().reset_index()
            hour_counts.columns = ['Giờ', 'Số lượng']
            
            fig_hour = px.bar(
                hour_counts, 
                x='Giờ', 
                y='Số lượng',
                color='Số lượng',
                color_continuous_scale=px.colors.sequential.Teal,
                labels={'Giờ': 'Khung giờ giao dịch (h)', 'Số lượng': 'Số lượng giao dịch'}
            )
            fig_hour.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', 
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#cbd5e1',
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)')
            )
            st.plotly_chart(fig_hour, use_container_width=True)
            
            # Show working hours vs out of office hours text
            out_office = df[(df['hour'] < 6) | (df['hour'] > 18)]
            st.info(f"💡 Có **{len(out_office):,}** giao dịch được thực hiện ngoài giờ hành chính (từ 18h tối đến 6h sáng hôm sau), chiếm **{(len(out_office)/total_txns)*100:.2f}%** tổng số giao dịch.")
            
        with col_chart2:
            st.write("##### 💰 Phân phối giá trị giao dịch (Thang đo Logarithmic)")
            # Log transform helper to show broad values
            fig_dist = px.histogram(
                df, 
                x='amount', 
                nbins=50,
                log_x=True,
                color_discrete_sequence=['#0284c7'],
                labels={'amount': 'Số tiền (VND - Log Scale)'}
            )
            fig_dist.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', 
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#cbd5e1',
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)')
            )
            st.plotly_chart(fig_dist, use_container_width=True)
            
            # Quantile 99% stats
            q99_val = df['amount'].quantile(0.99)
            st.warning(f"💡 Ngưỡng **99%** giá trị giao dịch cao nhất là **{q99_val:,.0f} VND**. Có **{len(df[df['amount'] > q99_val]):,}** giao dịch vượt mức này.")

        st.markdown("<br>", unsafe_allow_html=True)
        
        # Location and channels row
        col_chart3, col_chart4 = st.columns(2)
        with col_chart3:
            st.write("##### 📍 Phân bố giao dịch theo Chi nhánh")
            loc_counts = df['location'].value_counts().reset_index()
            loc_counts.columns = ['Chi nhánh', 'Số lượng']
            fig_loc = px.pie(
                loc_counts.head(10), 
                names='Chi nhánh', 
                values='Số lượng', 
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_loc.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', 
                font_color='#cbd5e1',
            )
            st.plotly_chart(fig_loc, use_container_width=True)
            
        with col_chart4:
            st.write("##### 📱 Phân bố giao dịch theo Kênh (Channel)")
            chan_counts = df['channel'].value_counts().reset_index()
            chan_counts.columns = ['Kênh', 'Số lượng']
            fig_chan = px.bar(
                chan_counts,
                y='Kênh',
                x='Số lượng',
                orientation='h',
                color='Kênh',
                color_discrete_sequence=px.colors.qualitative.Safe,
                labels={'Số lượng': 'Số giao dịch'}
            )
            fig_chan.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#cbd5e1',
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)')
            )
            st.plotly_chart(fig_chan, use_container_width=True)

    # ==========================================
    # MODEL ANOMALY COMPUTATION
    # ==========================================
    # Always run standard training on load so variables exist
    X = df[['amount', 'hour', 'co_nhan_vien']]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Train Isolation Forest
    iso = IsolationForest(
        n_estimators=n_estimators,
        contamination=contamination,
        max_samples="auto",
        random_state=42,
        n_jobs=-1
    )
    
    iso.fit(X_scaled)
    df["anomaly_score"] = iso.decision_function(X_scaled)
    df["is_anomaly"] = iso.predict(X_scaled) == -1
    
    # Filter anomalies
    df_bat_thuong = df[df['is_anomaly'] == True]
    total_anomalies = len(df_bat_thuong)
    
    # Apply emergency vs warning threshold
    if total_anomalies > 0:
        threshold_val = df_bat_thuong['anomaly_score'].quantile(emergency_threshold)
        df_khan_cap = df_bat_thuong[df_bat_thuong['anomaly_score'] < threshold_val]
        df_canh_bao = df_bat_thuong[df_bat_thuong['anomaly_score'] >= threshold_val]
    else:
        df_khan_cap = pd.DataFrame(columns=df.columns)
        df_canh_bao = pd.DataFrame(columns=df.columns)

    # ==========================================
    # TAB 2: DETECT ANOMALIES (AI & MODEL EVAL)
    # ==========================================
    with tab_model:
        st.subheader("🤖 Phân tích mô hình Isolation Forest")
        
        # Display analysis metrics
        col_a1, col_a2, col_a3, col_a4 = st.columns(4)
        col_a1.metric("Tổng Số Bất Thường Phát Hiện", f"{total_anomalies:,}", delta=f"Tỷ lệ {contamination*100:.2f}%", delta_color="inverse")
        col_a2.metric("Số Giao Dịch Khẩn Cấp (Emergency)", f"{len(df_khan_cap):,}")
        col_a3.metric("Số Giao Dịch Cảnh Báo (Warning)", f"{len(df_canh_bao):,}")
        
        # Calculate min score for anomalies
        min_score = df_bat_thuong['anomaly_score'].min() if total_anomalies > 0 else 0
        col_a4.metric("Điểm rủi ro cao nhất (Min Score)", f"{min_score:.4f}" if total_anomalies > 0 else "N/A")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Anomaly Visualizations
        col_plot1, col_plot2 = st.columns(2)
        
        with col_plot1:
            st.write("##### 🔵 Biểu đồ 3D Phân tán Giao dịch (WebGL)")
            st.caption("Biểu đồ ngẫu nhiên 5,000 giao dịch bình thường kết hợp toàn bộ giao dịch bất thường để tối ưu hiệu năng.")
            
            # Sampling for performance
            df_normal = df[df['is_anomaly'] == False]
            sample_size = min(5000, len(df_normal))
            df_normal_sampled = df_normal.sample(n=sample_size, random_state=42)
            
            df_plot = pd.concat([df_normal_sampled, df_bat_thuong]).reset_index(drop=True)
            df_plot['Trạng thái'] = df_plot['is_anomaly'].map({True: 'Bất thường', False: 'Bình thường'})
            
            fig_3d = px.scatter_3d(
                df_plot,
                x='hour',
                y='amount',
                z='co_nhan_vien',
                color='Trạng thái',
                color_discrete_map={'Bất thường': '#ef4444', 'Bình thường': '#10b981'},
                opacity=0.7,
                log_y=True,
                labels={'hour': 'Khung giờ (h)', 'amount': 'Số tiền (Log scale)', 'co_nhan_vien': 'Nhân viên (0/1)'}
            )
            fig_3d.update_layout(
                scene=dict(
                    xaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(255,255,255,0.05)"),
                    yaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(255,255,255,0.05)"),
                    zaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(255,255,255,0.05)"),
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#cbd5e1',
                margin=dict(l=0, r=0, b=0, t=0)
            )
            st.plotly_chart(fig_3d, use_container_width=True)
            
        with col_plot2:
            st.write("##### 📈 Phân phối điểm bất thường (Anomaly Score)")
            st.caption("Điểm rủi ro âm hoặc tiệm cận 0 biểu thị mức độ bất thường cực kỳ cao.")
            
            fig_score = px.histogram(
                df,
                x='anomaly_score',
                color='is_anomaly',
                color_discrete_map={True: '#ef4444', False: '#0284c7'},
                labels={'anomaly_score': 'Điểm bất thường (Anomaly Score)', 'count': 'Tần suất'},
                nbins=60
            )
            fig_score.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#cbd5e1',
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)')
            )
            st.plotly_chart(fig_score, use_container_width=True)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 2D scatter alternative
        st.write("##### 🔍 Chi tiết phân bố bất thường theo Số tiền & Thời gian")
        fig_2d = px.scatter(
            df_plot,
            x='hour',
            y='amount',
            color='Trạng thái',
            color_discrete_map={'Bất thường': '#ef4444', 'Bình thường': '#10b981'},
            log_y=True,
            hover_data=['transaction_id', 'location', 'transaction_type', 'channel'],
            labels={'hour': 'Khung giờ giao dịch (h)', 'amount': 'Số tiền giao dịch (VND - Log scale)'}
        )
        fig_2d.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#cbd5e1',
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)', tickmode='linear', tick0=0, dtick=2),
            yaxis=dict(gridcolor='rgba(255,255,255,0.05)')
        )
        st.plotly_chart(fig_2d, use_container_width=True)

    # ==========================================
    # TAB 3: ANOMALY PROFILES & EXPORTS
    # ==========================================
    with tab_profiles:
        st.subheader("📋 Phân loại & Hồ sơ chi tiết các giao dịch rủi ro")
        
        if total_anomalies > 0:
            # Let user search or filter the anomalies
            st.markdown("##### 🔍 Công cụ tìm kiếm và lọc giao dịch bất thường")
            search_col1, search_col2, search_col3 = st.columns(3)
            
            with search_col1:
                search_query = st.text_input("Tìm kiếm theo ID / Mã khách hàng / Số tài khoản", "")
            with search_col2:
                filter_type = st.multiselect("Lọc loại giao dịch", options=df_bat_thuong['transaction_type'].unique())
            with search_col3:
                filter_loc = st.multiselect("Lọc chi nhánh", options=df_bat_thuong['location'].unique())
                
            # Apply filters dynamically
            filtered_anomalies = df_bat_thuong.copy()
            if search_query:
                filtered_anomalies = filtered_anomalies[
                    filtered_anomalies['transaction_id'].str.contains(search_query, case=False, na=False) |
                    filtered_anomalies['customer_id_hash'].str.contains(search_query, case=False, na=False) |
                    filtered_anomalies['account_no_hash'].str.contains(search_query, case=False, na=False)
                ]
            if filter_type:
                filtered_anomalies = filtered_anomalies[filtered_anomalies['transaction_type'].isin(filter_type)]
            if filter_loc:
                filtered_anomalies = filtered_anomalies[filtered_anomalies['location'].isin(filter_loc)]
                
            # Recalculate levels for filtered list
            filtered_khan_cap = filtered_anomalies[filtered_anomalies['anomaly_score'] < threshold_val]
            filtered_canh_bao = filtered_anomalies[filtered_anomalies['anomaly_score'] >= threshold_val]
            
            # Action Buttons Row
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("##### 📥 Xuất báo cáo rủi ro")
            dl_col1, dl_col2, dl_col3 = st.columns(3)
            
            # Export Emergency
            with dl_col1:
                excel_data_kc = to_excel(df_khan_cap)
                st.download_button(
                    label="🚨 Tải xuống tệp Khẩn cấp (.xlsx)",
                    data=excel_data_kc,
                    file_name='giao_dich_khan_cap.xlsx',
                    mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                )
            
            # Export Warning
            with dl_col2:
                excel_data_cb = to_excel(df_canh_bao)
                st.download_button(
                    label="⚠️ Tải xuống tệp Cảnh báo (.xlsx)",
                    data=excel_data_cb,
                    file_name='giao_dich_canh_bao.xlsx',
                    mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                )
                
            # Export All Anomalies
            with dl_col3:
                excel_data_all = to_excel(df_bat_thuong)
                st.download_button(
                    label="📂 Tải toàn bộ giao dịch bất thường (.xlsx)",
                    data=excel_data_all,
                    file_name='tat_ca_giao_dich_bat_thuong.xlsx',
                    mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                )
            
            # Display tables
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Display Emergency List
            st.write(f"🛑 **Danh sách giao dịch khẩn cấp cần xử lý ngay ({len(filtered_khan_cap)}/{len(df_khan_cap)})**")
            st.caption("Nhóm 25% giao dịch bất thường có điểm rủi ro cao nhất, thường là các giao dịch số tiền cực kỳ lớn hoặc thực hiện vào giờ nhạy cảm bởi các đối tượng bất thường.")
            st.dataframe(
                filtered_khan_cap.drop(columns=['co_nhan_vien', 'is_anomaly']).style.format({
                    'amount': '{:,.0f} VND',
                    'anomaly_score': '{:.4f}'
                }),
                use_container_width=True
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Display Warning List
            st.write(f"⚠️ **Danh sách giao dịch cần cảnh báo và giám sát thêm ({len(filtered_canh_bao)}/{len(df_canh_bao)})**")
            st.caption("Nhóm giao dịch bất thường có mức rủi ro trung bình, cần được các điều tra viên xem xét định kỳ.")
            st.dataframe(
                filtered_canh_bao.drop(columns=['co_nhan_vien', 'is_anomaly']).style.format({
                    'amount': '{:,.0f} VND',
                    'anomaly_score': '{:.4f}'
                }),
                use_container_width=True
            )
        else:
            st.info("Không phát hiện giao dịch bất thường nào. Vui lòng kiểm tra lại thiết lập tỷ lệ nhiễm bẩn (contamination).")
            
else:
    # Fallback message
    st.write("""
        <div style='text-align: center; margin-top: 5rem;'>
            <h3 style='color: #64748b;'>Hệ thống đang chờ tệp dữ liệu...</h3>
            <p style='color: #475569;'>Vui lòng tải tệp tin giao dịch (CSV) ở thanh menu bên trái để bắt đầu phân tích.</p>
        </div>
    """, unsafe_allow_html=True)
