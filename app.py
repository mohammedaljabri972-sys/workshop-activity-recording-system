import streamlit as st
import sqlite3
from datetime import date

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Workshop Activity Recording System",
    page_icon="🔧",
    layout="wide"
)

# -----------------------------
# Database
# -----------------------------
conn = sqlite3.connect("workshop.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    serial_no TEXT UNIQUE,
    description TEXT NOT NULL,
    planning_date TEXT NOT NULL,
    actual_date TEXT,
    status TEXT NOT NULL
)
""")

conn.commit()

# -----------------------------
# Generate Serial Number
# -----------------------------
def generate_serial():
    year = date.today().year
    cursor.execute("SELECT COUNT(*) FROM activities")
    count = cursor.fetchone()[0] + 1
    return f"WS-ACT-{year}-{count:04d}"

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("Workshop Activity")
st.sidebar.markdown("### Recording System")

menu = st.sidebar.radio(
    "Menu",
    [
        "Dashboard",
        "Add New Activity",
        "View Activities"
    ]
)

# -----------------------------
# Dashboard
# -----------------------------
if menu == "Dashboard":

    st.title("Workshop Activity Recording System")
    st.subheader("Dashboard")

    cursor.execute("SELECT COUNT(*) FROM activities")
    total = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM activities WHERE status = 'Completed'"
    )
    completed = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM activities WHERE status = 'Non Completed'"
    )
    non_completed = cursor.fetchone()[0]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Activities", total)

    with col2:
        st.metric("Completed", completed)

    with col3:
        st.metric("Non Completed", non_completed)

    st.divider()

    st.subheader("Recent Activities")

    cursor.execute("""
        SELECT serial_no, description, planning_date, actual_date, status
        FROM activities
        ORDER BY id DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()

    if rows:
        st.dataframe(
            rows,
            column_config={
                "serial_no": "Serial No.",
                "description": "Activity Description",
                "planning_date": "Planning Date",
                "actual_date": "Actual Date",
                "status": "Status"
            },
            hide_index=True,
            use_container_width=True
        )
    else:
        st.info("No activities recorded yet.")

# -----------------------------
# Add New Activity
# -----------------------------
elif menu == "Add New Activity":

    st.title("Add New Activity")

    serial_no = generate_serial()

    st.text_input(
        "Serial Number",
        value=serial_no,
        disabled=True
    )

    description = st.text_area(
        "Activity Description",
        placeholder="Enter activity description"
    )

    planning_date = st.date_input(
        "Planning Date",
        value=date.today()
    )

    actual_date = st.date_input(
        "Actual Date",
        value=None
    )

    status = st.selectbox(
        "Status",
        [
            "Completed",
            "Non Completed"
        ]
    )

    if st.button("Save Activity", type="primary"):

        if not description.strip():
            st.error("Please enter the Activity Description.")
        else:
            try:
                actual_date_value = (
                    str(actual_date)
                    if actual_date
                    else ""
                )

                cursor.execute("""
                    INSERT INTO activities
                    (
                        serial_no,
                        description,
                        planning_date,
                        actual_date,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    serial_no,
                    description.strip(),
                    str(planning_date),
                    actual_date_value,
                    status
                ))

                conn.commit()

                st.success(
                    f"Activity {serial_no} saved successfully."
                )

            except sqlite3.IntegrityError:
                st.error("Serial number already exists.")

# -----------------------------
# View Activities
# -----------------------------
elif menu == "View Activities":

    st.title("View Activities")

    search = st.text_input(
        "Search by Serial Number",
        placeholder="Example: WS-ACT-2026-0001"
    )

    if search:
        cursor.execute("""
            SELECT
                serial_no,
                description,
                planning_date,
                actual_date,
                status
            FROM activities
            WHERE serial_no LIKE ?
            ORDER BY id DESC
        """, (f"%{search}%",))
    else:
        cursor.execute("""
            SELECT
                serial_no,
                description,
                planning_date,
                actual_date,
                status
            FROM activities
            ORDER BY id DESC
        """)

    rows = cursor.fetchall()

    if rows:
        st.dataframe(
            rows,
            column_config={
                "serial_no": "Serial No.",
                "description": "Activity Description",
                "planning_date": "Planning Date",
                "actual_date": "Actual Date",
                "status": "Status"
            },
            hide_index=True,
            use_container_width=True
        )
    else:
        st.info("No activities found.")