import os
import shutil
import traceback
import warnings
import json
import pandas as pd
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai.errors import APIError
from pydantic import BaseModel
from PyPDF2 import PdfReader
from dotenv import load_dotenv
import subprocess
import sys
import re

# ----------------------------------------------------
# ✅ Load environment variables from .env
# ----------------------------------------------------
load_dotenv()

# ----------------------------------------------------
# ✅ CPT Code Dictionary with Prices
# ----------------------------------------------------
CPT_DICTIONARY = {
    '84703': 75, '83498': 45, '83497': 35, '86900': 95, '85999': 30, '86355': 114,
    '85048': 40, '80143': 205, '86042': 190, '86043': 130, '183753': 159, '82024': 60,
    '86015': 39, '87206': 20, '87116': 35, '82107': 120, '82105': 160, '82040': 75,
    '82043': 64, '82085': 45, '82088': 125, '84080': 35, '86003': 25, '81511': 285,
    '82103': 87, '80150': 45, '82139': 35, '80151': 45, '82140': 90, '82150': 65,
    '87075': 45, '86036': 120, '82164': 25, '86381': 135, '86255': 35, '83516': 25,
    '86235': 35, '86060': 15, '84182': 30, '86701': 78, '86147': 75, '86256': 150,
    '86038': 65, '86039': 75, '85300': 85, '81401': 245, '82172': 55, '84588': 330,
    '87305': 106, '86606': 25, '81207': 250, '81479': 950, '86146': 190, '84702': 30,
    '82010': 90, '82232': 55, '82248': 45, '82247': 46, '87799': 100, '85007': 32,
    '85044': 55, '86905': 15, '86901': 25, '80048': 70, '83880': 135, '84520': 35,
    '87493': 95, '84681': 85, '86140': 65, '86304': 64, '86300': 70, '86301': 55,
    '82308': 75, '82652': 110, '82330': 35, '82340': 50, '82310': 40, '83993': 35,
    '86628': 24, '36416': 50, '80157': 35, '82379': 49, '82380': 45, '82384': 75,
    '85025': 49, '86200': 85, '86360': 110, '86361': 90, '82378': 22, '82390': 29,
    '87491': 78, '82435': 35, '82436': 50, '82465': 65, '82495': 45, '86316': 45,
    '82507': 75, '82553': 25, '87449': 75, '87324': 75, '80159': 35, '80053': 89,
    '87497': 100, '87496': 95, '86644': 32, '86645': 35, '82374': 20, '86635': 35,
    '82542': 216, '86160': 28, '86162': 45, '183156': 38, '86078': 25, '82525': 120,
    '82533': 95, '82530': 150, '82552': 147, '82550': 65, '82575': 71, '82565': 52,
    '82570': 50, '82595': 25, '87899': 36, '87077': 45, '87070': 95, '87040': 55,
    '87086': 46, '87071': 45, '87045': 110, '87088': 45, '87084': 45, '87081': 90,
    '80158': 25, '82610': 57, '480533': 850, '81225': 350, '85379': 165, '80299': 54,
    '82626': 55, '82627': 45, '80327': 150, '80162': 106, '82642': 49, '80185': 110,
    '86880': 25, '80203': 35, '80307': 105, '80100': 150, '85613': 30, '86225': 35,
    '86664': 150, '86665': 180, '86663': 130, '86682': 35, '80051': 65, '86231': 45,
    '87337': 120, '82668': 141, '82670': 180, '82672': 147.5, '82679': 180, '80320': 65,
    '80169': 151, '87185': 35, '85240': 35, '82725': 35, '82705': 20, '82274': 35,
    '80167': 45, '82728': 80, '85384': 25, '81596': 180, '88271': 45, '88184': 110,
    '86356': 75, '88189': 232, '88275': 110, '82746': 81, '83883': 270, '82985': 75,
    '83001': 36, '87101': 179, '82955': 25, '80171': 55, '86341': 49, '82777': 75,
    '82941': 40, '87901': 380, '80170': 155, '82977': 30, '82947': 60, '83036': 88,
    '84378': 35, '87205': 125, '83003': 102, '80173': 150, '83010': 35, '83718': 35,
    '82175': 285, '86677': 350.25, '85014': 25, '85018': 25, '85041': 25, '85060': 125,
    '83020': 35, '83051': 30, '86707': 25, '86704': 25, '87902': 550, '87522': 120,
    '80076': 72, '86709': 75, '86708': 95, '87350': 125, '86705': 120, '86706': 80,
    '87340': 80, '87341': 80, '87517': 95, '86803': 143, '86692': 60, '80074': 99,
    '86695': 36, '86696': 49, '81256': 110, '87533': 250, '83088': 89, '86816': 300,
    '87536': 120, '87389': 168, '86812': 75, '81374': 110, '86828': 200, '83090': 144,
    '86141': 110, '164806': 125, '87530': 95, '164905': 225, '86790': 39, '87507': 3960,
    '86334': 40, '86335': 60, '82787': 25, '86332': 220, '86317': 80, '82784': 50,
    '82785': 332, '87804': 226.5, '83525': 95, '86337': 235, '84305': 263.75, '83529': 170,
    '86340': 35, '83789': 75, '83540': 70, '81450': 1200, '81270': 180, '83521': 180,
    '80177': 50, '80235': 95, '83625': 30, '83615': 55, '83605': 75, '83631': 49,
    '87506': 350, '80175': 69, '83655': 36, '83690': 75, '80061': 75, '83695': 39,
    '83704': 170, '83721': 45, '80178': 62, '83698': 135, '83002': 97.75, '86617': 45,
    '86618': 45, '85549': 160, '83785': 55, '86765': 100, '83825': 441, '80050': 288,
    '83835': 35, '81291': 325, '83921': 30, '83735': 65, '140285': 98.51, '87207': 35,
    '86308': 50.75, '87641': 75, '86735': 100, '83519': 45, '80180': 45, '87109': 50,
    '83876': 145, '83874': 25, '82523': 35, '87591': 140, '86671': 35, '86357': 110,
    '82270': 35, '83951': 150, '80361': 100, '80365': 100, '87106': 50, '83930': 75,
    '83935': 25, '83937': 65, '87177': 25, '83945': 150, '80183': 49, '82653': 175,
    '83970': 109, '86747': 39, '83986': 35, '80184': 35, '87904': 55, '87903': 650,
    '87900': 250, '84030': 25, '80186': 35, '84075': 50, '84311': 35, '84100': 45,
    '86023': 35, '81315': 400, '88185': 35, '86382': 36, '84132': 55, '84133': 50,
    '84134': 65, '84140': 110, '202945': 345, '80188': 45, '84145': 301, '84144': 150,
    '84206': 65, '84146': 60, '84153': 95, '84066': 25, '84155': 54, '85302': 35,
    '84156': 135, '85306': 45, '86037': 145, '81240': 720, '84154': 159, '85610': 75,
    '86612': 25, '86364': 135, '86359': 65, '82747': 35, '87328': 36, '80069': 115,
    '84244': 65, '85046': 25, '85045': 55, '86431': 25, '86430': 67, '80342': 150,
    '87425': 100, '86592': 50, '86762': 30, '82762': 30, '80210': 240, '80179': 55,
    '86328': 125, '87426': 125, '87635': 125, '99000': 50, '86769': 100, '87811': 125,
    '87637': 250, '82810': 25, '85651': 72, '84255': 80, '86698': 35, '86258': 135,
    '87147': 50, '84260': 75, '85810': 29, '84270': 112, '80195': 25, '84300': 50,
    '84295': 35, '84238': 65, '87209': 30, '36415': 50, '87015': 35, '84165': 55,
    '87046': 25, '87329': 29, '82710': 49, '82656': 25, '89055': 50, '87338': 35,
    '87184': 46, '87186': 69, '83915': 25, '81342': 65, '84480': 95, '84481': 87,
    '84482': 30, '84479': 75, '84439': 82, '84436': 75, '80197': 167, '80156': 65,
    '84402': 75, '84403': 35, '80198': 102, '84433': 100, '85732': 25, '85730': 45,
    '86800': 35, '83550': 60, '83018': 55, '80200': 45, '80201': 35, '86777': 215,
    '86778': 144, '86376': 54, '84460': 35, '84450': 35, '84466': 120, '99001': 36,
    '86780': 30, '86784': 125, '87661': 95, '84478': 40, '84484': 35, '84443': 150,
    '84445': 75, '84510': 29, '84166': 40, '84550': 60, '84560': 50, '81000': 40,
    '81001': 40, '88108': 125, '81025': 56, '84540': 25, '80164': 95, '80165': 35,
    '80202': 150, '86787': 25, '83520': 100, '86596': 65, '82607': 80, '82306': 135,
    '84590': 107, '84425': 105, '84252': 174.5, '84591': 49, '84207': 160, '82180': 30,
    '84446': 30, '84597': 39, '85246': 65, '80285': 95, '86021': 49, '87798': 65,
    '86788': 160, '86789': 137, '84630': 120, '82491': 35,'36415': 50,'P9604':36
}

