
import os
from datetime import date
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st
import calculation

st.set_page_config(page_title="Bifacial PV Assessment", page_icon="☀️", layout="wide")

DATA_DIR = "data"
DATA_FILE = os.path.join(DATA_DIR, "experimental_data.csv")
COLUMNS = [
    "Record ID", "Measurement Date", "Ground Surface", "Solar Irradiance",
    "Ambient Temperature", "PV Temperature", "Weather", "Voc", "Vmp",
    "Isc", "Imp", "Output Power"
]
SURFACES = ["Grass", "Tar / Asphalt", "Silver Tarpaulin"]
WEATHER = ["Sunny", "Partly Cloudy", "Cloudy"]


def ensure_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DATA_FILE):
        pd.DataFrame(columns=COLUMNS).to_csv(DATA_FILE, index=False)


def load_data():
    ensure_file()
    try:
        df = pd.read_csv(DATA_FILE)
    except pd.errors.EmptyDataError:
        df = pd.DataFrame()
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = None
    return df[COLUMNS]


def save_data(df):
    ensure_file()
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = None
    df[COLUMNS].to_csv(DATA_FILE, index=False)


if "pv_df" not in st.session_state:
    st.session_state.pv_df = load_data()



st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #F4F7FC;
    background-image:
        linear-gradient(
            to bottom,
            rgba(10, 65, 130, 0.12),
            rgba(244, 247, 252, 0.96) 280px
        ),
        url("https://images.unsplash.com/photo-1509391366360-2e959784a276");
    background-size: 100% 280px, 100% 280px;
    background-position: top center;
    background-repeat: no-repeat;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1440px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E8EDF4;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E7ECF3;
    border-radius: 14px;
    padding: 18px;
    box-shadow: 0 3px 12px rgba(20, 50, 90, 0.04);
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: #17365D;
}

/* Headings */
h1, h2, h3 {
    color: #17365D;
}

/* Data tables */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

/* Buttons */
.stButton > button {
    border-radius: 8px;
    border: 1px solid #1D70D6;
    background-color: #1D70D6;
    color: white;
}

.stButton > button:hover {
    background-color: #1557A8;
    color: white;
    border-color: #1557A8;
}

</style>
""", unsafe_allow_html=True)



def get_df():
    return st.session_state.pv_df.copy()


def normalised_efficiency(row):
    return calculation.calculate_normalised_efficiency(
        float(row["Output Power"]), float(row["Solar Irradiance"])
    )

def absolute_percentage_error(row):
    results = calculation.calculate_pv_performance(
        ground_surface=row["Ground Surface"],
        solar_irradiance=float(row["Solar Irradiance"]),
        pv_temperature=float(row["PV Temperature"]),
        voltage=float(row["Vmp"]),
        current=float(row["Imp"]),
        measured_output_power=float(row["Output Power"])
    )

    return abs(results["Percentage Error (%)"])


# SIDEBAR DESIGN
st.sidebar.markdown("""
<div style="text-align:center; padding:15px 5px 20px 5px;">
<div style="background:linear-gradient(135deg,#1675D1,#073B82); width:65px; height:65px; border-radius:18px; display:flex; align-items:center; justify-content:center; margin:auto; color:white; font-size:32px; font-weight:bold; box-shadow:0 4px 12px rgba(0,60,130,0.2);">
☀
</div>
<h2 style="margin-top:12px; margin-bottom:2px; color:#17365D;">
Bifacial PV
</h2>
<p style="font-size:12px; color:#7B8794; margin-top:0;">
Performance Assessment System
</p>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio("MAIN MENU", [
    "Dashboard",
    "Data Input",
    "Solar Calculation",
    "Performance Analysis",
    "Data History",
    "Export Report"
])

st.sidebar.divider()

