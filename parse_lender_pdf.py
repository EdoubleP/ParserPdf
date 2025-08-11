import fitz  # PyMuPDF
import json
import os

def extract_text(pdf_path):
    doc = fitz.open(pdf_path)
    return "\n".join([page.get_text() for page in doc])

def prompt_field(prompt_text, field_type=str, allow_empty=False):
    while True:
        val = input(f"{prompt_text}: ").strip()
        if not val and allow_empty:
            return None
        try:
            return field_type(val)
        except ValueError:
            print(f"❌ Invalid input. Please enter a {field_type.__name__}.")

def prompt_list(prompt_text):
    val = input(f"{prompt_text} (comma-separated, or leave blank): ").strip()
    return [v.strip().lower() for v in val.split(",") if v.strip()] if val else []

def prompt_dict(prompt_text):
    val = input(f"{prompt_text} (Format: trucking: 500000/month, cannabis: 2M/month): ").strip()
    if not val:
        return []
    pairs = []
    for item in val.split(","):
        if ":" in item:
            industry, rule = item.split(":", 1)
            pairs.append({"industry": industry.strip().lower(), "requirement": rule.strip()})
    return pairs

def main():
    file_path = input("📄 Enter lender PDF filename (e.g., empire_funding.pdf): ").strip()
    if not os.path.exists(file_path):
        print("❌ File not found.")
        return

    print("\n🔍 Extracting PDF text...")
    text = extract_text(file_path)
    print("✅ Extraction complete.\n")

    print("🔧 Please fill in the fields below based on the PDF content.\n")

    lender = {}
    lender["lender"] = prompt_field("Lender Name")
    lender["email"] = prompt_field("Submission Email", allow_empty=True)
    lender["min_revenue"] = prompt_field("Minimum Monthly Revenue (in USD)", int)
    lender["min_time_in_business_months"] = prompt_field("Minimum Time in Business (months)", int)
    lender["industries_excluded"] = prompt_list("Industries Not Funded")
    lender["states_excluded"] = prompt_list("States Not Funded")
    lender["industries_restricted_with_exceptions"] = prompt_dict("Industries Restricted With Exceptions")
    lender["funding_positions_allowed"] = prompt_list("Funding Positions Allowed (e.g., 1st, 2nd, 3rd)")
    lender["funds_first_positions"] = prompt_field("Funds 1st Positions? (yes/no)").lower() == "yes"
    lender["allows_syndication"] = prompt_field("Allows Syndication? (yes/no)").lower() == "yes"
    lender["max_funding_amount"] = prompt_field("Maximum Funding Amount (in USD)", int)
    lender["term_range_days"] = prompt_field("Term Range in Business Days (e.g., 120-240 for 6–12 months)", str)
    lender["default_policy"] = prompt_field("Policy on Clients With Past Defaults (describe or leave blank)", str, allow_empty=True)
    lender["does_reverse_conso"] = prompt_field("Does Reverse Consolidation? (yes/no)").lower() == "yes"
    lender["min_fico"] = prompt_field("Minimum FICO Score (or leave blank)", int, allow_empty=True)
    lender["min_number_of_deposits"] = prompt_field("Minimum Number of Deposits per Month (or leave blank)", int, allow_empty=True)
    lender["max_negative_days"] = prompt_field("Maximum Negative Balance Days per Month (or leave blank)", int, allow_empty=True)
    lender["preferred_industries"] = prompt_list("Preferred or Target Industries (comma-separated, optional)")
    lender["additional_notes"] = prompt_field("Additional Notes (optional)", str, allow_empty=True)

    print("\n✅ New lender data ready to save:")
    print(json.dumps(lender, indent=2))

    confirm = input("\n💾 Add this lender to lender_data.json? (yes/no): ").strip().lower()
    if confirm == "yes":
        try:
            with open("lender_data.json", "r") as f:
                lenders = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            lenders = []

        lenders.append(lender)

        with open("lender_data.json", "w") as f:
            json.dump(lenders, f, indent=2)
        print("✅ Lender saved successfully.")
    else:
        print("❌ Operation cancelled.")

if __name__ == "__main__":
    main()