# ----------------------------------------------------
# ✅ Define Panel CPT Code Dictionary - FIXED VERSION
# ----------------------------------------------------

PANEL_CPT_CODES = {
    "THYROID PANEL": ["84436", "84479", "84443", "84439"],
    "IRON OR ANEMIA PANEL": ["83540", "83550", "82728"],
    "MICROALBUMIN/CREATININE RATIO": ["82043", "82570"],
    "THYROID": ["84436", "84479", "84443", "84439"],
    "IRON PANEL": ["83540", "83550", "82728"],
    "ANEMIA PANEL": ["83540", "83550", "82728"],
    "MICROALBUMIN": ["82043", "82570"],
    "CREATININE RATIO": ["82043", "82570"],
    "ABSOLUTE NEUTROPHIL COUNT": ["85048"],
    "T3 FREE": ["84481"],
    "TGL": ["84478"],
    "CREAT": ["82565"],
}

# ----------------------------------------------------
# ✅ Suppress irrelevant Pydantic warnings
# ----------------------------------------------------
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")

# ----------------------------------------------------
# ✅ Initialize Gemini client safely
# ----------------------------------------------------
try:
    client = genai.Client()
except Exception as e:
    raise RuntimeError(
        f"Failed to initialize Gemini Client. Check GEMINI_API_KEY in your .env. Error: {e}"
    )

# ----------------------------------------------------
# ✅ Define Pydantic Models
# ----------------------------------------------------
class PanelOrder(BaseModel):    
    panelName: str
    runInformation: str
    cptCode: Optional[str] = None
    status: str = "Unknown"

class MedicalBillData(BaseModel):
    fileType: str = "Unknown"
    patientName: str = "Not Found"
    doctorName: str = "Not Found"
    dateOfBirth: Optional[str] = None
    admissionDate: Optional[str] = None
    diagnosisCodes: List[str] = []
    cptCodes: List[str] = []
    insuranceId: Optional[str] = None
    insurancePolicyNumber: Optional[str] = None
    insuranceCompany: Optional[str] = None
    chartNumber: Optional[str] = None
    sex: Optional[str] = None
    npiNumber: Optional[str] = None
    patientAddress: Optional[str] = None
    referralDoctorInfo: Optional[str] = None
    panelsOrdered: List[PanelOrder] = []
    pageNumbers: List[int] = []  # NEW: Store page numbers for each patient

# ----------------------------------------------------
# ✅ Initialize FastAPI app
# ----------------------------------------------------
app = FastAPI(title="Medical Bill Analyzer API", version="2.0")

# ----------------------------------------------------
# ✅ Enable CORS for frontend
# ----------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------------------
# ✅ Configuration for file paths
# ----------------------------------------------------
EXCEL_SAVE_PATH = "C:/Users/mohit/Desktop/EligibilityVerification"

# Create directory if it doesn't exist
os.makedirs(EXCEL_SAVE_PATH, exist_ok=True)

# ----------------------------------------------------
# ✅ FIXED: Helper function to get CPT codes for panel
# ----------------------------------------------------
def get_cpt_codes_for_panel(panel_name: str) -> List[str]:
    """Get all CPT codes for a given panel name with EXACT matching only"""
    if not panel_name:
        return []
    
    panel_name_upper = panel_name.upper().strip()
    
    # First, check for exact matches in the main dictionary
    if panel_name_upper in PANEL_CPT_CODES:
        return PANEL_CPT_CODES[panel_name_upper].copy()
    
    # Handle specific known panel variations with EXACT matching
    panel_variations = {
        # Thyroid Panels - exact variations only
        "THYROID": ["84436", "84479", "84443", "84439"],
        "THYROID PANEL": ["84436", "84479", "84443", "84439"],
        "FREE T3": ["84481"],
        
        # Iron/Anemia Panels - exact variations only
        "IRON PANEL": ["83540", "83550", "82728"],
        "ANEMIA PANEL": ["83540", "83550", "82728"],
        "IRON OR ANEMIA PANEL": ["83540", "83550", "82728"],
        
        # Renal/Kidney Function - exact variations only
        "MICROALBUMIN": ["82043", "82570"],
        "CREATININE RATIO": ["82043", "82570"],
        "MICROALBUMIN/CREATININE RATIO": ["82043", "82570"],
        "MICROALB/CREAT RATIO": ["82043", "82570"],  # ← ADDED THIS
        "MICROALBUMIN CREATININE RATIO": ["82043", "82570"],  # ← ADDED THIS
        
        # Individual tests - ONLY when explicitly named
        "CREAT": ["82565"],  # ONLY when panel is exactly "CREAT"
        "CREATININE": ["82565"],  # ONLY when panel is exactly "CREATININE"
        
        # Blood Counts
        "ABSOLUTE NEUTROPHIL COUNT": ["85048"],
        "NEUTROPHIL COUNT": ["85048"],  # ← ADDED THIS
        "TGL": ["84478"],
    }
    
    # Check for exact matches in variations
    if panel_name_upper in panel_variations:
        return panel_variations[panel_name_upper].copy()
    
    # ✅ FIX: Remove partial matching to prevent cross-contamination
    # Only allow very specific partial matches for compound panels
    specific_partial_matches = {
        "MICROALB/CREAT": ["82043", "82570"],  # Only for microalbumin/creatinine related
        "MICROALBUMIN/CREATININE": ["82043", "82570"],
    }
    
    for key, codes in specific_partial_matches.items():
        if key in panel_name_upper:
            return codes.copy()
    
    # No match found - return empty to avoid incorrect codes
    return []