st.sidebar.markdown("""
<div style="padding:10px 5px;">
<p style="font-size:11px; color:#8793A1; letter-spacing:1px;">
PV MODULE INFORMATION
</p>
<h4 style="color:#17365D; margin-bottom:5px;">
LR8-66HGD-605M
</h4>
<p style="font-size:14px; color:#34495E;">
<b>Rated Power:</b> 605 W<br>
<b>Technology:</b> Bifacial PV<br>
<b>Location:</b> FKEE, UTHM
</p>
<div style="background:#EAF2FC; padding:10px; border-radius:8px; color:#245A91; font-size:12px;">
FYP Project | UTHM
</div>
</div>
""", unsafe_allow_html=True)




# DASHBOARD
if page == "Dashboard":
    df = get_df()
    st.title("Dashboard")
    st.caption("Monitor bifacial PV performance under different ground surface conditions.")
    st.divider()
    st.subheader("Overview")

    latest = f"{float(df.iloc[-1]['Output Power']):,.2f} W" if not df.empty else "—"
    average = f"{pd.to_numeric(df['Output Power'], errors='coerce').mean():,.2f} W" if not df.empty else "—"
    surfaces = df["Ground Surface"].nunique() if not df.empty else 0

    a, b, c, d = st.columns(4)
    a.metric("Total Records", len(df))
    b.metric("Ground Surfaces", surfaces)
    c.metric("Latest Output Power", latest)
    d.metric("Average Output Power", average)

    st.divider()
    left, right = st.columns([1.3, 1])
    with left:
        st.subheader("Ground Surface Conditions")
        st.dataframe(pd.DataFrame({
            "Ground Surface": SURFACES,
            "Condition": ["Ground 01", "Ground 02", "Ground 03"]
        }), use_container_width=True, hide_index=True)
    with right:
        st.subheader("System Information")
        st.write("**PV Technology:** Bifacial Photovoltaic")
        st.write("**PV Module:** LR8-66HGD-605M")
        st.write("**Rated Power:** 605 W")
        st.write("**Location:** FKEE, UTHM")

    st.divider()
    st.subheader("Performance Monitoring")
    if df.empty:
        st.info("Add experimental measurements to display performance charts.")
    else:
        left, right = st.columns(2)
        pwr = df.groupby("Ground Surface", as_index=False)["Output Power"].mean()
        fig1 = px.bar(pwr, x="Ground Surface", y="Output Power", text_auto=".2f",
                      title="Average PV Output Power",
                      labels={"Output Power": "Average Output Power (W)"})
        fig1.update_layout(showlegend=False)
        left.plotly_chart(fig1, use_container_width=True)

        temp = df.copy()
        temp["Normalised Efficiency"] = temp.apply(normalised_efficiency, axis=1)
        eff = temp.groupby("Ground Surface", as_index=False)["Normalised Efficiency"].mean()
        fig2 = px.bar(eff, x="Ground Surface", y="Normalised Efficiency", text_auto=".4f",
                      title="Average Normalised Efficiency")
        fig2.update_layout(showlegend=False)
        right.plotly_chart(fig2, use_container_width=True)

        st.divider()

        # Graph 3
        error_df = df.copy()
        error_df["Absolute Percentage Error (%)"] = error_df.apply(
            absolute_percentage_error, axis=1
        )

        error_data = (
            error_df.groupby("Ground Surface", as_index=False)
            ["Absolute Percentage Error (%)"]
            .mean()
        )

        fig3 = px.bar(
            error_data,
            x="Ground Surface",
            y="Absolute Percentage Error (%)",
            text_auto=".2f",
            title="Average Absolute Percentage Error by Ground Surface"
        )

        fig3.update_layout(showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)
