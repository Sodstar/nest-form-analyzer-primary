import streamlit as st
import pandas as pd
from io import BytesIO
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Эцэг эхийн судалгаа", page_icon="📊", layout="wide")

st.title("📊 Эцэг эхийн сэтгэл ханамжийн судалгаа")
st.markdown("---")

# Function to categorize responses
def categorize_response(val):
    if pd.isna(val):
        return None
    val_str = str(val).lower().strip()
    
    if any(word in val_str for word in ['мэдэхгүй', 'хамаарахгүй', 'үнэлэх боломжгүй']):
        return 'Exclude'
    elif any(word in val_str for word in ['маш сайн', 'маш их', 'бүрэн']):
        return 'Маш сайн'
    elif 'сайн' in val_str:
        return 'Сайн'
    elif any(word in val_str for word in ['дунд', 'хангалттай']):
        return 'Дунд'
    elif any(word in val_str for word in ['муу', 'хангалтгүй', 'тааруу']):
        return 'Муу'
    else:
        return None

def find_class_column(df):
    """Find the column containing class/teacher information"""
    possible_names = ['хүүхдийнхээ суралцдаг ангийг', 'анги', 'класс', 'teacher', 'class']
    
    for col in df.columns:
        col_lower = col.lower()
        if any(name in col_lower for name in possible_names):
            return col
    return None

def display_results(result_df, title, show_charts, min_responses):
    """Helper function to display results"""
    
    st.markdown(f"### 📊 {title} - Статистик")
    col1, col2, col3, col4 = st.columns(4)
    
    total_responses = result_df['Үнэлсэн тоо'].sum()
    avg_positive = result_df['Эерэг (%)'].mean()
    avg_medium = result_df['Дунд (%)'].mean()
    avg_bad = result_df['Муу (%)'].mean()
    
    with col1:
        st.metric("Нийт үнэлгээ", int(total_responses))
    with col2:
        st.metric("Дундаж эерэг", f"{avg_positive:.1f}%", 
                 delta=f"{avg_positive - 50:.1f}%")
    with col3:
        st.metric("Дундаж дунд", f"{avg_medium:.1f}%")
    with col4:
        st.metric("Дундаж муу", f"{avg_bad:.1f}%", 
                 delta=f"-{avg_bad:.1f}%", delta_color="inverse")
    
    if show_charts:
        st.markdown("#### 📈 График")
        
        tab1, tab2, tab3 = st.tabs(["🥧 Ерөнхий", "📊 Асуулт бүрээр", "🏆 Шилдэг/Муу"])
        
        with tab1:
            total_very_good = result_df['Маш сайн (%)'].mean()
            total_good = result_df['Сайн (%)'].mean()
            total_medium = result_df['Дунд (%)'].mean()
            total_bad = result_df['Муу (%)'].mean()
            
            fig_pie = px.pie(
                values=[total_very_good, total_good, total_medium, total_bad],
                names=['Маш сайн', 'Сайн', 'Дунд', 'Муу'],
                color_discrete_sequence=['#27ae60', '#2ecc71', '#f39c12', '#e74c3c']
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with tab2:
            filtered_result = result_df[result_df['Үнэлсэн тоо'] >= min_responses]
            
            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(name='Маш сайн', y=filtered_result['Асуулт'], 
                                     x=filtered_result['Маш сайн (%)'], orientation='h', marker_color='#27ae60'))
            fig_bar.add_trace(go.Bar(name='Сайн', y=filtered_result['Асуулт'], 
                                     x=filtered_result['Сайн (%)'], orientation='h', marker_color='#2ecc71'))
            fig_bar.add_trace(go.Bar(name='Дунд', y=filtered_result['Асуулт'], 
                                     x=filtered_result['Дунд (%)'], orientation='h', marker_color='#f39c12'))
            fig_bar.add_trace(go.Bar(name='Муу', y=filtered_result['Асуулт'], 
                                     x=filtered_result['Муу (%)'], orientation='h', marker_color='#e74c3c'))
            
            fig_bar.update_layout(barmode='stack', xaxis_title="Хувь (%)", yaxis_title="",
                                 height=max(400, len(filtered_result) * 40))
            st.plotly_chart(fig_bar, use_container_width=True)
        
        with tab3:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("##### 🏆 Шилдэг 5")
                top_5 = result_df.nlargest(min(5, len(result_df)), 'Эерэг (%)')
                fig_top = px.bar(top_5, x='Эерэг (%)', y='Асуулт', orientation='h',
                                color='Эерэг (%)', color_continuous_scale='Greens', text='Эерэг (%)')
                fig_top.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
                fig_top.update_layout(height=400, showlegend=False)
                st.plotly_chart(fig_top, use_container_width=True)
            
            with col2:
                st.markdown("##### ⚠️ Анхаарал 5")
                bottom_5 = result_df.nsmallest(min(5, len(result_df)), 'Эерэг (%)')
                fig_bottom = px.bar(bottom_5, x='Эерэг (%)', y='Асуулт', orientation='h',
                                   color='Эерэг (%)', color_continuous_scale='Reds', text='Эерэг (%)')
                fig_bottom.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
                fig_bottom.update_layout(height=400, showlegend=False)
                st.plotly_chart(fig_bottom, use_container_width=True)
    
    st.markdown("#### 📋 Дэлгэрэнгүй хүснэгт")
    
    def color_rows(row):
        if row['Эерэг (%)'] >= 80:
            return ['background-color: #d5f4e6'] * len(row)
        elif row['Муу (%)'] >= 20:
            return ['background-color: #fadbd8'] * len(row)
        return [''] * len(row)
    
    st.dataframe(result_df.style.apply(color_rows, axis=1), use_container_width=True, height=400)