# ----------------------------------------------------
# ✅ NEW: Function to calculate total amount from CPT codes
# ----------------------------------------------------
def calculate_total_amount(cpt_codes: List[str]) -> str:
    """Calculate total amount for CPT codes and return as formatted string with $"""
    if not cpt_codes:
        return "$0"
    
    total = 0
    for cpt_code in cpt_codes:
        # Clean the CPT code (remove any spaces or special characters)
        clean_cpt = str(cpt_code).strip().upper()
        if clean_cpt in CPT_DICTIONARY:
            total += CPT_DICTIONARY[clean_cpt]
    
    return f"${total}"

# ----------------------------------------------------
# ✅ NEW: Function to track and merge duplicate patients with ALL page numbers
# ----------------------------------------------------
def merge_duplicate_patients(patients_list: List[Dict]) -> List[Dict]:
    """Merge patients with the same name and combine their page numbers and CPT codes"""
    patient_dict = {}
    
    for patient in patients_list:
        patient_name = patient.get('patientName', 'Unknown')
        
        if patient_name in patient_dict:
            # Merge page numbers - collect ALL unique page numbers
            existing_pages = patient_dict[patient_name].get('pageNumbers', [])
            new_pages = patient.get('pageNumbers', [])
            combined_pages = list(set(existing_pages + new_pages))
            combined_pages.sort()  # Sort for consistent display
            patient_dict[patient_name]['pageNumbers'] = combined_pages
            
            # Merge panels ordered (avoid duplicates)
            existing_panels = patient_dict[patient_name].get('panelsOrdered', [])
            new_panels = patient.get('panelsOrdered', [])
            
            # Create a set of existing panel names to avoid duplicates
            existing_panel_names = {panel.get('panelName', '') for panel in existing_panels}
            
            for new_panel in new_panels:
                if new_panel.get('panelName', '') not in existing_panel_names:
                    existing_panels.append(new_panel)
            
            patient_dict[patient_name]['panelsOrdered'] = existing_panels
            
            # Merge CPT codes - combine all unique CPT codes
            existing_cpt = patient_dict[patient_name].get('cptCodes', [])
            new_cpt = patient.get('cptCodes', [])
            combined_cpt = list(set(existing_cpt + new_cpt))
            patient_dict[patient_name]['cptCodes'] = combined_cpt
            
            # Merge diagnosis codes
            existing_diagnosis = patient_dict[patient_name].get('diagnosisCodes', [])
            new_diagnosis = patient.get('diagnosisCodes', [])
            combined_diagnosis = list(set(existing_diagnosis + new_diagnosis))
            patient_dict[patient_name]['diagnosisCodes'] = combined_diagnosis
            
            # Update other fields if they're missing in existing record
            for field in ['doctorName', 'npiNumber', 'patientAddress', 'insuranceId', 'insurancePolicyNumber', 'insuranceCompany']:
                if not patient_dict[patient_name].get(field) and patient.get(field):
                    patient_dict[patient_name][field] = patient[field]
            
        else:
            # First occurrence of this patient
            patient_dict[patient_name] = patient.copy()
    
    return list(patient_dict.values())

# ----------------------------------------------------
# ✅ Enhanced patient data processing with panel CPT codes and page numbers
# ----------------------------------------------------
def process_single_patient_data(patient_data: Dict[str, Any], filename: str, page_number: int) -> Dict[str, Any]:
    """Process and validate data for a single patient with panel CPT code integration and page numbers"""
    try:
        # First, clean and validate the data
        cleaned_data = validate_and_fix_json_data(patient_data)
        
        # Add page number to the patient data
        cleaned_data["pageNumbers"] = [page_number]
        
        # Extract panel CPT codes and add to patient CPT codes
        panel_cpt_codes = []
        if "panelsOrdered" in cleaned_data and cleaned_data["panelsOrdered"]:
            for panel in cleaned_data["panelsOrdered"]:
                if panel.get("panelName"):
                    panel_name = panel["panelName"]
                    # Get CPT codes for this panel - FIXED: No cross-contamination
                    panel_codes = get_cpt_codes_for_panel(panel_name)
                    panel_cpt_codes.extend(panel_codes)
                    
                    # Also add the individual CPT code from the panel if it exists
                    if panel.get("cptCode"):
                        panel_cpt_codes.append(panel["cptCode"])
        
        # Remove duplicates and add to patient CPT codes
        if panel_cpt_codes:
            existing_cpt_codes = cleaned_data.get("cptCodes", [])
            if not isinstance(existing_cpt_codes, list):
                existing_cpt_codes = []
            
            # Combine existing CPT codes with panel CPT codes, remove duplicates
            all_cpt_codes = list(set(existing_cpt_codes + panel_cpt_codes))
            cleaned_data["cptCodes"] = all_cpt_codes
        
        # Calculate total amount for this patient
        total_amount = calculate_total_amount(cleaned_data.get("cptCodes", []))
        cleaned_data["totalAmount"] = total_amount
        
        # Then validate with Pydantic
        structured_data = MedicalBillData.model_validate(cleaned_data)
        parsed_data = structured_data.model_dump()
        parsed_data["filename"] = filename
        parsed_data["totalAmount"] = total_amount  # Ensure it's included
        
        # Add panel CPT codes info for debugging
        parsed_data["panel_cpt_codes_added"] = panel_cpt_codes
        
        return parsed_data
    except Exception as e:
        print(f"❌ Error processing patient data: {e}")
        error_data = {
            "filename": filename,
            "error": f"Error processing patient data: {str(e)}",
            "patientName": patient_data.get('patientName', 'Unknown Patient'),
            "fileType": "Error",
            "doctorName": "Error",
            "dateOfBirth": None,
            "admissionDate": None,
            "diagnosisCodes": [],
            "cptCodes": [],
            "insuranceId": None,
            "insurancePolicyNumber": None,
            "insuranceCompany": None,
            "chartNumber": None,
            "sex": None,
            "npiNumber": None,
            "patientAddress": None,
            "referralDoctorInfo": None,
            "panelsOrdered": [],
            "pageNumbers": [page_number],  # Include page number even for errors
            "panel_cpt_codes_added": [],
            "totalAmount": "$0"  # Default amount for errors
        }
        return error_data