# DATA INPUT
elif page == "Data Input":
    st.title("Data Input")
    st.caption("Enter the measured environmental and electrical parameters.")
    st.divider()

    with st.form("input_form", clear_on_submit=True):
        st.subheader("Measurement Information")
        a, b = st.columns(2)
        with a:
            measured_date = st.date_input("Measurement Date", value=date.today())
            surface = st.selectbox("Ground Surface", SURFACES)
        with b:
            weather = st.selectbox("Weather Condition", WEATHER)

        st.divider()
        st.subheader("Environmental Parameters")
        a, b = st.columns(2)
        with a:
            irradiance = st.number_input("Solar Irradiance (W/m²)", min_value=0.0, value=0.0, step=0.1)
            ambient = st.number_input("Ambient Temperature (°C)", value=25.0, step=0.1)
        with b:
            pv_temp = st.number_input("PV Cell Temperature (°C)", value=25.0, step=0.1)

        st.divider()
        st.subheader("Electrical Parameters")
        a, b = st.columns(2)
        with a:
            voc = st.number_input("Open Circuit Voltage - Voc (V)", min_value=0.0, value=0.0, step=0.1)
            vmp = st.number_input("Maximum Power Voltage - Vmp (V)", min_value=0.0, value=0.0, step=0.1)
        with b:
            isc = st.number_input("Short Circuit Current - Isc (A)", min_value=0.0, value=0.0, step=0.1)
            imp = st.number_input("Maximum Power Current - Imp (A)", min_value=0.0, value=0.0, step=0.1)

        output_power = vmp * imp
        st.divider()
        st.metric("Calculated Output Power", f"{output_power:,.2f} W")
        submitted = st.form_submit_button("Save Experimental Data", type="primary", use_container_width=True)

    if submitted:
        if irradiance <= 0 or vmp <= 0 or imp <= 0:
            st.error("Please enter valid Solar Irradiance, Vmp and Imp values.")
        else:
            df = get_df()
            record = {
                "Record ID": pd.Timestamp.now().strftime("PV-%Y%m%d-%H%M%S-%f"),
                "Measurement Date": measured_date.isoformat(),
                "Ground Surface": surface,
                "Solar Irradiance": irradiance,
                "Ambient Temperature": ambient,
                "PV Temperature": pv_temp,
                "Weather": weather,
                "Voc": voc, "Vmp": vmp, "Isc": isc, "Imp": imp,
                "Output Power": output_power
            }
            df = pd.concat([df, pd.DataFrame([record])], ignore_index=True)
            save_data(df)
            st.session_state.pv_df = df
            st.success("Experimental data saved successfully.")
            st.caption("The record has been saved in data/experimental_data.csv.")



