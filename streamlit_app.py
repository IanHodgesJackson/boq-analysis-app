
import streamlit as st
import pandas as pd

st.title("BoQ Analysis and Transformation App")

uploaded_files = st.file_uploader("Upload BoQ Excel or CSV files", accept_multiple_files=True, type=["xlsx", "csv"])

def process_file(file):
    if file.name.endswith(".csv"):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file, engine="openpyxl")

    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

    required_columns = ["task", "quantity", "unit_cost", "labour_time"]
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        st.warning(f"Missing columns in {file.name}: {missing_cols}")
        return None

    df["material_cost"] = df["quantity"] * df["unit_cost"]
    df["waste_allocation"] = df["material_cost"] * 0.1
    df["building"] = file.name.split(".")[0]

    return df

dataframes = []
if uploaded_files:
    for file in uploaded_files:
        processed_df = process_file(file)
        if processed_df is not None:
            dataframes.append(processed_df)

    if dataframes:
        combined_df = pd.concat(dataframes, ignore_index=True)
        buildings = combined_df["building"].unique()
        selected_building = st.selectbox("Select Building", options=buildings)
        filtered_df = combined_df[combined_df["building"] == selected_building]

        st.subheader("Summary")
        st.write(filtered_df)

        total_material_cost = filtered_df["material_cost"].sum()
        total_labour_time = filtered_df["labour_time"].sum()
        total_waste = filtered_df["waste_allocation"].sum()

        st.metric("Total Material Cost", f"£{total_material_cost:,.2f}")
        st.metric("Total Labour Time", f"{total_labour_time:.2f} hours")
        st.metric("Total Waste Allocation", f"£{total_waste:,.2f}")

        csv = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button("Download Transformed Data", data=csv, file_name=f"{selected_building}_transformed.csv", mime="text/csv")