# ----------------------------------------------------
# ✅ Excel Cleaning Function
# ----------------------------------------------------
@app.post("/api/clean-excel-file")
async def clean_excel_file_endpoint(file: UploadFile = File(...)):
    """Endpoint to clean and structure Excel files"""
    try:
        if not file.filename.endswith('.xlsx'):
            raise HTTPException(status_code=400, detail="Only Excel files (.xlsx) are accepted")
        
        # Save uploaded file temporarily
        temp_file_path = f"temp_{file.filename}"
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Clean the Excel file
        result = clean_excel_file(temp_file_path)
        
        # Clean up temp file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        
        return result
        
    except Exception as e:
        return {"success": False, "error": str(e)}

def clean_excel_file(file_path: str) -> Dict[str, Any]:
    """Clean and structure the Excel file using the provided cleaning script"""

    EXCEL_SAVE_PATH = r"C:\Users\mohit\Desktop\EligibilityVerification" 

    try:
        print(f"🔧 Starting Excel cleaning process for: {file_path}")
        
        # ✅ Check and read Excel file (create a blank one if not found)
        if os.path.exists(file_path):
            print(f"✅ Loaded existing Excel file: {file_path}")
            df = pd.read_excel(file_path)
        else:
            print("⚠️ File not found — creating a new blank Excel for testing...")
            df = pd.DataFrame({"Beneficiary": ["Eligibility Benefits Inquiry MBI Lookup Inquiry Eligibility Benefits Response New Inquiry Print Page GLENNA MATHEWS"]})
            df.to_excel(file_path, index=False)
            print(f"✅ Created test Excel at: {file_path}")
            df = pd.read_excel(file_path)

        # Column containing raw text
        RAW_TEXT_COLUMN = "Beneficiary"

        # ✅ Step 1: Normalize & remove unwanted phrases
        def clean_text(val):
            if not isinstance(val, str):
                return val

            val = (
                val.encode("utf-8", "ignore").decode("utf-8")
                .replace("\xa0", " ")
                .replace("\n", " ")
                .replace("\r", " ")
            )
            val = re.sub(r"[\u200b-\u200f\u202a-\u202e]", "", val)
            val = re.sub(r"\s+", " ", val).strip()

            patterns = [
                r"Eligibility\s*Benefits\s*Inquiry\s*MBI\s*Lookup\s*Inquiry\s*Eligibility\s*Benefits\s*Response\s*New\s*Inquiry\s*Print\s*Page",
                r"Return\s*to\s*Top",
            ]
            for p in patterns:
                val = re.sub(p, "", val, flags=re.IGNORECASE)

            return re.sub(r"\s{2,}", " ", val).strip()

        # Clean all object columns
        for col in df.select_dtypes(include=["object"]).columns:
            df[col] = df[col].apply(clean_text)

        # ✅ Step 2: Define regex extraction patterns
        patterns = {
            "Beneficiary": r"([A-Z\s]+)\s+Sex:",
            "Sex": r"Sex\s*[:\-]\s*([A-Z])",
            "DOB": r"DOB\s*[:\-]\s*([\d/]+)",
            "Date of Death": r"Date of Death\s*[:\-]\s*([\d/]+|—|-|None|N/A|Blank)?",
            "Medicare Number": r"Medicare Number\s*[:\-]\s*([A-Z0-9]+)",
            "Transaction ID": r"Transaction ID\s*[:\-]\s*(\d+)",
            "NPI": r"NPI\s*[:\-]\s*([0-9]+)",
            "From Date of Service": r"From Date of Service\s*[:\-]\s*([\d/]+)",
            "To Date of Service": r"To Date of Service\s*[:\-]\s*([\d/]+)",
            # ✅ ADDED: MBI END DATE FIELD
            "MBI End Date": r"MBI End Date\s*[:\-]\s*([\d/]+|—|-|None|N/A)?",
            # ✅ PART A/B FIELDS
            "Part A Effective Date": r"Part A - Beneficiary Details.*?Effective Date:\s*([\d/]+)",
            "Part A Termination Date": r"Part A - Beneficiary Details.*?Termination Date:\s*([\d/]+|—|-|None|N/A)?",
            "Part B Effective Date": r"Part B - Beneficiary Details.*?Effective Date:\s*([\d/]+)",
            "Part B Termination Date": r"Part B - Beneficiary Details.*?Termination Date:\s*([\d/]+|—|-|None|N/A)?",
            # ✅ ADDITIONAL FIELDS
            "MSP Insurer Name": r"Insurer Name:\s*([^\n]+)",
            "MSP Effective Date": r"MSP Diagnosis Code:.*?Effective Date:\s*([\d/]+)",
        }

        # ✅ Step 3: Helpers
        def count_words(text):
            return len(text.split()) if isinstance(text, str) else 0

        def extract_special_sections(text):
            """Extract HMO/MA, MSP, Hospice, and ESRD sections and mark missing ones as 'No'."""
            sections = {
                "HMO/MA Data": "No", 
                "MSP Data": "No", 
                "Hospice Data": "No",
                "ESRD Data": "No"
            }

            # HMO/MA
            hmo_match = re.search(
                r"Health Maintenance Organization/Medicare Advantage\s*\(HMO/MA\).*?Benefit Information\s*([\s\S]*?)(?=Medicare Secondary Payer|Home Health Episode History|Hospice|$)",
                text, re.IGNORECASE | re.DOTALL)
            if hmo_match:
                hmo_text = hmo_match.group(1).strip()
                if hmo_text and not re.search(r"No benefits available", hmo_text, re.IGNORECASE):
                    sections["HMO/MA Data"] = hmo_text

            # MSP
            msp_match = re.search(
                r"Medicare Secondary Payer\s*\(MSP\)\s*Benefit Information\s*([\s\S]*?)(?=Home Health Episode History|Hospice|$)",
                text, re.IGNORECASE | re.DOTALL)
            if msp_match:
                msp_text = msp_match.group(1).strip()
                if msp_text and not re.search(r"No benefits available", msp_text, re.IGNORECASE):
                    sections["MSP Data"] = msp_text

            # Hospice
            hospice_match = re.search(
                r"Hospice Period\s*([\s\S]*?)(?=Diabetic Self-Management Training|$)",
                text, re.IGNORECASE | re.DOTALL)
            if hospice_match:
                hospice_text = hospice_match.group(1).strip()
                if hospice_text and not re.search(r"No benefits available", hospice_text, re.IGNORECASE):
                    sections["Hospice Data"] = hospice_text

            # ESRD
            esrd_match = re.search(
                r"End Stage Renal Disease\s*\(ESRD\)\s*Benefit Information\s*([\s\S]*?)(?=Preventive Services|Smoking Cessation|$)",
                text, re.IGNORECASE | re.DOTALL)
            if esrd_match:
                esrd_text = esrd_match.group(1).strip()
                if esrd_text and not re.search(r"No benefits available", esrd_text, re.IGNORECASE):
                    sections["ESRD Data"] = esrd_text

            return sections

        # ✅ Step 4: Safe regex extraction
        def extract_data_from_text(text):
            extracted = {}
            for field, pattern in patterns.items():
                try:
                    match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
                    if match and match.group(1):
                        extracted[field] = match.group(1).strip()
                    else:
                        extracted[field] = "No"
                except Exception:
                    extracted[field] = "No"
            
            # Extract all special sections including ESRD
            extracted.update(extract_special_sections(text))
            
            return extracted

        # ✅ Step 5: Process Excel rows
        records_processed = 0
        for index, row in df.iterrows():
            text = str(row.get(RAW_TEXT_COLUMN, ""))
            if count_words(text) > 10:
                parsed = extract_data_from_text(text)
                for key, value in parsed.items():
                    if key not in df.columns:
                        df[key] = None
                    df.at[index, key] = value
                records_processed += 1

        # ✅ SPECIFIC FILE NAME AND LOCATION
        cleaned_filename = "Input_Details.xlsx"  # Fixed name
        cleaned_file_path = os.path.join(EXCEL_SAVE_PATH, cleaned_filename)
        
        # Save the cleaned file (overwrite if exists)
        df.to_excel(cleaned_file_path, index=False)
        
        print(f"✅ Excel cleaning completed. Processed {records_processed} records.")
        print(f"✅ Cleaned file saved as: {cleaned_file_path}")
        
        # Print sample beneficiary values
        print("\n🔍 Sample Beneficiary values:")
        print(df["Beneficiary"].head(10).to_string(index=False))
        
        # ✅ Print summary of extracted fields including MBI End Date
        print(f"\n📊 Extracted Fields Summary:")
        key_fields = ["Beneficiary", "Medicare Number", "From Date of Service", "To Date of Service", "MBI End Date"]
        for field in key_fields:
            if field in df.columns:
                available_count = len(df[df[field] != "No"])
                print(f"   - {field}: {available_count}/{len(df)} records with data")
        
        # ✅ Print summary of special sections
        print(f"\n📊 Special Sections Summary:")
        special_sections = ["HMO/MA Data", "MSP Data", "Hospice Data", "ESRD Data"]
        for section in special_sections:
            if section in df.columns:
                available_count = len(df[df[section] != "No"])
                print(f"   - {section}: {available_count}/{len(df)} records with data")
        
        return {
            "success": True,
            "message": f"Excel file cleaned successfully. Processed {records_processed} records.",
            "original_file": file_path,
            "cleaned_file": cleaned_file_path,
            "cleaned_filename": cleaned_filename,
            "records_processed": records_processed,
            "save_location": EXCEL_SAVE_PATH
        }
        
    except Exception as e:
        error_msg = f"Error cleaning Excel file: {str(e)}"
        print(f"❌ {error_msg}")
        traceback.print_exc()
        return {
            "success": False,
            "error": error_msg,
            "original_file": file_path
        }

