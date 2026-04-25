import sys
import os
import re
import json

try:
    import fitz  # PyMuPDF
except ImportError:
    print("Error: PyMuPDF is not installed. Please run 'pip install PyMuPDF'")
    sys.exit(1)

def parse_lease(pdf_path):
    if not os.path.exists(pdf_path):
        print(f"Error: File '{pdf_path}' not found.")
        return None

    print(f"Analyzing Lease Document: {pdf_path}")
    
    doc = fitz.open(pdf_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n"
        
    results = {
        "document_name": os.path.basename(pdf_path),
        "termination_date": None,
        "break_clause": None,
        "monthly_rental": None,
        "sub_letting_allowed": None,
        "facility_area": None,
        "city": "Unknown",
        "notice_period": None
    }
    
    # 1. Look for termination or expiry date
    # Expanded to handle more date formats
    expiry_match = re.search(r'(?i)(?:expiry|termination|valid\s*until|lease\s*end)\s*date[:\s]*([0-9]{1,2}(?:st|nd|rd|th)?[\/\-\.\s]+(?:[a-zA-Z]+|[0-9]{1,2})[\/\-\.\s]+[0-9]{2,4}|[0-9]{4}[\/\-\.][0-9]{1,2}[\/\-\.][0-9]{1,2})', full_text)
    if expiry_match:
        results["termination_date"] = expiry_match.group(1).strip()
        
    # 2. Look for break clause
    break_match = re.search(r'(?i)(break\s*clause|early\s*termination|cancellation)[^.]*\.', full_text)
    if break_match:
        results["break_clause"] = "Found: " + break_match.group(0).strip()[:100] + "..."
        
    # 3. Look for sub-letting terms
    sublet_match = re.search(r'(?i)(sub-let|sublet|alienation|assigning)[^.]*\.', full_text)
    if sublet_match:
        text = sublet_match.group(0)
        if re.search(r'(?i)(prohibited|not allowed|without\s*prior\s*consent|restricted)', text):
            results["sub_letting_allowed"] = "Restricted/Consent Required"
        else:
            results["sub_letting_allowed"] = "Possible (Review Terms)"
            
    # 4. Look for Monthly Rental (Handle R, $, AED, and text formats)
    rental_match = re.search(r'(?i)(monthly\s*rent|rental\s*amount|payable\s*monthly)[\s:]*(?:R|AED|USD|\$)?\s*([0-9,.]+)', full_text)
    if rental_match:
        val = rental_match.group(2).replace(',', '')
        try:
            results["monthly_rental"] = float(val)
        except: pass
        
    # 5. Look for Facility Area (sqm) - Handle square meters, m2, etc.
    area_match = re.search(r'(?i)(?:area|extent|size|rentable\s*area|floor\s*space)\s*[:\s]*([0-9,.]+)\s*(?:sqm|m2|m²|square\s*metres)', full_text)
    if not area_match:
        area_match = re.search(r'(?i)(?:area|extent|size)\s*[:\s]*([0-9,.]+)', full_text) # fallback
        
    if area_match:
        val = area_match.group(1).replace(',', '')
        try:
            results["facility_area"] = float(val)
        except: pass

    # 6. City detection
    if re.search(r'(?i)(Cape\s*Town|Western\s*Cape|CT)', full_text):
        results["city"] = "Cape Town"
    elif re.search(r'(?i)(Johannesburg|Gauteng|JHB|Sandton)', full_text):
        results["city"] = "Johannesburg"

    # 7. Notice Period
    notice_match = re.search(r'(?i)([0-9]+)\s*(?:months|days)\s*notice', full_text)
    if notice_match:
        results["notice_period"] = notice_match.group(0).strip()

    return results

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python lease_parser.py <path_to_lease_pdf>")
        sys.exit(1)
        
    pdf_file = sys.argv[1]
    parsed_data = parse_lease(pdf_file)
    
    if parsed_data:
        print("\n--- Extraction Results ---")
        print(json.dumps(parsed_data, indent=2))
        print("--------------------------")
        
        if parsed_data.get("monthly_rental") and parsed_data.get("facility_area"):
            rate = parsed_data["monthly_rental"] / parsed_data["facility_area"]
            print(f"Calculated Rent Rate: {rate:.2f} per unit area")
            parsed_data["calculated_rate"] = round(rate, 2)
            
        print("\nReady for Dashboard Injection.")

