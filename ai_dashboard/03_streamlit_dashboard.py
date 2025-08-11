# ------------------------ IMPORTS --------------------------------------------------------------------------
import streamlit as st
import pandas as pd
import pyodbc
import io
import bcrypt
import plotly.express as px
from datetime import datetime, timedelta
from packaging import version
from time import perf_counter  # ✅ Added: high-precision timer

# ------------------------ TIMING UTILITIES ------------------------------------------------------------------
# ✅ Added: tiny helpers to keep timing code minimal and readable

def _fmt_secs(s: float) -> str:
    """Format seconds nicely with ms precision for sub-second spans."""
    if s < 1:
        return f"{s*1000:.1f} ms"
    return f"{s:.3f} s"

def display_timings(tab_label: str, t_query: float, t_prep: float, t_render: float):
    """Render a compact, user-friendly timing summary."""
    total = t_query + t_prep + t_render
    st.markdown("---")
    with st.container(border=True):
        st.markdown(f"### ⏱️ Execution Timings — {tab_label}")
        c1, c2, c3, c4 = st.columns([1,1,1,1])
        c1.metric("🗄️ Query", _fmt_secs(t_query))
        c2.metric("🛠️ Preprocessing", _fmt_secs(t_prep))
        c3.metric("🎨 Rendering", _fmt_secs(t_render))
        c4.metric("🧮 Total", _fmt_secs(total))

# ------------------------ DB CONNECTION --------------------------------------------------------------------

def get_connection():
    try:
        server = 'hossam-pc'
        database = 'WindroseSetupFinal888'
        username = 'sa'
        password = 'P@ssw0rd'
        conn_str = f"""
            DRIVER={{ODBC Driver 17 for SQL Server}};
            SERVER={server};
            DATABASE={database};
            UID={username};
            PWD={password};
        """
        return pyodbc.connect(conn_str)
    except Exception as e:
        st.error(f"❌ Database connection failed: {e}")
        return None

# ------------------------ ROLE SELECTION --------------------------------------------------------------------

if "role" not in st.session_state:
    st.session_state["role"] = st.selectbox("👤 Select Role (Dev Only)", ["Admin", "Employee"], key="role_select")

role = st.session_state["role"]

# ------------------------ QUERY EXECUTOR ---------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def run_query(query):
    # NOTE: We keep caching intact. Timings will include either actual DB time or cache retrieval time.
    conn = get_connection()
    if conn is not None:
        try:
            df = pd.read_sql(query, conn)
            conn.close()
            return df
        except Exception as e:
            st.error(f"❌ Query failed: {e}")
            return pd.DataFrame()
    else:
        return pd.DataFrame()

# ------------------------ AUTHENTICATION ---------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def fetch_users():
    query = "SELECT Username, HashedPassword, Role, EmployeeID, EmployeeCode FROM UserAccounts"
    return run_query(query)

def verify_login(employee_code, password):
    df_users = fetch_users()

    # 🔍 DEBUG: Print all employee codes found
    st.write("🔍 All Employee Codes:", df_users['EmployeeCode'].tolist())
    st.write("🔍 Code entered:", employee_code)

    # Case-insensitive match on EmployeeCode
    user_row = df_users[df_users['EmployeeCode'].str.lower() == employee_code.lower()]

    if user_row.empty:
        st.error("❌ No user matched this employee code. Check again.")
        return None

    hashed_pw = user_row.iloc[0]['HashedPassword']
    st.write("🔐 Hashed Password in DB:", hashed_pw)

    if bcrypt.checkpw(password.encode('utf-8'), hashed_pw.encode('utf-8')):
        st.success("✅ Password matched!")
        return {
            "username": user_row.iloc[0]['Username'],
            "role": user_row.iloc[0]['Role'],
            "employee_id": user_row.iloc[0]['EmployeeID'],
            "employee_code": user_row.iloc[0]['EmployeeCode']
        }

    st.error("❌ Password did not match.")
    return None

# ------------------------ LOGIN STATE -----------------------------------------------------------------------

if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False
    st.session_state['role'] = None
    st.session_state['username'] = None
    st.session_state['employee_id'] = None
    st.session_state['employee_code'] = None