# ----------------------------------------------------
# ✅ NEW: Quick Clean Endpoint (like Quick EV)
# ----------------------------------------------------
@app.post("/api/quick-clean-excel-file")
async def quick_clean_excel_file():
    """Endpoint to clean the server Excel file - works like Quick EV Check"""
    try:
        # Define the server file path (same as Quick EV)
        server_file_path = "C:/Users/mohit/Desktop/EligibilityVerification/Input_Details.xlsx"
        
        print(f"🔧 Starting Quick Clean process for: {server_file_path}")
        
        # Check if file exists (like Quick EV does)
        if not os.path.exists(server_file_path):
            error_msg = f"Server Excel file not found at: {server_file_path}"
            print(f"❌ {error_msg}")
            return {
                "success": False, 
                "error": error_msg,
                "message": "Server file not found. Please ensure Input_Details.xlsx exists in the EligibilityVerification folder."
            }
        
        print(f"✅ Server file found: {server_file_path}")
        
        # Run the cleaning function directly on the server file
        result = clean_excel_file(server_file_path)
        
        # Add quick clean specific message
        if result.get("success"):
            result["message"] = f"Quick cleaning completed successfully. Processed {result.get('records_processed', 0)} records."
        
        return result
        
    except Exception as e:
        error_msg = f"Error in quick clean: {str(e)}"
        print(f"❌ {error_msg}")
        return {"success": False, "error": error_msg}

# ----------------------------------------------------
# ✅ Billing Script Function (Simple Version)
# ----------------------------------------------------
def run_billing_script_simple(excel_file_path: str) -> Dict[str, Any]:
    """Simple version - let the script run directly in terminal"""
    try:
        script_path = "C:/Users/mohit/Desktop/Billing/billing.py"
        
        print(f"🔍 Starting billing script - ALL OUTPUT WILL SHOW BELOW")
        print(f"📋 Excel file: {excel_file_path}")
        print("=" * 60)
        
        if not os.path.exists(script_path):
            return {"success": False, "error": f"Billing script not found at: {script_path}"}
        
        if not os.path.exists(excel_file_path):
            return {"success": False, "error": f"Excel file not found at: {excel_file_path}"}

        # Just run it and let all output go to the main terminal
        result = subprocess.run(
            [sys.executable, script_path, excel_file_path],
            cwd=os.path.dirname(script_path)
        )
        
        print("=" * 60)
        
        if result.returncode == 0:
            return {"success": True, "message": "Billing process completed"}
        else:
            return {"success": False, "error": f"Script failed with code {result.returncode}"}
            
    except Exception as e:
        return {"success": False, "error": str(e)}