def process_survey_data(df, class_col=None):
    """Process parent satisfaction survey data with class grouping"""
    
    # Identify question columns
    skip_columns = ['Timestamp', 'Email Address', 'Email', 'timestamp']
    question_columns = []
    
    for col in df.columns:
        col_lower = col.lower()
        if (col != class_col and
            not any(skip in col_lower for skip in skip_columns) and
            not 'хүсэлт' in col_lower and
            not 'зөвлөгөө' in col_lower and
            not 'бичнэ үү' in col_lower and
            not 'санал' in col_lower and
            not 'анги' in col_lower and
            'сэтгэл' in col_lower):
            question_columns.append(col)
    
    if not question_columns:
        return None, None, "Судалгааны асуултууд олдсонгүй."
    
    # Overall results
    overall_results = []
    
    # Results by class
    class_results = {}
    
    for col in question_columns:
        # Clean question text
        question = col
        if '. ' in question:
            parts = question.split('. ', 1)
            if len(parts) > 1 and parts[0].replace('.', '').isdigit():
                question_num = parts[0]
                question_text = parts[1]
            else:
                question_num = ''
                question_text = question
        else:
            question_num = ''
            question_text = question
        
        # Overall statistics
        mapped_col = df[col].apply(categorize_response)
        valid_responses = mapped_col[~mapped_col.isin(['Exclude', None])]
        total_valid = len(valid_responses)
        
        if total_valid > 0:
            counts = valid_responses.value_counts()
            
            very_good = counts.get('Маш сайн', 0)
            good = counts.get('Сайн', 0)
            medium = counts.get('Дунд', 0)
            bad = counts.get('Муу', 0)
            
            very_good_pct = (very_good / total_valid) * 100
            good_pct = (good / total_valid) * 100
            medium_pct = (medium / total_valid) * 100
            bad_pct = (bad / total_valid) * 100
            positive_pct = very_good_pct + good_pct
            
            overall_results.append({
                'Дугаар': question_num,
                'Асуулт': question_text,
                'Маш сайн (%)': round(very_good_pct, 1),
                'Сайн (%)': round(good_pct, 1),
                'Дунд (%)': round(medium_pct, 1),
                'Муу (%)': round(bad_pct, 1),
                'Эерэг (%)': round(positive_pct, 1),
                'Үнэлсэн тоо': total_valid
            })
        
        # By class statistics
        if class_col:
            for class_name in df[class_col].dropna().unique():
                class_df = df[df[class_col] == class_name]
                mapped_class = class_df[col].apply(categorize_response)
                valid_class = mapped_class[~mapped_class.isin(['Exclude', None])]
                total_class = len(valid_class)
                
                if total_class > 0:
                    counts_class = valid_class.value_counts()
                    
                    very_good_c = counts_class.get('Маш сайн', 0)
                    good_c = counts_class.get('Сайн', 0)
                    medium_c = counts_class.get('Дунд', 0)
                    bad_c = counts_class.get('Муу', 0)
                    
                    very_good_pct_c = (very_good_c / total_class) * 100
                    good_pct_c = (good_c / total_class) * 100
                    medium_pct_c = (medium_c / total_class) * 100
                    bad_pct_c = (bad_c / total_class) * 100
                    positive_pct_c = very_good_pct_c + good_pct_c
                    
                    if class_name not in class_results:
                        class_results[class_name] = []
                    
                    class_results[class_name].append({
                        'Дугаар': question_num,
                        'Асуулт': question_text,
                        'Маш сайн (%)': round(very_good_pct_c, 1),
                        'Сайн (%)': round(good_pct_c, 1),
                        'Дунд (%)': round(medium_pct_c, 1),
                        'Муу (%)': round(bad_pct_c, 1),
                        'Эерэг (%)': round(positive_pct_c, 1),
                        'Үнэлсэн тоо': total_class
                    })
    
    overall_df = pd.DataFrame(overall_results).sort_values('Эерэг (%)', ascending=False) if overall_results else None
    
    class_dfs = {}
    for class_name, results in class_results.items():
        class_dfs[class_name] = pd.DataFrame(results).sort_values('Эерэг (%)', ascending=False)
    
    return overall_df, class_dfs, None