if not st.session_state['authenticated']:
    with st.sidebar:
        st.title("🔐 Login")
        employee_code = st.text_input("Employee Code")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user_info = verify_login(employee_code, password)  # 👈 Update function to take code
            if user_info:
                st.session_state['authenticated'] = True
                st.session_state['username'] = user_info['username']
                st.session_state['role'] = user_info['role']
                st.session_state['employee_id'] = user_info['employee_id']
                st.session_state['employee_code'] = user_info['employee_code']  # 👈 new
                st.success("✅ Login successful")
                st.rerun()
            else:
                st.error("❌ Invalid credentials")
    st.stop()

#----------------------TOP BAR -------
top_col1, top_col2 = st.columns([5, 1])

with top_col1:
    st.markdown(f"👤 Logged in as: **{st.session_state['username']} ({st.session_state['employee_code']})**")

with top_col2:
    if st.button("🚪 Logout"):
        st.session_state['authenticated'] = False
        st.session_state['username'] = None
        st.session_state['role'] = None
        st.session_state['employee_id'] = None
        st.session_state['employee_code'] = None
        st.rerun()

# ------------------------ STREAMLIT APP --------------------------------------------------------------------

st.set_page_config(page_title="ElRaed Technology AI Dashboard", layout="wide")
st.title("💼 ElRaed Technology Payroll & Attendance Dashboard")

## ------------------------ TABS SETUP ---------------------------------------------------------------------

# Dynamically generate tab titles based on role
tab_titles = ["🏠 Welcome"]
if role == "Admin":
    tab_titles += ["💰 Salary Summary", "📊 Attendance Analysis", "📑 Reports", "👥 User Management"]
elif role == "Employee":
    tab_titles += ["📊 Attendance Analysis"]

# Show tab selector (horizontal like tabs)
selected_tab = st.radio("📂 Select Section", tab_titles, horizontal=True)