# ----------------------------------------------------
# ✅ Billing Process Endpoint with File Upload
# ----------------------------------------------------
@app.post("/api/run-billing-process-file")
async def run_billing_process_file(file: UploadFile = File(...)):
    """Endpoint to run billing process on uploaded Excel file"""
    try:
        if not file.filename.endswith('.xlsx'):
            raise HTTPException(status_code=400, detail="Only Excel files (.xlsx) are accepted")
        
        # Save uploaded file temporarily in the SAME directory as the billing script
        script_dir = "C:/Users/mohit/Desktop/Billing"
        temp_file_path = os.path.join(script_dir, f"temp_billing_{file.filename}")
        
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Run billing process directly on the uploaded file
        result = run_billing_script_simple(temp_file_path)
        
        # Clean up temp file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        
        return {
            "billing_process": result,
            "excel_file_path": temp_file_path
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/run-billing-process")
async def run_billing_process(file_data: dict):
    """Endpoint to run billing process on generated Excel file"""
    try:
        excel_file_path = file_data.get("excel_file_path")
        
        if not excel_file_path:
            raise HTTPException(status_code=400, detail="Excel file path is required")
        
        if not os.path.exists(excel_file_path):
            raise HTTPException(status_code=400, detail="Excel file not found")
        
        print("🚀 STARTING BILLING PROCESS - USER WILL SEE ALL PROMPTS IN TERMINAL")
        print("💡 TIP: Look at your main terminal window for input prompts")
        
        # Use the simple version that shows everything in terminal
        result = run_billing_script_simple(excel_file_path)
        
        return {
            "billing_process": result,
            "excel_file_path": excel_file_path,
            "message": "Check your terminal for script output and input prompts"
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}

# ----------------------------------------------------
# ✅ NEW: Eligibility Check with File Upload Endpoint - FIXED
# ----------------------------------------------------
@app.post("/api/run-eligibility-check-file")
async def run_eligibility_check_file(file: UploadFile = File(...)):
    """Endpoint to run eligibility verification on uploaded Excel file"""
    try:
        if not file.filename.endswith('.xlsx'):
            raise HTTPException(status_code=400, detail="Only Excel files (.xlsx) are accepted")
        
        # Save uploaded file temporarily in the SAME directory as the eligibility script
        script_dir = "C:/Users/mohit/Desktop/EligibilityVerification"
        temp_file_path = os.path.join(script_dir, f"temp_eligibility_{file.filename}")
        
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Run eligibility check directly on the uploaded file
        result = run_eligibility_script(temp_file_path)
        
        # Clean up temp file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        
        return {
            "eligibility_check": result,
            "excel_file_path": temp_file_path
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}

# ----------------------------------------------------
# ✅ Helper functions (existing)
# ----------------------------------------------------
def run_eligibility_script(excel_file_path: str) -> Dict[str, Any]:
    """Run the eligibility verification script with detailed debugging"""
    try:
        script_path = "C:/Users/mohit/Desktop/EligibilityVerification/eligibility.py"
        
        print(f"🔍 STARTING ELIGIBILITY SCRIPT EXECUTION")
        print(f"📋 Script path: {script_path}")
        print(f"📋 Script exists: {os.path.exists(script_path)}")
        print(f"📁 Excel file path: {excel_file_path}")
        print(f"📁 Excel file exists: {os.path.exists(excel_file_path)}")
        
        if not os.path.exists(script_path):
            error_msg = f"Eligibility script not found at: {script_path}"
            print(f"❌ {error_msg}")
            return {"success": False, "error": error_msg}
        
        if not os.path.exists(excel_file_path):
            error_msg = f"Excel file not found at: {excel_file_path}"
            print(f"❌ {error_msg}")
            return {"success": False, "error": error_msg}

        # Get script directory
        script_dir = os.path.dirname(script_path)
        print(f"📂 Script directory: {script_dir}")
        print(f"📂 Current working directory: {os.getcwd()}")
        
        # Use absolute path for Excel file to ensure it's found
        absolute_excel_path = os.path.abspath(excel_file_path)
        print(f"📁 Absolute Excel file path: {absolute_excel_path}")
        
        # Build the command with absolute path
        cmd = [sys.executable, script_path, absolute_excel_path]
        print(f"🖥️ Command: {cmd}")
        print(f"🖥️ Python executable: {sys.executable}")
        
        # Run the script with detailed logging
        print("🔄 Starting subprocess execution...")
        start_time = datetime.now()
        
        # Capture output to see what's happening
        result = subprocess.run(
           [sys.executable, script_path, excel_file_path],
            cwd=os.path.dirname(script_path)
        )
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print(f"⏱️ Subprocess completed in {duration} seconds")
        print(f"📋 Return code: {result.returncode}")
        print(f"📤 STDOUT: {result.stdout}")
        if result.stderr:
            print(f"📤 STDERR: {result.stderr}")
        
        if result.returncode == 0:
            success_msg = "Eligibility verification completed successfully"
            print(f"✅ {success_msg}")
            return {
                "success": True,
                "output": result.stdout,
                "message": success_msg,
                "duration_seconds": duration
            }
        else:
            error_msg = f"Script failed with return code {result.returncode}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "stderr": result.stderr,
                "stdout": result.stdout,
                "returncode": result.returncode,
                "duration_seconds": duration
            }
            
    except subprocess.TimeoutExpired:
        error_msg = "Eligibility verification script timed out (5 minutes)"
        print(f"❌ {error_msg}")
        return {"success": False, "error": error_msg}
        
    except Exception as e:
        error_msg = f"Failed to run eligibility script: {str(e)}"
        print(f"❌ {error_msg}")
        traceback.print_exc()
        return {"success": False, "error": error_msg}

def validate_and_fix_json_data(json_data):
    """Comprehensive data cleaning and validation before Pydantic validation"""
    
    # Define default values for all required fields
    field_defaults = {
        "fileType": "Unknown",
        "patientName": "Not Found",
        "doctorName": "Not Found",
        "dateOfBirth": None,
        "admissionDate": None,
        "diagnosisCodes": [],
        "cptCodes": [],
        "insuranceId": None,
        "insurancePolicyNumber": None,
        "insuranceCompany": None,
        "chartNumber": None,
        "sex": None,
        "npiNumber": None,
        "patientAddress": None,
        "referralDoctorInfo": None,
        "panelsOrdered": [],
        "pageNumbers": []  # NEW: Initialize page numbers
    }
    
    fixed_data = {}
    
    # Ensure all required fields are present with proper defaults
    for field, default_value in field_defaults.items():
        if field in json_data:
            # Handle list fields specifically
            if field in ["diagnosisCodes", "cptCodes", "pageNumbers"]:  # NEW: Added pageNumbers
                if json_data[field] is None:
                    fixed_data[field] = []
                elif isinstance(json_data[field], list):
                    # ✅ CRITICAL FIX: Remove None values and convert to strings
                    if field == "pageNumbers":
                        # For page numbers, keep as integers
                        fixed_data[field] = [page for page in json_data[field] if page is not None]
                    else:
                        fixed_data[field] = [str(code) for code in json_data[field] if code is not None]
                else:
                    fixed_data[field] = []
            
            # Handle panelsOrdered specifically
            elif field == "panelsOrdered":
                if json_data[field] is None:
                    fixed_data[field] = []
                elif isinstance(json_data[field], list):
                    valid_panels = []
                    for panel in json_data[field]:
                        if isinstance(panel, dict):
                            panel_data = {
                                "panelName": panel.get("panelName", ""),
                                "runInformation": panel.get("runInformation", ""),
                                "cptCode": panel.get("cptCode", ""),
                                "status": panel.get("status", "Unknown")
                            }
                            # Ensure no None values in panel data
                            panel_data = {k: (v if v is not None else "") for k, v in panel_data.items()}
                            valid_panels.append(panel_data)
                    fixed_data[field] = valid_panels
                else:
                    fixed_data[field] = []
            
            # Handle string fields - convert None to default
            elif field in ["patientName", "doctorName", "fileType"] and json_data[field] is None:
                fixed_data[field] = default_value
            
            # Handle optional string fields
            elif json_data[field] is None:
                fixed_data[field] = default_value
            
            else:
                fixed_data[field] = json_data[field]
        else:
            fixed_data[field] = default_value
    
    return fixed_data

def split_pdf_into_chunks(pdf_path: str, chunk_size: int = 5) -> List[str]:
    """Split PDF into smaller PDFs with chunk_size pages each"""
    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    chunk_files = []

    for start in range(0, total_pages, chunk_size):
        end = min(start + chunk_size, total_pages)
        chunk_pdf_path = f"{pdf_path}_chunk_{start+1}_{end}.pdf"
        from PyPDF2 import PdfWriter
        writer = PdfWriter()
        for i in range(start, end):
            writer.add_page(reader.pages[i])
        with open(chunk_pdf_path, "wb") as f:
            writer.write(f)
        chunk_files.append(chunk_pdf_path)

    return chunk_files

