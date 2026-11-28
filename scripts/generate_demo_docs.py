import os
import csv
from pathlib import Path
from fpdf import FPDF

class CleanPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, 'OceanAI Maritime Operations & HR Documentation', 0, 1, 'R')
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 14)
        self.set_text_color(20, 40, 80)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(3)

    def section_heading(self, heading):
        self.set_font('Arial', 'B', 11)
        self.set_text_color(40, 40, 40)
        self.cell(0, 8, heading, 0, 1, 'L')

    def body_text(self, text):
        self.set_font('Arial', '', 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5, text)
        self.ln(4)

def generate_hr_documents(base_dir: Path):
    hr_dir = base_dir / "demo_datasets" / "hr_policy" / "documents"
    hr_dir.mkdir(parents=True, exist_ok=True)

    # 1. Shore_Leave_Policy.pdf
    pdf = CleanPDF()
    pdf.add_page()
    pdf.chapter_title("Policy HR-014: Shore Personnel Annual & Sick Leave Regulations")
    
    pdf.section_heading("1. Annual Leave Entitlement")
    pdf.body_text(
        "Full-time shore-based personnel in their first two years of continuous service are entitled to 20 business days of paid annual leave per fiscal year. "
        "Upon completing three years of continuous service, annual leave entitlement increases to 25 business days. "
        "Employees must provide at least 2 weeks written notice to their line manager when requesting 5 or more consecutive business days of leave."
    )

    pdf.section_heading("2. Carry-Forward and Forfeiture Rules")
    pdf.body_text(
        "A maximum of 5 unused annual leave days may be carried forward into the subsequent calendar year. "
        "All carried-forward days must be utilized on or before March 31st of the new calendar year. Any carried-forward days remaining after March 31st are permanently forfeited without financial compensation."
    )

    pdf.section_heading("3. Sick Leave and Medical Certification")
    pdf.body_text(
        "Shore employees are entitled to up to 14 days of paid outpatient sick leave per year. "
        "If a shore employee is absent due to sickness for more than 3 consecutive working days, an official medical certificate signed by a licensed medical practitioner must be submitted to HR within 48 hours of returning to work."
    )

    pdf.section_heading("4. Parental Leave and Accrual Protection")
    pdf.body_text(
        "Eligible employees are entitled to standard parental leave. Annual leave entitlement continues to accrue normally during approved paid maternity and paternity leave periods."
    )
    pdf.output(str(hr_dir / "Shore_Leave_Policy.pdf"), "F")

    # 2. Remote_Work_and_Equipment.pdf
    pdf2 = CleanPDF()
    pdf2.add_page()
    pdf2.chapter_title("Policy IT-HR-022: Hybrid Remote Work & Equipment Allocation")

    pdf2.section_heading("1. Hybrid Work Eligibility & Core Hours")
    pdf2.body_text(
        "Shore personnel in non-vessel-facing corporate departments are eligible for hybrid remote work after completing their 3-month probationary period. "
        "Employees may work remotely up to 2 days per week, with a minimum of 3 days attendance at the corporate regional office. Core working hours are 09:00 to 17:00 local time."
    )

    pdf2.section_heading("2. Home Office & Internet Allowance")
    pdf2.body_text(
        "Approved hybrid employees receive a monthly internet and home utilities stipend of USD 75, disbursed directly with monthly payroll. "
        "This stipend is designed to offset domestic broadband connectivity and energy consumption."
    )

    pdf2.section_heading("3. IT Equipment Provision & Replacements")
    pdf2.body_text(
        "The Corporate IT Department provides every shore employee with a standard business laptop, dual monitor adapters, and security encryption tokens. "
        "In the event of hardware malfunction or accidental damage, the IT Department is solely responsible for issuing an expedited replacement laptop within 24 business hours."
    )

    pdf2.section_heading("4. Overseas Remote Work Policy")
    pdf2.body_text(
        "Employees are permitted to work remotely from an overseas jurisdiction for a maximum of 30 calendar days per rolling 12-month period. "
        "Such arrangements require prior written authorization from both the Department Vice President and Corporate Tax Compliance at least 30 days in advance."
    )
    pdf2.output(str(hr_dir / "Remote_Work_and_Equipment.pdf"), "F")

    # 3. Shore_Code_of_Conduct.pdf
    pdf3 = CleanPDF()
    pdf3.add_page()
    pdf3.chapter_title("Policy ETH-003: Shore Staff Code of Conduct & Ethics")

    pdf3.section_heading("1. Gifts, Hospitality, and Gratuities")
    pdf3.body_text(
        "Shore employees may accept promotional or seasonal gifts from maritime vendors and business partners only if the nominal market value does not exceed USD 50. "
        "Any gift, hospitality, or entertainment with an estimated value equal to or exceeding USD 50 must be declared in writing to the Compliance Office within 5 business days."
    )

    pdf3.section_heading("2. Conflict of Interest & Secondary Employment")
    pdf3.body_text(
        "Employees must avoid any situation in which personal interests conflict with company duties. "
        "Secondary outside employment, commercial consultancies, or holding equity in maritime suppliers is strictly prohibited without explicit written dispensation from the Chief Compliance Officer."
    )

    pdf3.section_heading("3. Confidential Whistleblowing & Anti-Retaliation")
    pdf3.body_text(
        "Employees who observe unlawful conduct, safety breaches, bribery, or workplace harassment are required to report through the 24/7 confidential Ethics Hotline. "
        "The company maintains a strict zero-tolerance policy against retaliation of any form against individuals reporting concerns in good faith."
    )
    pdf3.output(str(hr_dir / "Shore_Code_of_Conduct.pdf"), "F")
    print(f"[Generated] HR policy PDFs in {hr_dir}")