# Sidebar
st.sidebar.header("📁 Файл оруулах")
uploaded_file = st.sidebar.file_uploader(
    "CSV эсвэл Excel файл сонгох",
    type=['csv', 'xlsx', 'xls'],
    help="Google Forms-оос татаж авсан судалгааны файлаа оруулна уу"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Тохиргоо")
show_charts = st.sidebar.checkbox("График харуулах", value=True)
min_responses = st.sidebar.slider("Хамгийн бага үнэлгээний тоо", 1, 50, 5)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📖 Заавар")
st.sidebar.info(
    """
    **Алхам:**
    1. CSV эсвэл Excel файл оруулна уу
    2. Өгөгдөл багшаар ангилагдана
    3. График болон хүснэгтийг үзнэ үү
    4. Excel файл татаж авна уу
    """
)

# Main content
if uploaded_file is not None:
    try:
        # Read file
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        if file_extension == 'csv':
            df = pd.read_csv(uploaded_file, encoding='utf-8')
            st.success(f"✅ CSV файл уншигдлаа! ({len(df)} хариулт, {len(df.columns)} багана)")
        elif file_extension in ['xlsx', 'xls']:
            excel_file = pd.ExcelFile(uploaded_file)
            
            if len(excel_file.sheet_names) > 1:
                st.sidebar.markdown("---")
                sheet_name = st.sidebar.selectbox("Sheet сонгох:", excel_file.sheet_names)
                df = pd.read_excel(uploaded_file, sheet_name=sheet_name)
            else:
                df = pd.read_excel(uploaded_file)
            
            st.success(f"✅ Excel файл уншигдлаа! ({len(df)} хариулт, {len(df.columns)} багана)")
        
        # Find class column
        class_col = find_class_column(df)
        
        if class_col:
            st.info(f"🎯 Ангийн багана олдлоо: **{class_col}**")
            classes = df[class_col].dropna().unique()
            st.write(f"📚 Нийт {len(classes)} анги/багш олдлоо")
        else:
            st.warning("⚠️ Ангийн багана олдсонгүй. Зөвхөн нийт үр дүнг харуулна.")
        
        # Show data preview
        with st.expander("🔍 Өгөгдлийн урьдчилан үзэх"):
            st.write("**Нийт хариулт:**", len(df))
            st.write("**Баганы тоо:**", len(df.columns))
            st.dataframe(df.head(5), use_container_width=True)
        
        # Process data
        with st.spinner('Өгөгдлийг боловсруулж байна...'):
            overall_df, class_dfs, error_msg = process_survey_data(df, class_col)
        
        if error_msg:
            st.error(f"❌ {error_msg}")
        elif overall_df is not None and len(overall_df) > 0:
            st.success(f"✅ Боловсруулалт дууслаа! ({len(overall_df)} асуулт)")
            
            # Create tabs for overall and by class
            if class_dfs:
                tabs = ["📊 Нийт үр дүн", "👥 Багшаар"] + [f"📖 {cls}" for cls in sorted(class_dfs.keys())]
                tab_objects = st.tabs(tabs)
                
                # Overall results tab
                with tab_objects[0]:
                    display_results(overall_df, "Нийт", show_charts, min_responses)
                
                # Class comparison tab
                with tab_objects[1]:
                    st.markdown("### 👥 Багш бүрийн дундаж үнэлгээ")
                    
                    # Calculate average positive rating for each class
                    class_averages = []
                    for class_name, class_df in class_dfs.items():
                        avg_positive = class_df['Эерэг (%)'].mean()
                        avg_bad = class_df['Муу (%)'].mean()
                        total_responses = class_df['Үнэлсэн тоо'].sum()
                        
                        class_averages.append({
                            'Багш/Анги': class_name,
                            'Дундаж эерэг (%)': round(avg_positive, 1),
                            'Дундаж муу (%)': round(avg_bad, 1),
                            'Нийт үнэлгээ': int(total_responses)
                        })
                    
                    class_avg_df = pd.DataFrame(class_averages).sort_values('Дундаж эерэг (%)', ascending=False)
                    
                    # Display metrics
                    cols = st.columns(min(4, len(class_averages)))
                    for idx, row in enumerate(class_avg_df.head(4).itertuples()):
                        with cols[idx]:
                            st.metric(
                                row._1,  # Class name
                                f"{row._2}%",  # Positive %
                                delta=f"{row._2 - class_avg_df['Дундаж эерэг (%)'].mean():.1f}%"
                            )
                    
                    # Comparison chart
                    if show_charts:
                        st.markdown("#### 📊 Багш бүрийн харьцуулалт")
                        
                        fig_comparison = go.Figure()
                        fig_comparison.add_trace(go.Bar(
                            name='Эерэг үнэлгээ',
                            x=class_avg_df['Багш/Анги'],
                            y=class_avg_df['Дундаж эерэг (%)'],
                            marker_color='#2ecc71',
                            text=class_avg_df['Дундаж эерэг (%)'],
                            texttemplate='%{text:.1f}%',
                            textposition='outside'
                        ))
                        fig_comparison.add_trace(go.Bar(
                            name='Муу үнэлгээ',
                            x=class_avg_df['Багш/Анги'],
                            y=class_avg_df['Дундаж муу (%)'],
                            marker_color='#e74c3c',
                            text=class_avg_df['Дундаж муу (%)'],
                            texttemplate='%{text:.1f}%',
                            textposition='outside'
                        ))
                        
                        fig_comparison.update_layout(
                            xaxis_title="Багш/Анги",
                            yaxis_title="Хувь (%)",
                            height=500,
                            barmode='group'
                        )
                        st.plotly_chart(fig_comparison, use_container_width=True)
                    
                    # Table
                    st.markdown("#### 📋 Дэлгэрэнгүй хүснэгт")
                    
                    def color_class_rows(row):
                        if row['Дундаж эерэг (%)'] >= 80:
                            return ['background-color: #d5f4e6'] * len(row)
                        elif row['Дундаж муу (%)'] >= 20:
                            return ['background-color: #fadbd8'] * len(row)
                        return [''] * len(row)
                    
                    st.dataframe(
                        class_avg_df.style.apply(color_class_rows, axis=1),
                        use_container_width=True
                    )
                
                # Individual class tabs
                for idx, (class_name, class_df) in enumerate(sorted(class_dfs.items()), start=2):
                    with tab_objects[idx]:
                        display_results(class_df, class_name, show_charts, min_responses)
            
            else:
                display_results(overall_df, "Нийт", show_charts, min_responses)
            
            # Download section
            st.markdown("---")
            st.markdown("### 💾 Үр дүн татаж авах")
            
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                overall_df.to_excel(writer, index=False, sheet_name='Нийт үр дүн')
                
                # Add class sheets
                for class_name, class_df in class_dfs.items():
                    # Clean sheet name (Excel has 31 char limit)
                    sheet_name = str(class_name)[:31]
                    class_df.to_excel(writer, index=False, sheet_name=sheet_name)
                
                # Summary
                if class_dfs:
                    class_averages = []
                    for class_name, class_df in class_dfs.items():
                        class_averages.append({
                            'Багш/Анги': class_name,
                            'Дундаж эерэг (%)': round(class_df['Эерэг (%)'].mean(), 1),
                            'Дундаж муу (%)': round(class_df['Муу (%)'].mean(), 1),
                            'Нийт үнэлгээ': int(class_df['Үнэлсэн тоо'].sum())
                        })
                    pd.DataFrame(class_averages).to_excel(writer, index=False, sheet_name='Багшаар хураангуй')
            
            excel_data = output.getvalue()
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.download_button(
                    label="📥 Excel файл татах (Бүх багш)",
                    data=excel_data,
                    file_name="Parent_Survey_Results_By_Class.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
        
    except Exception as e:
        st.error(f"❌ Алдаа гарлаа: {str(e)}")
        
        with st.expander("🔧 Техникийн дэлгэрэнгүй"):
            import traceback
            st.code(traceback.format_exc())

else:
    st.info("👈 Эхлэхийн тулд судалгааны файлаа оруулна уу")
    
    st.markdown("### 📝 Дэмжигдсэн формат")
    st.markdown("""
    - ✅ Google Forms судалгаа (CSV эсвэл Excel)
    - ✅ Багшийн мэдээлэл: "Хүүхдийнхээ суралцдаг ангийг сонгоно уу?" багана
    - ✅ Хариултууд: "Маш сайн", "Сайн", "Дунд", "Муу"
    
    ### 📊 Онцлог:
    - 📊 Нийт үр дүн
    - 👥 Багш бүрийн харьцуулалт
    - 📖 Багш тус бүрийн дэлгэрэнгүй
    - 💾 Багш бүрийн sheet-тэй Excel файл
    """)