def safe_json_loads(raw_text: str):
    """Try to parse Gemini output safely."""
    try:
        cleaned = raw_text.strip()
        # Remove markdown code blocks if present
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        return json.loads(cleaned)
    except Exception as e:
        print(f"⚠️ Failed JSON parse. Error: {e}")
        print(f"⚠️ Raw output preview: {raw_text[:300]}...")
        return []

def generate_excel_data(results: List[Dict]) -> List[Dict]:
    """Convert results to Excel-friendly format with page numbers, CPT count, and Total Amount"""
    combined_data = []

    for item in results:
        # Calculate CPT count
        cpt_count = len(item.get("cptCodes", []))
        
        # Get total amount (already calculated in process_single_patient_data)
        total_amount = item.get("totalAmount", "0$")
        
        # Get ALL page numbers for this patient (comma-separated)
        page_numbers = item.get("pageNumbers", [])
        page_numbers_str = ", ".join(map(str, sorted(page_numbers))) if page_numbers else "N/A"
        
        if item.get("panelsOrdered") and len(item["panelsOrdered"]) > 0:
            for panel_index, panel in enumerate(item["panelsOrdered"]):
                combined_data.append({
                    "File Name": item.get("filename", ""),
                    "File Type": item.get("fileType", ""),
                    "Patient Name": item.get("patientName", ""),
                    "Doctor Name": item.get("doctorName", ""),
                    "NPI Number": item.get("npiNumber", "N/A"),
                    "Patient Address": item.get("patientAddress", "N/A"),
                    "Referral Doctor Info": item.get("referralDoctorInfo", "N/A"),
                    "Date of Birth": item.get("dateOfBirth", ""),
                    "Admission Date": item.get("admissionDate", ""),
                    "Sex": item.get("sex", ""),
                    "Insurance ID": item.get("insuranceId", ""),
                    "Insurance Policy Number": item.get("insurancePolicyNumber", ""),
                    "Insurance Company": item.get("insuranceCompany", ""),
                    "Chart Number": item.get("chartNumber", ""),
                    "Diagnosis Codes": ", ".join(item.get("diagnosisCodes", [])) if isinstance(item.get("diagnosisCodes"), list) else item.get("diagnosisCodes", ""),
                    "Patient CPT Codes": ", ".join(item.get("cptCodes", [])) if isinstance(item.get("cptCodes"), list) else item.get("cptCodes", ""),
                    "CPT Count": cpt_count,  # NEW: CPT Count column
                    "Total Amount": total_amount,  # NEW: Total Amount column with $ formatting
                    "Panel Number": panel_index + 1,
                    "Panel Name": panel.get("panelName", ""),
                    "Run Information": panel.get("runInformation", ""),
                    "Panel CPT Code": panel.get("cptCode", ""),
                    "Status": panel.get("status", "Unknown"),
                    "Page Numbers": page_numbers_str,  # ✅ FIXED: Now shows ALL page numbers
                    "Patient Index": item.get("patient_index", 1),
                })
        else:
            combined_data.append({
                "File Name": item.get("filename", ""),
                "File Type": item.get("fileType", ""),
                "Patient Name": item.get("patientName", ""),
                "Doctor Name": item.get("doctorName", ""),
                "NPI Number": item.get("npiNumber", "N/A"),
                "Patient Address": item.get("patientAddress", "N/A"),
                "Referral Doctor Info": item.get("referralDoctorInfo", "N/A"),
                "Date of Birth": item.get("dateOfBirth", ""),
                "Admission Date": item.get("admissionDate", ""),
                "Sex": item.get("sex", ""),
                "Insurance ID": item.get("insuranceId", ""),
                "Insurance Policy Number": item.get("insurancePolicyNumber", ""),
                "Insurance Company": item.get("insuranceCompany", ""),
                "Chart Number": item.get("chartNumber", ""),
                "Diagnosis Codes": ", ".join(item.get("diagnosisCodes", [])) if isinstance(item.get("diagnosisCodes"), list) else item.get("diagnosisCodes", ""),
                "Patient CPT Codes": ", ".join(item.get("cptCodes", [])) if isinstance(item.get("cptCodes"), list) else item.get("cptCodes", ""),
                "CPT Count": cpt_count,  # NEW: CPT Count column
                "Total Amount": total_amount,  # NEW: Total Amount column with $ formatting
                "Panel Number": "No panels",
                "Panel Name": "",
                "Run Information": "",
                "Panel CPT Code": "",
                "Status": "",
                "Page Numbers": page_numbers_str,  # ✅ FIXED: Now shows ALL page numbers
                "Patient Index": item.get("patient_index", 1),
            })
    
    return combined_data