def generate_ship_spares_documents(base_dir: Path):
    spares_dir = base_dir / "demo_datasets" / "ship_spares" / "documents"
    spares_dir.mkdir(parents=True, exist_ok=True)

    # 1. parts_catalogue.csv
    csv_file = spares_dir / "parts_catalogue.csv"
    items = [
        {"part_number": "INJ-9042", "description": "Emergency Fuel Injector Nozzle Assembly", "equipment_model": "MAN B&W 6S60ME", "category": "Fuel System", "unit_price_usd": "1450.00", "lead_time_days": "3", "stock_singapore": "12", "stock_rotterdam": "4", "supplier": "Aall Marine Spares"},
        {"part_number": "CYL-8820", "description": "Main Engine Cylinder Head Gasket Set", "equipment_model": "MAN B&W 6S60ME", "category": "Engine Overhaul", "unit_price_usd": "820.00", "lead_time_days": "5", "stock_singapore": "8", "stock_rotterdam": "15", "supplier": "Aall Marine Spares"},
        {"part_number": "PUMP-3105", "description": "Centrifugal Sea Water Cooling Pump Impeller", "equipment_model": "Shinko SVS-250", "category": "Cooling System", "unit_price_usd": "2600.00", "lead_time_days": "14", "stock_singapore": "2", "stock_rotterdam": "1", "supplier": "TransOceanic Hydraulics"},
        {"part_number": "SEAL-4412", "description": "High Pressure Hydraulic Pump Viton Seal Kit", "equipment_model": "Kawasaki K3V112", "category": "Hydraulics", "unit_price_usd": "340.00", "lead_time_days": "2", "stock_singapore": "45", "stock_rotterdam": "30", "supplier": "TransOceanic Hydraulics"},
        {"part_number": "TURB-7701", "description": "Turbocharger Rotor Shaft Dynamic Balancing Kit", "equipment_model": "ABB TPL65", "category": "Turbocharger", "unit_price_usd": "8900.00", "lead_time_days": "21", "stock_singapore": "1", "stock_rotterdam": "0", "supplier": "Maritime Spares Global"},
        {"part_number": "VALV-1209", "description": "Exhaust Valve Spindle Nimonic 80A", "equipment_model": "MAN B&W 6S60ME", "category": "Valves", "unit_price_usd": "3100.00", "lead_time_days": "7", "stock_singapore": "6", "stock_rotterdam": "2", "supplier": "Aall Marine Spares"},
        {"part_number": "BUSH-104", "description": "Phosphor Bronze Rudder Carrier Bushing", "equipment_model": "Hatlapa RM-300", "category": "Steering Gear", "unit_price_usd": "1150.00", "lead_time_days": "10", "stock_singapore": "3", "stock_rotterdam": "5", "supplier": "Maritime Spares Global"},
        {"part_number": "FILT-5520", "description": "Automatic Backflushing Lube Oil Filter Candle", "equipment_model": "Boll & Kirch 6.18", "category": "Filtration", "unit_price_usd": "480.00", "lead_time_days": "4", "stock_singapore": "24", "stock_rotterdam": "18", "supplier": "TransOceanic Hydraulics"},
        {"part_number": "PIST-6604", "description": "Auxiliary Engine Piston Crown Cast Steel", "equipment_model": "Daihatsu 6DK-20", "category": "Power Generation", "unit_price_usd": "4200.00", "lead_time_days": "12", "stock_singapore": "4", "stock_rotterdam": "2", "supplier": "Aall Marine Spares"},
        {"part_number": "TEMP-0911", "description": "Exhaust Gas Pyrometer Temperature Sensor", "equipment_model": "Krohne OPTITEMP", "category": "Automation", "unit_price_usd": "290.00", "lead_time_days": "2", "stock_singapore": "35", "stock_rotterdam": "40", "supplier": "TransOceanic Hydraulics"}
    ]

    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(items[0].keys()))
        writer.writeheader()
        writer.writerows(items)

    # 2. supplier_terms_and_leadtimes.pdf
    pdf = CleanPDF()
    pdf.add_page()
    pdf.chapter_title("Supplier Commercial Terms & Shipping Specifications")

    pdf.section_heading("1. Commercial Pricing and Volume Discount Tiers")
    pdf.body_text(
        "Standard commercial pricing is listed in USD. Volume discount structures apply across certified marine hardware: "
        "Orders of 10 to 49 units of hydraulic pump seals or filter candles receive a mandatory 5% discount. "
        "Bulk orders exceeding 50 units qualify for a 15% discount. "
        "Suppliers must provide at least 30 days prior written notice before implementing price adjustments to catalog items."
    )

    pdf.section_heading("2. Delivery Terms & Incoterms 2020")
    pdf.body_text(
        "Deliveries to Rotterdam or Singapore warehouses are executed under DAP (Delivered At Place) Incoterms 2020. "
        "The supplier is responsible for export licenses and freight carriage to the designated terminal. "
        "Import customs clearance, duties, and local port berth handling charges are borne exclusively by the buyer."
    )

    pdf.section_heading("3. Warranty & Quality Certifications")
    pdf.body_text(
        "All original equipment spare parts carry a standard 24-month manufacturer defect warranty. "
        "Refurbished or reconditioned components, including turbocharger shafts and exhaust valves, carry an express 12-month warranty from date of vessel commissioning."
    )
    pdf.output(str(spares_dir / "supplier_terms_and_leadtimes.pdf"), "F")

    # 3. emergency_procurement_sop.pdf
    pdf2 = CleanPDF()
    pdf2.add_page()
    pdf2.chapter_title("SOP-PROC-044: Emergency Technical Procurement & AOG Dispatch")

    pdf2.section_heading("1. Emergency Order Classification & Approval Hierarchy")
    pdf2.body_text(
        "An emergency requisition is triggered when equipment breakdown threatens vessel sailing schedule or marine safety compliance. "
        "Approval thresholds: Purchase orders under USD 10,000 may be authorized directly by the Technical Superintendent. "
        "Orders between USD 10,000 and USD 50,000 require written signoff from the Fleet Operations Manager. "
        "Any emergency requisition exceeding USD 50,000 requires direct authorization from the Fleet Director."
    )

    pdf2.section_heading("2. Priority Air-Freight & Hub Surcharges")
    pdf2.body_text(
        "Emergency same-day priority dispatch from the Singapore or Rotterdam central spare hubs is subject to a 20% warehouse expedited handling surcharge. "
        "Direct-to-vessel courier transit must be accompanied by tracking manifests and IMO hazard documentation."
    )

    pdf2.section_heading("3. Damaged Shipments & Defect Notification")
    pdf2.body_text(
        "Upon physical receipt at port, the Chief Engineer or port agent must conduct an immediate visual and physical inspection. "
        "Any shipping damage, seal tampering, or dimensional discrepancies must be formally registered with photographic evidence within 48 hours of cargo delivery."
    )
    pdf2.output(str(spares_dir / "emergency_procurement_sop.pdf"), "F")
    print(f"[Generated] Ship spares CSV & PDFs in {spares_dir}")