# ------------------------ WELCOME TAB -------------------------------------------------------------------
if selected_tab == "🏠 Welcome":
    # ✅ Timing skeleton for this tab
    t0 = perf_counter()  # Query start
    # (No queries here)
    t1 = perf_counter()  # Query end
    # Preprocessing start
    t2_start = perf_counter()

    # Centered logo
    st.markdown(
        """
        <div style='text-align: center; margin-top: -20px;'>
            <img src='http://www.elraed.com/images/Logo3.png' style='width: 350px;'>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Centered headline
    st.markdown(
        """
        <h1 style='text-align: center;'>👋 Welcome to ElRaed AI Dashboard</h1>
        """,
        unsafe_allow_html=True
    )

    # (No heavy preprocessing required)
    t2 = perf_counter()  # Preprocessing end
    # Rendering start
    t3_start = perf_counter()

    # Company overview and dashboard purpose
    st.markdown("""
    ### 🏢 About ElRaed Technology  
    El Raed for Information Technology is part of a renowned group of IT companies founded in **1999** (as a unified enterprise), officially incorporated in **2006** as a Cairo‑based IT consulting and enterprise solutions firm :contentReference[oaicite:1]{index=1}.  
    Specializing in **Microsoft Dynamics ERP implementations**—including Dynamics RMS, GP, AX, and 365—ElRaed has supported major retail chains with thousands of branches across Egypt since 2006 :contentReference[oaicite:2]{index=2}.

    ---
    ### 📊 Dashboard Purpose  
    - Real-time analysis of employee attendance behavior (delays, overtime, early leaves).  
    - Comprehensive salary summary by department, division, and time period.  
    - Weekly/monthly performance reports for HR and payroll review.  
    - Exportable insights to support data-driven decision-making.

    ---
    ### 📌 How to Use  
    Navigate through the tabs at the top:  
    1. **Salary Summary** – overview of salary metrics and breakdowns  
    2. **Attendance Analysis** – explore detailed attendance data with filters  
    3. **Reports** – view top performers and anomalies over the selected period

    For help or support, reach out to the IT support team.
    """)

    t3 = perf_counter()  # Rendering end
    # ✅ Show timings
    display_timings("Welcome", t1 - t0, t2 - t2_start, t3 - t3_start)

# ------------------------ SALARY TAB ------------------------------------------------------------------------
if selected_tab == "💰 Salary Summary" and role == "Admin":
    # ✅ Timers
    t0 = perf_counter()  # Query start
    st.subheader("💵 Total Salary by Department and Division")

    salary_query = """
                SELECT
                U.Username,
                P.PayMonth,
                P.PayYear,
                D.ArName AS Department,
                DIV.ArName AS Division,
                P.BasicSalary,
                P.TotalIncome
             FROM dbo.PaySlip P
                LEFT JOIN dbo.Departments D ON D.ID = P.DepartmentID
                LEFT JOIN dbo.Divisions DIV ON DIV.ID = P.DivisionID
                LEFT JOIN dbo.UserAccounts U ON U.EmployeeID = P.EmployeeID
    """

    # --- Queries ---
    df_salary = run_query(salary_query)
    t1 = perf_counter()  # Query end

    # --- Preprocessing ---
    t2_start = perf_counter()
    if not df_salary.empty:
        # Calculated Fields
        df_salary['Allowances'] = df_salary['TotalIncome'] * 0.2
        df_salary['Taxes'] = df_salary['TotalIncome'] * 0.1
        df_salary['Deductions'] = df_salary['TotalIncome'] * 0.05
        df_salary['OtherDeductions'] = df_salary['TotalIncome'] * 0.03
        df_salary['TotalDeductions'] = df_salary[['Taxes', 'Deductions', 'OtherDeductions']].sum(axis=1)
        df_salary['NetSalary'] = df_salary['TotalIncome'] - df_salary['TotalDeductions']

        num_cols = ['BasicSalary', 'Allowances', 'Taxes', 'Deductions', 'OtherDeductions', 'TotalIncome', 'TotalDeductions', 'NetSalary']
        df_salary[num_cols] = df_salary[num_cols].apply(pd.to_numeric, errors='coerce')

        # Filters
        st.markdown("---")
        st.markdown("### 🔎 Filter Salary Records")
        with st.expander("Click to Filter"):
            depts = st.multiselect("Department", df_salary['Department'].dropna().unique())
            divs = st.multiselect("Division", df_salary['Division'].dropna().unique())
            years = st.multiselect("PayYear", df_salary['PayYear'].unique())
            months = st.multiselect("PayMonth", df_salary['PayMonth'].unique())

        filtered_salary = df_salary.copy()
        if depts:
            filtered_salary = filtered_salary[filtered_salary['Department'].isin(depts)]
        if divs:
            filtered_salary = filtered_salary[filtered_salary['Division'].isin(divs)]
        if years:
            filtered_salary = filtered_salary[filtered_salary['PayYear'].isin(years)]
        if months:
            filtered_salary = filtered_salary[filtered_salary['PayMonth'].isin(months)]

        df_display = filtered_salary.copy().round(2)
        total_row = pd.DataFrame(df_display[num_cols].sum()).T

        # Fill all the other columns with 'Total' or None
        for col in df_display.columns:
            if col not in total_row.columns:
                total_row[col] = 'Total' if col in ['PayMonth', 'PayYear', 'Department', 'Division', 'Username'] else None
        total_row = total_row[df_display.columns]
        df_display = pd.concat([df_display, total_row], ignore_index=True)
    t2 = perf_counter()  # Preprocessing end

    # --- Rendering ---
    t3_start = perf_counter()
    if not df_salary.empty:
        st.write("Filtered Records:", filtered_salary.shape[0])

        col1, col2, col3 = st.columns(3)
        col1.metric("📗 Total Payroll", f"{filtered_salary['TotalIncome'].sum():,.2f}")
        col2.metric("📄 Total Deductions", f"{filtered_salary['TotalDeductions'].sum():,.2f}")
        col3.metric("💰 Net Paid", f"{filtered_salary['NetSalary'].sum():,.2f}")

        st.subheader("🧾 Salary Breakdown Table")
        st.dataframe(df_display, use_container_width=True)

        # Charts
        agg_salary = filtered_salary.groupby(['Department', 'Division'], as_index=False)[['TotalIncome', 'TotalDeductions', 'NetSalary']].sum()
        fig = px.bar(
            agg_salary, x='Department', y='NetSalary',
            color='Division', barmode='group',
            title='🏢 Net Salary by Department and Division'
        )
        st.plotly_chart(fig, use_container_width=True)

        if 'PayYear' in filtered_salary.columns and 'PayMonth' in filtered_salary.columns:
            filtered_salary['Date'] = pd.to_datetime(
                filtered_salary['PayYear'].astype(str) + '-' + filtered_salary['PayMonth'].astype(str) + '-01',
                errors='coerce'
            )
            trend = filtered_salary.groupby('Date')['NetSalary'].sum().reset_index()
            fig_trend = px.line(trend, x='Date', y='NetSalary', title="📈 Net Salary Trend Over Time")
            st.plotly_chart(fig_trend, use_container_width=True)

        dept_share = filtered_salary.groupby('Department')['NetSalary'].sum().reset_index()
        fig_pie_dept = px.pie(dept_share, names='Department', values='NetSalary', title='🥧 Net Salary Share by Department')
        st.plotly_chart(fig_pie_dept, use_container_width=True)

        year_totals = filtered_salary.groupby('PayYear')['NetSalary'].sum().reset_index()
        fig_bar_year = px.bar(year_totals, x='PayYear', y='NetSalary', title='🗖 Net Salary by Year', text_auto='.2s')
        st.plotly_chart(fig_bar_year, use_container_width=True)

        csv_salary = filtered_salary.to_csv(index=False).encode('utf-8')
        st.download_button("📅 Download Filtered Salary Data as CSV", data=csv_salary, file_name='filtered_salary.csv', mime='text/csv')
    else:
        st.error("❌ No salary data available.")
    t3 = perf_counter()  # Rendering end

    # ✅ Show timings
    display_timings("Salary Summary", t1 - t0, t2 - t2_start, t3 - t3_start)

# ------------------------ ATTENDANCE TAB -------------------------------------------------------------------

if selected_tab == "📊 Attendance Analysis":
    st.subheader("⏱ Attendance Summary")

    # Queries
    attendance_query = "SELECT * FROM AttendanceDetails"
    attendance_header_query = "SELECT ID as HeaderID, EmployeeID FROM Attendance"
    employee_query = "SELECT ID as EmpID, ArName as FullName, EnName as EnglishName FROM Employees"
    department_query = "SELECT ID as DeptID, ArName as DepartmentName FROM Departments"

    # ✅ Timing: total query time (sum of individual queries)
    total_query_time = 0.0

    start = perf_counter()
    df_attendance = run_query(attendance_query)
    q = perf_counter() - start; total_query_time += q

    start = perf_counter()
    df_header = run_query(attendance_header_query)
    q = perf_counter() - start; total_query_time += q

    start = perf_counter()
    df_employees = run_query(employee_query)
    q = perf_counter() - start; total_query_time += q

    start = perf_counter()
    df_departments = run_query(department_query)
    q = perf_counter() - start; total_query_time += q

    # ✅ Start preprocessing timer right before any data wrangling
    prep_start = perf_counter()

    if not df_attendance.empty and not df_header.empty and not df_employees.empty and not df_departments.empty:
        # Merge data
        df_attendance = pd.merge(df_attendance, df_header, left_on='AttendanceHeaderId', right_on='HeaderID', how='left')
        df_attendance = pd.merge(df_attendance, df_employees, left_on='EmployeeID', right_on='EmpID', how='left')
        df_attendance = pd.merge(df_attendance, df_departments, left_on='DepartmentId', right_on='DeptID', how='left')
        df_attendance.drop(columns=['HeaderID', 'EmpID', 'DeptID'], inplace=True)

        # Filter for logged-in employee
        if role == "Employee":
            employee_id = st.session_state.get("employee_id")
            df_attendance = df_attendance[df_attendance['EmployeeID'] == employee_id]

        # Reorder
        first_cols = ['FullName', 'EmployeeID']
        remaining_cols = [col for col in df_attendance.columns if col not in first_cols]
        df_attendance = df_attendance[first_cols + remaining_cols]

        st.markdown("---")

        # ---- Filters (robust defaults to last N months) ----
        # Convert once so we can compute min/max and filter
        df_attendance['Date'] = pd.to_datetime(df_attendance['Date'], errors='coerce')
        min_date = df_attendance['Date'].min()
        max_date = df_attendance['Date'].max()

        # Fallbacks if dates are missing
        if pd.isna(min_date) or pd.isna(max_date):
            today = pd.Timestamp.today().normalize()
            min_date = today - pd.DateOffset(months=6)
            max_date = today

        DEFAULT_MONTHS = 6  # ← change to 6 for last 6 months by default
        default_start = max_date - pd.DateOffset(months=DEFAULT_MONTHS)
        if default_start < min_date:
            default_start = min_date

        # Initialize defaults so they always exist (even if not Admin)
        start_date = default_start.date()
        end_date = max_date.date()
        dept_filter, name_filter = [], []

        if role == "Admin":
            with st.expander("🔎 Filter Records"):
                dept_filter = st.multiselect(
                    "Select Departments", df_attendance['DepartmentName'].dropna().unique()
                )
                name_filter = st.multiselect(
                    "Select Employee Names", df_attendance['FullName'].dropna().unique()
                )
                start_date = st.date_input("Start Date", value=start_date, key="att_start_date")
                end_date = st.date_input("End Date", value=end_date, key="att_end_date")

        # Apply filters
        filtered_df = df_attendance[
            (df_attendance['Date'] >= pd.to_datetime(start_date)) &
            (df_attendance['Date'] <= pd.to_datetime(end_date))
        ]
        if dept_filter:
            filtered_df = filtered_df[filtered_df['DepartmentName'].isin(dept_filter)]
        if name_filter:
            filtered_df = filtered_df[filtered_df['FullName'].isin(name_filter)]

        st.metric("📄 Filtered Records", f"{filtered_df.shape[0]:,}")

        # ---- Delay & Overtime Calculation ----
        df_viz = filtered_df.copy()
        if 'DelayTime' in df_viz.columns:
            df_viz['DelayTime'] = pd.to_datetime(df_viz['DelayTime'].astype(str), format='%H:%M:%S', errors='coerce')
            df_viz['DelayMinutes'] = df_viz['DelayTime'].dt.hour * 60 + df_viz['DelayTime'].dt.minute

        if 'OverTime' in df_viz.columns:
            df_viz['OverTime'] = pd.to_datetime(df_viz['OverTime'].astype(str), format='%H:%M:%S', errors='coerce')
            df_viz['OvertimeMinutes'] = df_viz['OverTime'].dt.hour * 60 + df_viz['OverTime'].dt.minute

        # --- KPIs and Summary for Employees ---
        if role == "Employee":
            total_days = df_viz['Date'].nunique()
            total_delay = df_viz['DelayMinutes'].sum() if 'DelayMinutes' in df_viz else 0
            total_overtime = df_viz['OvertimeMinutes'].sum() if 'OvertimeMinutes' in df_viz else 0
            avg_delay = total_delay / total_days if total_days > 0 else 0
            avg_overtime = total_overtime / total_days if total_days > 0 else 0

            col1, col2, col3 = st.columns(3)
            col1.metric("📅 Days Attended", total_days)
            col2.metric("⏱️ Total Delay (min)", f"{total_delay:.0f}")
            col3.metric("⏳ Total Overtime (min)", f"{total_overtime:.0f}")

            col4, col5 = st.columns(2)
            col4.metric("🟠 Avg Delay/Day", f"{avg_delay:.1f} min")
            col5.metric("🟢 Avg Overtime/Day", f"{avg_overtime:.1f} min")

            st.markdown("### 📈 Performance Progress")
            target_delay, target_ot = 30, 60
            delay_progress = min(avg_delay / target_delay, 1.0)
            ot_progress = min(avg_overtime / target_ot, 1.0)
            st.progress(delay_progress, text=f"Delay Target: {avg_delay:.1f}/{target_delay} min/day")
            st.progress(ot_progress, text=f"Overtime Goal: {avg_overtime:.1f}/{target_ot} min/day")

        # ✅ Preprocessing ends right before we start rendering the main visuals
        preprocessing_time = perf_counter() - prep_start

        # ✅ Rendering timer starts immediately before UI-heavy outputs
        render_start = perf_counter()

        # Show only a limited number of rows for performance
        if role == "Admin":
            MAX_ROWS = st.slider("Number of rows to display", min_value=100, max_value=100000, step=100, value=1000)
        else:
            MAX_ROWS = 100000
        preview_df = filtered_df.sort_values("Date", ascending=False).head(MAX_ROWS)

        st.subheader(f":busts_in_silhouette: Attendance Records (First {MAX_ROWS} Rows)")
        st.dataframe(preview_df, use_container_width=True)

        # ---- Charts (Admin only) ----
        if role == "Admin":
            if 'DelayMinutes' in df_viz.columns:
                delay_bar = df_viz.groupby('DepartmentName')['DelayMinutes'].sum().reset_index()
                fig_delay = px.bar(delay_bar, x='DepartmentName', y='DelayMinutes',
                                   title='⏳ Total Delay Minutes by Department')
                st.plotly_chart(fig_delay, use_container_width=True)

            if 'OvertimeMinutes' in df_viz.columns:
                ot_bar = df_viz.groupby('DepartmentName')['OvertimeMinutes'].sum().reset_index()
                fig_ot = px.bar(ot_bar, x='DepartmentName', y='OvertimeMinutes',
                                 title='⏱ Total Overtime by Department')
                st.plotly_chart(fig_ot, use_container_width=True)

        # Save for Reports tab
        st.session_state['filtered_attendance'] = df_viz.copy()

        # -- CSV Export (with BOM) --
        csv_attendance = filtered_df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            "📅 Download Filtered Attendance as CSV",
            data=csv_attendance,
            file_name='filtered_attendance.csv',
            mime='text/csv'
        )

        # -- Excel Export --
        excel_buffer_att = io.BytesIO()
        with pd.ExcelWriter(excel_buffer_att, engine='xlsxwriter') as writer:
            filtered_df.to_excel(writer, index=False, sheet_name='Attendance')

        st.download_button(
            "📊 Download Filtered Attendance as Excel",
            data=excel_buffer_att.getvalue(),
            file_name='filtered_attendance.xlsx',
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

        # ✅ Rendering ends after last UI element in this tab
        rendering_time = perf_counter() - render_start

        # ✅ Final summary shown at end of tab
        st.markdown("---")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🗄️ Query Time (total)", _fmt_secs(total_query_time))
        c2.metric("🛠️ Preprocessing Time", _fmt_secs(preprocessing_time))
        c3.metric("🎨 Rendering Time", _fmt_secs(rendering_time))
        c4.metric("🧮 Total", _fmt_secs(total_query_time + preprocessing_time + rendering_time))

    else:
        # ✅ Even when data missing, we still close preprocessing timer and show summary
        preprocessing_time = perf_counter() - prep_start
        rendering_time = 0.0
        st.error("❌ Could not load attendance data.")
        st.markdown("---")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🗄️ Query Time (total)", _fmt_secs(total_query_time))
        c2.metric("🛠️ Preprocessing Time", _fmt_secs(preprocessing_time))
        c3.metric("🎨 Rendering Time", _fmt_secs(rendering_time))
        c4.metric("🧮 Total", _fmt_secs(total_query_time + preprocessing_time + rendering_time))

# ------------------------ REPORTS TAB -----------------------------------------------------------------------
if selected_tab == "📑 Reports" and role == "Admin":
    # ✅ Timers
    t0 = perf_counter()  # Query start (no new DB calls; reports rely on session_state)
    # (No queries here; using data prepared earlier)
    t1 = perf_counter()  # Query end

    # --- Preprocessing ---
    t2_start = perf_counter()   
    st.subheader("📆 Weekly & Monthly Attendance Reports")

    has_src = ('filtered_attendance' in st.session_state and
               isinstance(st.session_state['filtered_attendance'], pd.DataFrame) and
               not st.session_state['filtered_attendance'].empty)

    if has_src:
        df_attendance = st.session_state['filtered_attendance']

        # Use max date in filtered data as reference instead of today's date
        max_date = df_attendance['Date'].max()
        one_week_ago = max_date - timedelta(days=7)
        one_month_ago = max_date - timedelta(days=30)

        df_week = df_attendance[(df_attendance['Date'] >= one_week_ago) & (df_attendance['Date'] <= max_date)]
        df_month = df_attendance[(df_attendance['Date'] >= one_month_ago) & (df_attendance['Date'] <= max_date)]

        def top_employees(df, metric):
            return df.groupby(['FullName'])[[metric]].sum().sort_values(by=metric, ascending=False).head(5).reset_index()
    t2 = perf_counter()  # Preprocessing end

    # --- Rendering ---
    t3_start = perf_counter()
    if has_src:
        st.markdown("### 🏆 Top Overtime (This Week)")
        st.dataframe(top_employees(df_week, 'OvertimeMinutes'))

        st.markdown("### 🏆 Top Overtime (This Month)")
        st.dataframe(top_employees(df_month, 'OvertimeMinutes'))

        st.markdown("### 🚨 Frequent Late Employees (This Week)")
        st.dataframe(top_employees(df_week, 'DelayMinutes'))
    else:
        st.warning("No filtered attendance data available for reports. Please use the Attendance tab first.")
    t3 = perf_counter()  # Rendering end

    # ✅ Show timings
    display_timings("Reports", t1 - t0, t2 - t2_start, t3 - t3_start)

# ------------------------ USER MANAGEMENT -------------------------------------------------------------------
if selected_tab == "👥 User Management" and role == "Admin":
    # ✅ Timers
    t0 = perf_counter()  # Query start
    st.subheader("👥 Manage Users")
    df_users = run_query("SELECT * FROM UserAccounts")
    t1 = perf_counter()  # Query end

    # --- Preprocessing ---
    t2_start = perf_counter()
    usernames = df_users['Username'].tolist() if not df_users.empty else []
    t2 = perf_counter()  # Preprocessing end

    # --- Rendering ---
    t3_start = perf_counter()
    st.markdown("### ➕ Add New User")
    with st.form("add_user_form"):
        new_username = st.text_input("Username")
        new_password = st.text_input("Password", type="password")
        new_role = st.selectbox("Role", ["Employee", "HR", "Admin"])
        new_emp_id = st.text_input("Employee ID (optional)")
        submit_user = st.form_submit_button("Add User")
    if submit_user:
        try:
            hashed_pw = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO UserAccounts (Username, HashedPassword, Role, EmployeeID)
                VALUES (?, ?, ?, ?)
            """, new_username, hashed_pw, new_role, new_emp_id if new_emp_id else None)
            conn.commit()
            conn.close()
            st.success(f"✅ User '{new_username}' added successfully")
            st.rerun()
        except Exception as e:
            st.error(f"❌ Error adding user: {e}")

    st.markdown("### ✏️ Edit / 🗑 Delete Users")
    if usernames:
        selected_user = st.selectbox("Select User", usernames)
        user_row = df_users[df_users['Username'] == selected_user].iloc[0]
        with st.form("edit_user_form"):
            new_username_edit = st.text_input("Username", user_row['Username'])
            new_password_edit = st.text_input("New Password (leave blank to keep)", type="password")
            new_role_edit = st.selectbox("Role", ["Employee", "HR", "Admin"], index=["Employee", "HR", "Admin"].index(user_row['Role']))
            update_btn = st.form_submit_button("Update User")
            delete_btn = st.form_submit_button("Delete User")

        if update_btn:
            try:
                conn = get_connection()
                cursor = conn.cursor()
                if new_password_edit:
                    hashed_pw = bcrypt.hashpw(new_password_edit.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                    cursor.execute("""
                        UPDATE UserAccounts SET Username=?, HashedPassword=?, Role=? WHERE Username=?
                    """, new_username_edit, hashed_pw, new_role_edit, selected_user)
                else:
                    cursor.execute("""
                        UPDATE UserAccounts SET Username=?, Role=? WHERE Username=?
                    """, new_username_edit, new_role_edit, selected_user)
                conn.commit()
                conn.close()
                st.success("✅ User updated successfully")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error updating user: {e}")

        if delete_btn:
            if selected_user == st.session_state['username']:
                st.warning("⚠️ You cannot delete your own account!")
            else:
                try:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM UserAccounts WHERE Username=?", selected_user)
                    conn.commit()
                    conn.close()
                    st.success("🗑 User deleted successfully")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error deleting user: {e}")
    else:
        st.info("No users found.")

    st.dataframe(df_users, use_container_width=True)
    t3 = perf_counter()  # Rendering end

    # ✅ Show timings
    display_timings("User Management", t1 - t0, t2 - t2_start, t3 - t3_start)
# ------------------------ END OF APP ------------------------------------------------------------------------