# ----------------------------------------------------
# ✅ API Endpoints
# ----------------------------------------------------
@app.post("/api/analyze-medical-bill")
async def analyze_medical_bill(medicalFiles: List[UploadFile] = File(...)):
    results = []

    for file in medicalFiles:
        if file.content_type != "application/pdf":
            results.append({
                "filename": file.filename,
                "error": "Only PDF files are accepted."
            })
            continue

        temp_file_path = f"temp_{file.filename}"
        uploaded_file = None

        try:
            # Save uploaded file temporarily
            with open(temp_file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Split PDF into chunks
            pdf_chunks = split_pdf_into_chunks(temp_file_path, chunk_size=5)

            # Process each chunk and track page numbers
            all_patients_from_file = []
            
            for chunk_index, chunk_path in enumerate(pdf_chunks):
                # Calculate actual page numbers for this chunk
                start_page = chunk_index * 5 + 1
                end_page = start_page + 4  # Since chunk_size is 5
                current_page_range = list(range(start_page, min(start_page + 5, start_page + len(PdfReader(chunk_path).pages) + 1)))
                
                print(f"📄 Processing chunk {chunk_index + 1}: pages {current_page_range}")
                
                # Upload chunk to Gemini
                uploaded_file = client.files.upload(file=chunk_path)

                # Updated prompt with page number extraction
                prompt = """Extract medical billing information from ALL PAGES of this document and return a JSON array of ALL patients found.

Return a JSON array where each element is an object with this exact structure:

[
  {
    "fileType": "string describing document type",
    "patientName": "full patient name or 'Not Found' if not found",
    "doctorName": "attending doctor name or 'Not Found' if not found", 
    "dateOfBirth": "patient date of birth or null if not found",
    "admissionDate": "admission date or date of service or null if not found",
    "diagnosisCodes": ["list", "of", "diagnosis", "codes"] or empty array [],
    "cptCodes": ["list", "of", "cpt", "codes"] or empty array [],
    "insuranceId": "insurance ID number or null if not found",
    "insurancePolicyNumber": "insurance policy number or null if not found",
    "insuranceCompany": "insurance company name or null if not found",
    "chartNumber": "patient chart number or null if not found",
    "sex": "patient gender/sex (MALE/FEMALE) or null if not found",
    "npiNumber": "NPI number or null if not found",
    "patientAddress": "patient address or null if not found",
    "referralDoctorInfo": "referral doctor information or null if not found",
    "panelsOrdered": [
      {
        "panelName": "name of the panel/test",
        "runInformation": "run details and timestamp",
        "cptCode": "CPT code for the test",
        "status": "Completed" or "Pending" or "Unknown"
      }
    ],
    "pageNumbers": [1]  // IMPORTANT: Include the page number where this patient appears
  }
]

CRITICAL INSURANCE FIELD EXTRACTION:

INSURANCE ID vs POLICY NUMBER:
- "Insurance ID:" field → Extract as "insuranceId" (usually just "1" in these documents)
- "Policy No:" field → Extract as "insurancePolicyNumber" (the actual unique policy number like "8JC0TH0PG45")
- These are TWO SEPARATE FIELDS - do NOT mix them up

INSURANCE COMPANY:
- "Insurance Co:" field → Extract as "insuranceCompany" (e.g., "MEDICARE")

DOCUMENT STRUCTURE ANALYSIS:
- This is a LABORATORY REQUISITION document from MS Diagnostic Laboratory, LLC
- Each page (or set of pages) contains a DIFFERENT PATIENT
- Extract ALL patients from ALL pages

PAGE NUMBER EXTRACTION:
- Look for page numbers in the document (usually at bottom: "Page 450", "Page 451", etc.)
- For each patient, record the page number where they appear
- If a patient appears on multiple pages, include ALL page numbers in the array

PANELS ORDERED EXTRACTION:
- Look for "Panels Ordered" tables with three columns: "Panel Name", "Run Information", "CPT Codes"
- For EACH panel/test, extract ALL THREE columns
- Determine status based on Run Information:
  * If "Run by:" is present → Status: "Completed"
  * If no run info or unclear → Status: "Unknown"

PATIENT IDENTIFICATION:
- Each patient has their own "Demographics" section
- Extract "Name:", "Patient #:", "Birth:", "Collection Date:", "Gender:"
- Extract "Gender:" field as sex (MALE/FEMALE)

DOCTOR INFORMATION:
- Extract from "Doctor:" field

DOCUMENT TYPE:
- Set fileType as "Laboratory Requisition"

ADDITIONAL FIELDS:
- ALWAYS include: "npiNumber", "patientAddress", "referralDoctorInfo"
- Extract "NPI:" or "NPI Number" exactly as shown
- Extract full patient "Address:" from demographics
- Extract referral doctor info from relevant lines

Return ONLY the JSON array of patient objects, nothing else.
Ensure EVERY field is present for EACH patient, even if the value is null or empty array.
"""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[uploaded_file, prompt],
                    config={"response_mime_type": "application/json"}
                )

                # Use safe JSON parsing
                json_data = safe_json_loads(response.text)
                
                if isinstance(json_data, list):
                    for i, patient_data in enumerate(json_data):
                        # Process patient with actual page number
                        processed_patient = process_single_patient_data(patient_data, file.filename, current_page_range[0] + i)
                        processed_patient["patient_index"] = i + 1
                        all_patients_from_file.append(processed_patient)
                elif isinstance(json_data, dict):
                    # Handle single patient case
                    processed_patient = process_single_patient_data(json_data, file.filename, current_page_range[0])
                    processed_patient["patient_index"] = 1
                    all_patients_from_file.append(processed_patient)
                else:
                    print(f"⚠️ Unexpected response format from Gemini for {file.filename}")

            # ✅ FIXED: Merge duplicate patients from this file with ALL page numbers
            merged_patients = merge_duplicate_patients(all_patients_from_file)
            results.extend(merged_patients)

        except APIError as e:
            print("❌ Gemini API Error:", e)
            traceback.print_exc()
            results.append({
                "filename": file.filename,
                "error": f"Gemini API Error: {str(e)}"
            })
        except Exception as e:
            print("❌ Unexpected Error:", e)
            traceback.print_exc()
            results.append({
                "filename": file.filename,
                "error": f"Unexpected error: {str(e)}"
            })
        finally:
            if uploaded_file:
                try:
                    client.files.delete(name=uploaded_file.name)
                except Exception as cleanup_e:
                    print(f"⚠️ Warning: Could not delete file from Gemini API: {cleanup_e}")
            # Cleanup temp files
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
            for chunk_path in pdf_chunks:
                if os.path.exists(chunk_path):
                    os.remove(chunk_path)

    # Generate Excel file automatically after analysis
    if results and not any('error' in result for result in results):
        try:
            excel_data = generate_excel_data(results)
            df = pd.DataFrame(excel_data)
            
            filename = f"Input_Details.xlsx"
            full_path = os.path.join(EXCEL_SAVE_PATH, filename)
            
            # Save to specific location
            df.to_excel(full_path, index=False, engine='openpyxl')
            
            print(f"✅ Excel file saved to: {full_path}")
            
            # Add file path to response
            for result in results:
                result["excel_file_path"] = full_path
                
        except Exception as e:
            print(f"❌ Error saving Excel file: {e}")
            for result in results:
                result["excel_file_path"] = f"Error: {str(e)}"

    return {"results": results}

@app.post("/api/generate-excel")
async def generate_excel_endpoint(medical_data: dict):
    """Endpoint to generate Excel file from medical data"""
    try:
        results = medical_data.get("results", [])
        run_eligibility = medical_data.get("run_eligibility_check", False)
        
        if not results:
            raise HTTPException(status_code=400, detail="No data provided to generate Excel")
        
        excel_data = generate_excel_data(results)
        df = pd.DataFrame(excel_data)
        
        filename = f"Input_Details.xlsx"
        full_path = os.path.join(EXCEL_SAVE_PATH, filename)
        
        # Save to specific location
        df.to_excel(full_path, index=False, engine='openpyxl')
        
        response_data = {
            "success": True, 
            "message": f"File saved to: {full_path}",
            "file_path": full_path,
            "filename": filename
        }
        
        # Run eligibility check if requested
        if run_eligibility:
            print("🔄 Running eligibility check after Excel generation...")
            eligibility_result = run_eligibility_script(full_path)
            response_data["eligibility_check"] = eligibility_result
        
        return response_data
        
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/download-excel/{filename}")
async def download_excel(filename: str):
    """Endpoint to download generated Excel file"""
    file_path = os.path.join(EXCEL_SAVE_PATH, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

@app.get("/")
async def health_check():
    return {
        "status": "healthy", 
        "message": "Medical Bill Analyzer API is running",
        "excel_save_path": EXCEL_SAVE_PATH
    }

@app.post("/api/run-eligibility-check")
async def run_eligibility_check(file_data: dict):
    """Endpoint to run eligibility verification on generated Excel file"""
    try:
        excel_file_path = file_data.get("excel_file_path")
        
        if not excel_file_path or not os.path.exists(excel_file_path):
            raise HTTPException(
                status_code=400, 
                detail="Excel file path is required and must exist"
            )
        
        # Run the eligibility verification script
        result = run_eligibility_script(excel_file_path)
        
        return {
            "eligibility_check": result,
            "excel_file_path": excel_file_path
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)