def write_synthesis_prompts(base_dir: Path):
    hr_prompt_path = base_dir / "demo_datasets" / "hr_policy" / "synthesis_prompt.md"
    hr_prompt_content = """# Synthesis Prompt: Shore HR Policy Document Corpus

This document corpus was synthesized to represent realistic corporate maritime shore operations policies.
The generation model followed these constraints:
1. Define specific, unambiguous leave numbers (20 days annual leave, 5 days carry forward expiring March 31, 3 days sick leave before medical cert).
2. Establish hybrid work stipends ($75/month) and IT replacement responsibilities.
3. Formulate strict corporate ethics rules ($50 gift threshold, whistleblower protection).
4. Deliberately exclude seafarer offshore collective bargaining terms to test Groundability Guarding and Refusal accuracy.
"""
    with open(hr_prompt_path, "w", encoding="utf-8") as f:
        f.write(hr_prompt_content)

    spares_prompt_path = base_dir / "demo_datasets" / "ship_spares" / "synthesis_prompt.md"
    spares_prompt_content = """# Synthesis Prompt: Ship-Spares Procurement Document Corpus

This document corpus was synthesized to test tool-assisted RAG over structured CSV catalogues and technical PDFs.
The generation model followed these constraints:
1. Tabular CSV with realistic marine engine part numbers (`INJ-9042`, `CYL-8820`, `BUSH-104`), suppliers, lead times, and unit prices.
2. Supplier terms with exact volume discount tiers (5% for 10-49, 15% for 50+), 12-month refurbished warranty, DAP Incoterms.
3. Emergency SOP with clear monetary approval thresholds (<$10k Superintendent, $10k-$50k Fleet Manager, >$50k Fleet Director) and a 20% expedite surcharge.
4. Deliberately exclude hull structural welding and crew payroll to test groundability and refusal fidelity.
"""
    with open(spares_prompt_path, "w", encoding="utf-8") as f:
        f.write(spares_prompt_content)

    # Also write the user brief text files
    hr_brief_path = base_dir / "demo_datasets" / "hr_policy" / "brief.txt"
    with open(hr_brief_path, "w", encoding="utf-8") as f:
        f.write("I need an assistant that answers HR policy questions for shore staff regarding annual leave, sick leave documentation, hybrid remote work stipends, IT equipment replacement, and business code of conduct rules. Must strictly refuse seafarer offshore crew inquiries.\n")

    spares_brief_path = base_dir / "demo_datasets" / "ship_spares" / "brief.txt"
    with open(spares_brief_path, "w", encoding="utf-8") as f:
        f.write("I need an assistant for technical superintendents and shore buyers that searches spare parts in our catalog, verifies supplier delivery lead times, calculates order totals with volume discounts, and provides emergency procurement authorization protocols. Must strictly refuse vessel crew payroll and uncertified hull structural welding.\n")

    print("[Generated] Synthesis prompts and brief.txt files committed.")

if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    generate_hr_documents(root)
    generate_ship_spares_documents(root)
    write_synthesis_prompts(root)