# SOLAR CALCULATION
elif page == "Solar Calculation":
    st.title("Solar Calculation")
    st.caption("Calculate bifacial PV performance using a saved experimental record.")
    st.divider()

    df = get_df()

    if df.empty:
        st.info("No experimental data is available. Add a record in Data Input first.")

    else:
        df = df.reset_index(drop=True)

        labels = [
            f"{r['Measurement Date']} | {r['Ground Surface']} | {r['Record ID']}"
            for _, r in df.iterrows()
        ]

        choice = st.selectbox("Select Experimental Record", labels)
        row = df.iloc[labels.index(choice)]

        a, b, c = st.columns(3)
        a.metric("Ground Surface", str(row["Ground Surface"]))
        b.metric("Solar Irradiance", f"{float(row['Solar Irradiance']):.3f} W/m²")
        c.metric("Measured Output Power", f"{float(row['Output Power']):.3f} W")

        with st.expander("View recorded parameters"):
            st.dataframe(
                pd.DataFrame({
                    "Parameter": row.index,
                    "Value": row.astype(str).values
                }),
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        st.subheader("PV Module Information")

        area = st.number_input(
            "PV Module Area (m²)",
            min_value=0.0,
            value=0.0,
            step=0.01
        )

        st.caption(
            "Module area is used for the optional PV conversion-efficiency calculation."
        )

        if st.button("Calculate PV Performance", type="primary", use_container_width=True):

            irr = float(row["Solar Irradiance"])
            vmp_value = float(row["Vmp"])
            imp_value = float(row["Imp"])
            power = float(row["Output Power"])

            if irr <= 0 or vmp_value <= 0 or imp_value <= 0:
                st.error("The selected record contains invalid measurement values.")

            else:
                result = calculation.calculate_pv_performance(
                    ground_surface=str(row["Ground Surface"]),
                    solar_irradiance=irr,
                    pv_temperature=float(row["PV Temperature"]),
                    voltage=vmp_value,
                    current=imp_value,
                    module_area=area if area > 0 else None,
                    measured_output_power=power
                )

                st.success("Calculation completed.")

                st.subheader("Performance Results")

                a, b, c = st.columns(3)
                a.metric(
                    "PV Output Power",
                    f"{result['PV Output Power (W)']:.3f} W"
                )
                b.metric(
                    "Estimated Maximum Power",
                    f"{result['Estimated Maximum Power (W)']:.3f} W"
                )
                c.metric(
                    "PV Efficiency",
                    f"{result['PV Efficiency (%)']:.3f} %"
                )

                st.divider()
                st.subheader("Bifacial PV Parameters")

                a, b = st.columns(2)
                a.metric("Ground Albedo", f"{result['Ground Albedo']:.3f}")
                b.metric("View Factor", f"{result['View Factor']:.3f}")

                a, b = st.columns(2)
                a.metric("Irradiance Factor", f"{result['Irradiance Factor']:.3f}")
                b.metric("Temperature Factor", f"{result['Temperature Factor']:.3f}")

                a, b = st.columns(2)
                a.metric(
                    "Estimated Rear Irradiance",
                    f"{result['Estimated Rear Irradiance (W/m2)']:.3f} W/m²"
                )
                b.metric(
                    "Total Effective Irradiance",
                    f"{result['Total Effective Irradiance (W/m2)']:.3f} W/m²"
                )

                a, b = st.columns(2)
                a.metric(
                    "Theoretical Bifacial Gain",
                    f"{result['Theoretical Bifacial Gain (%)']:.3f} %"
                )
                b.metric(
                    "Experimental Bifacial Gain",
                    f"{result['Experimental Bifacial Gain (%)']:.3f} %"
                )

                st.divider()
                st.subheader("Model Assessment")

                a, b, c = st.columns(3)
                a.metric(
                    "Model Output Power",
                    f"{result['Model Output Power (W)']:.3f} W"
                )
                b.metric(
                    "Absolute Percentage Error",
                    f"{abs(result['Percentage Error (%)']):.3f} %"
                )
                c.metric(
                    "Temperature Factor",
                    f"{result['Temperature Factor']:.3f}"
                )

                st.divider()
                st.subheader("Normalised Efficiency")

                a, b = st.columns(2)
                a.metric(
                    "Actual",
                    f"{result['Normalised Efficiency - Actual']:.3f}"
                )
                b.metric(
                    "Model",
                    f"{result['Normalised Efficiency - Model']:.3f}"
                )

                with st.expander("View complete calculation results"):
                    result_table = pd.DataFrame(
                        list(result.items()),
                        columns=["Parameter", "Calculated Value"]
                    )

                    result_table["Calculated Value"] = result_table[
                        "Calculated Value"
                    ].apply(
                        lambda x: f"{x:.3f}"
                        if isinstance(x, (int, float))
                        else x
                    )

                    st.dataframe(
                        result_table,
                        use_container_width=True,
                        hide_index=True
                    )

                st.info(
                    "Rear-side irradiance is estimated using the ground-albedo "
                    "model because it was not directly measured."
                )

# PERFORMANCE ANALYSIS
elif page == "Performance Analysis":
    st.title("Performance Analysis")
    st.caption("Compare measured PV performance across the tested ground surfaces.")
    st.divider()
    df = get_df()

    if df.empty:
        st.info("No experimental data is available for analysis.")
    else:
        df["Output Power"] = pd.to_numeric(df["Output Power"], errors="coerce")
        df["Solar Irradiance"] = pd.to_numeric(df["Solar Irradiance"], errors="coerce")
        df["PV Temperature"] = pd.to_numeric(df["PV Temperature"], errors="coerce")
        df["Normalised Efficiency"] = df.apply(normalised_efficiency, axis=1)

        a, b, c = st.columns(3)
        a.metric("Total Measurements", len(df))
        b.metric("Average Output Power", f"{df['Output Power'].mean():.2f} W")
        c.metric("Average Solar Irradiance", f"{df['Solar Irradiance'].mean():.2f} W/m²")

        st.divider()
        st.subheader("Average Output Power Comparison")
        power = df.groupby("Ground Surface", as_index=False)["Output Power"].mean()
        fig1 = px.bar(power, x="Ground Surface", y="Output Power", text_auto=".2f",
                      labels={"Output Power": "Average Output Power (W)"})
        fig1.update_layout(showlegend=False)
        st.plotly_chart(fig1, use_container_width=True)

        st.divider()
        st.subheader("Average Normalised Efficiency Comparison")
        efficiency = df.groupby("Ground Surface", as_index=False)["Normalised Efficiency"].mean()
        fig2 = px.bar(efficiency, x="Ground Surface", y="Normalised Efficiency", text_auto=".4f")
        fig2.update_layout(showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

        st.divider()
        st.subheader("Ground Surface Summary")
        summary = df.groupby("Ground Surface").agg(
            Measurements=("Record ID", "count"),
            Average_Irradiance=("Solar Irradiance", "mean"),
            Average_PV_Temperature=("PV Temperature", "mean"),
            Average_Output_Power=("Output Power", "mean"),
            Average_Normalised_Efficiency=("Normalised Efficiency", "mean")
        ).reset_index()
        summary.columns = [
            "Ground Surface", "Measurements", "Average Irradiance (W/m²)",
            "Average PV Temperature (°C)", "Average Output Power (W)",
            "Average Normalised Efficiency"
        ]
        st.dataframe(summary.round(3), use_container_width=True, hide_index=True)


# DATA HISTORY
elif page == "Data History":
    st.title("Data History")
    st.caption("Review, filter and manage saved experimental records.")
    st.divider()
    df = get_df()

    if df.empty:
        st.info("No records have been saved yet.")
    else:
        a, b = st.columns(2)
        surface_filter = a.selectbox("Filter by Ground Surface", ["All"] + SURFACES)
        date_filter = b.text_input("Search Measurement Date (YYYY-MM-DD)", placeholder="e.g. 2026-12-21")

        filtered = df.copy()
        if surface_filter != "All":
            filtered = filtered[filtered["Ground Surface"] == surface_filter]
        if date_filter.strip():
            filtered = filtered[filtered["Measurement Date"].astype(str).str.contains(date_filter.strip(), na=False)]

        st.write(f"Showing **{len(filtered)}** of **{len(df)}** records.")
        st.dataframe(filtered, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Delete Records")
        ids = filtered["Record ID"].astype(str).tolist()
        selected_ids = st.multiselect("Select Record ID(s) to delete", options=ids)
        if st.button("Delete Selected Records", disabled=not selected_ids):
            updated = df[~df["Record ID"].astype(str).isin(selected_ids)].copy()
            save_data(updated)
            st.session_state.pv_df = updated
            st.success(f"{len(selected_ids)} record(s) deleted.")
            st.rerun()


# EXPORT REPORT
elif page == "Export Report":
    st.title("Export Report")
    st.caption("Download the saved experimental dataset in CSV or Excel format.")
    st.divider()
    df = get_df()

    if df.empty:
        st.info("There is no experimental data available to export.")
    else:
        a, b, c = st.columns(3)
        a.metric("Available Records", len(df))
        b.metric("Ground Surfaces", df["Ground Surface"].nunique())
        c.metric("Latest Measurement", str(df["Measurement Date"].max()))

        st.subheader("Experimental Data")
        st.dataframe(df, use_container_width=True, hide_index=True)

        csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Download CSV",
            data=csv_bytes,
            file_name="bifacial_pv_experimental_data.csv",
            mime="text/csv",
            use_container_width=True
        )

        try:
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Experimental Data")
                summary = df.groupby("Ground Surface").agg(
                    Measurements=("Record ID", "count"),
                    Average_Irradiance=("Solar Irradiance", "mean"),
                    Average_Output_Power=("Output Power", "mean")
                ).reset_index()
                summary.to_excel(writer, index=False, sheet_name="Summary")

            st.download_button(
                "Download Excel",
                data=buffer.getvalue(),
                file_name="bifacial_pv_experimental_data.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        except ImportError:
            st.warning("Excel export requires openpyxl. Run: pip install openpyxl")


