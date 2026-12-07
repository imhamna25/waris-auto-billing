import csv
import os
from datetime import datetime
from fpdf import FPDF
import streamlit as st

st.set_page_config(page_title="Waris Auto Electrician & EFI", page_icon="⚡", layout="centered")

DB_FILE = "workshop_bills.csv"
COLUMNS = [
    "Bill_No", "Date", "Customer_Name", "Phone",
    "Vehicle_Model", "Vehicle_No", "Items_Details",
    "Parts_Total", "Labour_Charges", "Grand_Total", "Status"
]

if not os.path.exists(DB_FILE):
    with open(DB_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()

def load_records():
    with open(DB_FILE, mode="r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def save_record(row):
    with open(DB_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writerow(row)

def parse_number(val):
    try:
        return float(str(val).replace(",", "").strip())
    except (ValueError, TypeError):
        return 0.0

def get_month_key(date_str):
    if not date_str:
        return "Unknown"
    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(date_str.strip(), fmt)
            return dt.strftime("%m-%Y")
        except ValueError:
            continue
    parts = date_str.strip().replace("/", "-").split("-")
    if len(parts) >= 3:
        return f"{parts[1].zfill(2)}-{parts[2]}"
    return "Unknown"

def create_pdf(bill_data, items_list):
    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Arial", "B", 17)
    pdf.cell(0, 9, "WARIS AUTO ELECTRICIAN & EFI", ln=True, align="C")

    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 6, "Owner: Waris Imtiaz Mehar", ln=True, align="C")

    pdf.set_font("Arial", "", 9.5)
    pdf.cell(0, 6, "Sialkot Road, Near HBL Bank, Khokharki, Gujranwala, Pakistan", ln=True, align="C")
    pdf.cell(0, 6, "Contact: 0348-8504520", ln=True, align="C")

    pdf.ln(3)
    pdf.line(10, 38, 200, 38)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(100, 8, f"Bill No: {bill_data['Bill_No']}")
    pdf.cell(90, 8, f"Date: {bill_data['Date']}", ln=True, align="R")

    pdf.set_font("Arial", "", 11)
    pdf.cell(100, 8, f"Customer: {bill_data['Customer_Name']}")
    pdf.cell(90, 8, f"Phone: {bill_data['Phone']}", ln=True, align="R")

    pdf.set_font("Arial", "B", 11)
    pdf.cell(100, 8, f"Vehicle: {bill_data['Vehicle_Model']}")
    pdf.cell(90, 8, f"Car No: {bill_data['Vehicle_No']}", ln=True, align="R")
    pdf.ln(5)

    pdf.set_fill_color(230, 230, 230)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(110, 9, "Spare Part / Work Description", border=1, fill=True)
    pdf.cell(30, 9, "Qty", border=1, align="C", fill=True)
    pdf.cell(50, 9, "Price (Rs)", border=1, align="R", fill=True, ln=True)

    pdf.set_font("Arial", "", 11)
    for item in items_list:
        pdf.cell(110, 8, item["name"], border=1)
        pdf.cell(30, 8, str(item["qty"]), border=1, align="C")
        pdf.cell(50, 8, f"{item['total']:,.0f}", border=1, align="R", ln=True)

    pdf.ln(5)

    pdf.set_font("Arial", "", 11)
    pdf.cell(140, 8, "Parts Total:", align="R")
    pdf.cell(50, 8, f"Rs. {bill_data['Parts_Total']:,.0f}", align="R", ln=True)

    pdf.cell(140, 8, "Labour Charges:", align="R")
    pdf.cell(50, 8, f"Rs. {bill_data['Labour_Charges']:,.0f}", align="R", ln=True)

    pdf.set_font("Arial", "B", 13)
    pdf.cell(140, 10, "GRAND TOTAL:", align="R")
    pdf.cell(50, 10, f"Rs. {bill_data['Grand_Total']:,.0f}", align="R", ln=True)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(140, 8, "Payment Status:", align="R")
    pdf.cell(50, 8, bill_data['Status'], align="R", ln=True)

    pdf.ln(15)
    pdf.set_font("Arial", "I", 10)
    pdf.cell(0, 8, "Thank you for your business. Visit us again!", align="C")

    return pdf.output(dest="S").encode("latin-1")

st.title("⚡ Waris Auto Electrician & EFI")
st.caption("Owner: Waris Imtiaz Mehar | Sialkot Road, Near HBL Bank, Khokharki, Gujranwala | 📞 0348-8504520")

tab1, tab2 = st.tabs(["🧾 Create New Bill", "📋 View Records"])

with tab1:
    records = load_records()
    next_bill_no = f"INV-{len(records) + 101}"

    col1, col2 = st.columns(2)
    with col1:
        bill_no = st.text_input("Bill Number", value=next_bill_no)
        cust_name = st.text_input("Customer Name", placeholder="e.g. Ali Raza")
        veh_model = st.text_input("Vehicle Model", placeholder="e.g. Honda Civic / Alto")
    with col2:
        bill_date = st.text_input("Date", value=datetime.now().strftime("%d-%m-%Y"))
        phone = st.text_input("Phone Number", placeholder="0300-0000000")
        veh_no = st.text_input("Vehicle Number", placeholder="e.g. LEA-1234").upper()

    st.divider()
    st.subheader("🔧 Spare Parts & Work Details")

    if "bill_items" not in st.session_state:
        st.session_state.bill_items = [{"name": "", "qty": 1, "price": 0}]

    def add_item():
        st.session_state.bill_items.append({"name": "", "qty": 1, "price": 0})

    items_to_save = []
    parts_total = 0

    for i, _ in enumerate(st.session_state.bill_items):
        c1, c2, c3 = st.columns([3, 1, 1.5])
        with c1:
            name = st.text_input(f"Item / Part {i+1}", key=f"name_{i}", placeholder="e.g. Self Carbon / Wiring / EFI Tuning")
        with c2:
            qty = st.number_input("Qty", min_value=1, value=1, key=f"qty_{i}")
        with c3:
            price = st.number_input("Rate (Rs)", min_value=0, step=50, key=f"price_{i}")

        if name:
            row_total = qty * price
            parts_total += row_total
            items_to_save.append({"name": name, "qty": qty, "price": price, "total": row_total})

    st.button("➕ Add Another Item", on_click=add_item)

    st.divider()
    c_lab, c_stat = st.columns(2)
    with c_lab:
        labour = st.number_input("🛠️ Labour Charges (Rs)", min_value=0, step=100)
    with c_stat:
        status = st.selectbox("Payment Status", ["PAID", "UNPAID"])

    grand_total = parts_total + labour

    st.info(f"**Parts Total:** Rs. {parts_total:,.0f}  |  **Labour Charges:** Rs. {labour:,.0f}  |  **Grand Total: Rs. {grand_total:,.0f}**")

    if st.button("✅ Save Bill & Generate PDF", type="primary", use_container_width=True):
        if not cust_name or not veh_no:
            st.warning("Please enter Customer Name and Vehicle Number.")
        else:
            items_summary = ", ".join([f"{x['name']} ({x['qty']})" for x in items_to_save])
            new_row = {
                "Bill_No": bill_no,
                "Date": bill_date,
                "Customer_Name": cust_name,
                "Phone": phone,
                "Vehicle_Model": veh_model,
                "Vehicle_No": veh_no,
                "Items_Details": items_summary,
                "Parts_Total": str(parts_total),
                "Labour_Charges": str(labour),
                "Grand_Total": str(grand_total),
                "Status": status
            }
            save_record(new_row)

            pdf_data = {
                **new_row,
                "Parts_Total": parts_total,
                "Labour_Charges": labour,
                "Grand_Total": grand_total,
            }
            pdf_bytes = create_pdf(pdf_data, items_to_save)
            st.success(f"Bill {bill_no} saved successfully!")
            st.download_button(
                label="📥 Download PDF Bill (For WhatsApp)",
                data=pdf_bytes,
                file_name=f"{veh_no}_{bill_no}.pdf",
                mime="application/pdf",
                use_container_width=True
            )

with tab2:
    st.subheader("📊 Monthly Income & Summary")
    records = load_records()

    current_month_key = datetime.now().strftime("%m-%Y")
    month_keys = sorted(
        {get_month_key(r.get("Date", "")) for r in records} | {current_month_key},
        reverse=True
    )

    selected_month = st.selectbox("Select Month (MM-YYYY)", month_keys, index=0)

    month_records = [r for r in records if get_month_key(r.get("Date", "")) == selected_month]
    monthly_total = sum(parse_number(r.get("Grand_Total")) for r in month_records)
    paid_total = sum(
        parse_number(r.get("Grand_Total"))
        for r in month_records
        if (r.get("Status") or "").strip().upper() == "PAID"
    )
    unpaid_total = sum(
        parse_number(r.get("Grand_Total"))
        for r in month_records
        if (r.get("Status") or "").strip().upper() != "PAID"
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Monthly Income", f"Rs. {monthly_total:,.0f}")
    m2.metric("Paid", f"Rs. {paid_total:,.0f}")
    m3.metric("Unpaid (Udhaar)", f"Rs. {unpaid_total:,.0f}")
    m4.metric("Bills Count", str(len(month_records)))

    st.divider()
    st.subheader("🔍 Search Records by Vehicle Number or Customer Name")
    search_query = st.text_input("Enter Vehicle Number or Customer Name (e.g. LEA-1234)")

    if search_query:
        q = search_query.strip().lower()
        filtered = [
            r for r in records
            if q in (r.get("Vehicle_No") or "").lower() or q in (r.get("Customer_Name") or "").lower()
        ]
        st.dataframe(list(reversed(filtered)), use_container_width=True)
    else:
        st.dataframe(list(reversed(records)), use_container_width=True)