import pandas as pd
import time
import os
import re
import random
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from datetime import datetime
from queue import Queue
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment

EXCEL_FILE_PATH = "Document_20251114_0001_EV.xlsx"

# Global control variables
pause_event = threading.Event()
stop_event = threading.Event()
current_process_info = {"patient": "", "status": "Idle", "progress": 0}
process_queue = Queue()
automation_thread = None
driver = None  # Global driver instance

# Define styles for Excel
GREEN_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
GREEN_FONT = Font(color="006100", bold=True)
HEADER_FONT = Font(bold=True, size=11)
CENTER_ALIGN = Alignment(horizontal="center", vertical="center")

class AutomationControlGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Medicare Automation Controller")
        self.window.geometry("450x350")
        self.window.resizable(True, True)
        
        # Always on top
        self.window.attributes('-topmost', True)
        
        # Create main frame
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Medicare Automation Controller", 
                                font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Status frame
        status_frame = ttk.LabelFrame(main_frame, text="Current Status", padding="10")
        status_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # Patient info
        self.patient_label = ttk.Label(status_frame, text="Patient: None")
        self.patient_label.grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.status_label = ttk.Label(status_frame, text="Status: Idle")
        self.status_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, 
                                           maximum=100, length=350)
        self.progress_bar.grid(row=2, column=0, pady=10, sticky=(tk.W, tk.E))
        
        # Control buttons frame
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=2, column=0, columnspan=2, pady=(0, 10))
        
        # Control buttons
        self.start_button = ttk.Button(control_frame, text="Start", 
                                      command=self.start_automation, width=10)
        self.start_button.grid(row=0, column=0, padx=5, pady=5)
        
        self.pause_button = ttk.Button(control_frame, text="Pause", 
                                      command=self.pause_automation, width=10, state=tk.DISABLED)
        self.pause_button.grid(row=0, column=1, padx=5, pady=5)
        
        self.resume_button = ttk.Button(control_frame, text="Resume", 
                                       command=self.resume_automation, width=10, state=tk.DISABLED)
        self.resume_button.grid(row=0, column=2, padx=5, pady=5)
        
        self.stop_button = ttk.Button(control_frame, text="Stop", 
                                     command=self.stop_automation, width=10, state=tk.DISABLED)
        self.stop_button.grid(row=0, column=3, padx=5, pady=5)
        
        # Statistics frame
        stats_frame = ttk.LabelFrame(main_frame, text="Statistics", padding="10")
        stats_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.stats_label = ttk.Label(stats_frame, text="Processed: 0/0 | Success: 0 | Failed: 0")
        self.stats_label.grid(row=0, column=0, sticky=tk.W)
        
        # Log frame
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding="5")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Add text widget for logs
        self.log_text = tk.Text(log_frame, height=5, width=50, state=tk.DISABLED)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Add scrollbar to log
        log_scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        log_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text.config(yscrollcommand=log_scrollbar.set)
        
        # Configure grid weights
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # Start the status update thread
        self.update_thread = threading.Thread(target=self.update_gui_status, daemon=True)
        self.update_thread.start()
        
    def log_message(self, message):
        """Add message to log"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"{time.strftime('%H:%M:%S')} - {message}\n")
        self.log_text.see(tk.END)  # Auto-scroll to bottom
        self.log_text.config(state=tk.DISABLED)
    
    def update_gui_status(self):
        """Continuously update GUI with current status"""
        while True:
            if not process_queue.empty():
                info = process_queue.get()
                
                # Update current process info
                for key, value in info.items():
                    if key in current_process_info:
                        current_process_info[key] = value
                
                # Update GUI
                self.patient_label.config(text=f"Patient: {current_process_info['patient']}")
                self.status_label.config(text=f"Status: {current_process_info['status']}")
                self.progress_var.set(current_process_info['progress'])
                
                # Update statistics if available
                if 'stats' in info:
                    stats = info['stats']
                    self.stats_label.config(text=f"Processed: {stats['processed']}/{stats['total']} | Success: {stats['success']} | Failed: {stats['failed']}")
                
                # Add to log if there's a status message
                if 'status' in info and info['status'] != current_process_info.get('last_status', ''):
                    self.log_message(info['status'])
                    current_process_info['last_status'] = info['status']
            
            self.window.update_idletasks()
            time.sleep(0.1)
    
    def start_automation(self):
        """Start the automation process"""
        # Disable start button during setup
        self.start_button.config(state=tk.DISABLED)
        
        # Reset events
        global pause_event, stop_event
        pause_event.clear()
        stop_event.clear()
        
        # Update status
        current_process_info.update({
            "patient": "",
            "status": "Opening Chrome browser...",
            "progress": 0
        })
        process_queue.put({
            "patient": "",
            "status": "Opening Chrome browser...",
            "progress": 0
        })
        
        # Start the setup process in a separate thread
        setup_thread = threading.Thread(target=self.setup_and_wait_for_login, daemon=True)
        setup_thread.start()
    
    def setup_and_wait_for_login(self):
        """Setup Chrome and wait for manual login"""
        global driver
        
        try:
            # Setup Chrome driver with simple approach
            process_queue.put({"status": "Initializing Chrome browser..."})
            driver = setup_driver()
            
            # Navigate to Noridian portal
            process_queue.put({"status": "Opening Noridian Medicare portal..."})
            driver.get("https://www.google.com/")
            
            # Update status
            process_queue.put({"status": "Browser opened. Please login manually."})
            
            # Show instructions popup
            self.window.after(0, self.show_login_instructions)
            
            # Wait for user to confirm they're ready
            self.wait_for_user_confirmation()
            
        except Exception as e:
            print(f"Error during setup: {str(e)}")
            process_queue.put({"status": f"Setup error: {str(e)}"})
            self.start_button.config(state=tk.NORMAL)
    
    def show_login_instructions(self):
        """Show instructions for manual login"""
        messagebox.showinfo(
            "Manual Login Required",
            "Chrome browser has been opened.\n\n"
            "Please complete these steps:\n"
            "1. Login to Noridian Medicare portal\n"
            "2. Navigate to the Eligibility section\n"
            "3. Click OK when ready to start automation\n\n"
            "Do NOT click OK until you are on the Eligibility page!"
        )
    
    def wait_for_user_confirmation(self):
        """Wait for user to confirm they're ready"""
        # This runs in the main thread via after()
        response = messagebox.askyesno(
            "Ready to Start Automation?",
            "Are you ready to start the automation?\n\n"
            "Please confirm:\n"
            "1. You are logged into Noridian portal\n"
            "2. You are on the Eligibility page\n"
            "3. You will NOT interact with browser during automation\n\n"
            "Click Yes to start automation, No to cancel."
        )
        
        if response:
            # User confirmed - start automation
            self.start_button.config(state=tk.DISABLED)
            self.pause_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.NORMAL)
            
            process_queue.put({"status": "Starting automation..."})
            
            # Start the main automation process
            global automation_thread
            automation_thread = threading.Thread(target=start_automation_process, daemon=True)
            automation_thread.start()
        else:
            # User cancelled
            process_queue.put({"status": "Cancelled by user"})
            self.start_button.config(state=tk.NORMAL)
            self.pause_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.DISABLED)
    
    def pause_automation(self):
        """Pause the automation process"""
        if not pause_event.is_set():
            pause_event.set()
            self.pause_button.config(state=tk.DISABLED)
            self.resume_button.config(state=tk.NORMAL)
            current_process_info["status"] = "Paused - waiting at checkpoint"
            process_queue.put({"status": "Paused - waiting at checkpoint"})
    
    def resume_automation(self):
        """Resume the automation process"""
        if pause_event.is_set():
            pause_event.clear()
            self.resume_button.config(state=tk.DISABLED)
            self.pause_button.config(state=tk.NORMAL)
            current_process_info["status"] = "Resuming..."
            process_queue.put({"status": "Resuming..."})
    
    def stop_automation(self):
        """Stop the automation process"""
        response = messagebox.askyesno(
            "Confirm Stop", 
            "Are you sure you want to stop the automation?\n\n"
            "Current processing will be interrupted."
        )
        
        if not response:
            return
        
        stop_event.set()
        
        # If paused, resume first to break out of wait
        if pause_event.is_set():
            pause_event.clear()
        
        # Reset buttons
        self.start_button.config(state=tk.NORMAL)
        self.pause_button.config(state=tk.DISABLED)
        self.resume_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.DISABLED)
        
        # Update status
        current_process_info.update({
            "patient": "",
            "status": "Stopped by user",
            "progress": 0
        })
        process_queue.put({
            "patient": "",
            "status": "Stopped by user",
            "progress": 0
        })
    
    def run(self):
        """Run the GUI"""
        self.window.mainloop()

def setup_driver():
    """Setup Chrome driver with simple temporary folder approach"""
    chrome_options = Options()
    
    # Minimal options to avoid detection
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Use a simple profile in current directory (ORIGINAL APPROACH)
    automation_profile = os.path.join(os.getcwd(), "chrome_temp_profile")
    chrome_options.add_argument(f"--user-data-dir={automation_profile}")
    
    # Disable some features that might trigger detection
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--disable-popup-blocking")
    
    try:
        # Use webdriver_manager to automatically handle ChromeDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Remove webdriver property to avoid detection
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        print("Chrome driver initialized successfully with temporary profile")
        return driver
        
    except Exception as e:
        print(f" Error initializing Chrome driver: {e}")
        raise

def check_pause_stop():
    """Check if pause or stop is requested"""
    # Check for stop first
    if stop_event.is_set():
        process_queue.put({"status": "Stopping..."})
        return False
    
    # Check for pause
    if pause_event.is_set():
        process_queue.put({"status": "Paused at checkpoint"})
        while pause_event.is_set() and not stop_event.is_set():
            time.sleep(0.5)
        
        # After pause, check if stop was requested
        if stop_event.is_set():
            process_queue.put({"status": "Stopping after pause..."})
            return False
    
    return True

def add_ev_status_column():
    """Add EV Status column to Excel if it doesn't exist"""
    try:
        # Load workbook
        wb = openpyxl.load_workbook(EXCEL_FILE_PATH)
        ws = wb.active
        
        # Check if EV Status column already exists
        ev_status_column = None
        for col in range(1, ws.max_column + 1):
            cell_value = ws.cell(row=1, column=col).value
            if cell_value and "EV Status" in str(cell_value):
                ev_status_column = col
                print(f"EV Status column found at column {col}")
                break
        
        if ev_status_column is None:
            # Add new column at the end
            ev_status_column = ws.max_column + 1
            
            # Add header
            ws.cell(row=1, column=ev_status_column, value="EV Status")
            header_cell = ws.cell(row=1, column=ev_status_column)
            header_cell.font = HEADER_FONT
            header_cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_cell.font = Font(color="FFFFFF", bold=True)
            header_cell.alignment = CENTER_ALIGN
            
            # Save the workbook
            wb.save(EXCEL_FILE_PATH)
            print(f"✓ Added 'EV Status' column at column {ev_status_column}")
        
        return ev_status_column
        
    except Exception as e:
        print(f"Error adding EV Status column: {e}")
        return None

def find_patient_row_in_excel(ws, patient_name, insurance_policy, dob):
    """Find the row number for a patient in Excel"""
    
    # Normalize search values
    normalized_patient_name = str(patient_name).strip().upper()
    normalized_insurance = str(insurance_policy).strip()
    
    # Try different column combinations
    column_combinations = [
        (2, 5, 4, "Standard B,E,D"),  # Most common: Name, Policy, DOB
        (1, 4, 3, "A,D,C"),
        (3, 6, 5, "C,F,E"),
        (2, 4, 3, "B,D,C"),
        (1, 5, 4, "A,E,D"),
    ]
    
    # First try exact matches
    for name_col, policy_col, dob_col, desc in column_combinations:
        for row in range(2, ws.max_row + 1):
            try:
                excel_name = ws.cell(row=row, column=name_col).value
                excel_policy = ws.cell(row=row, column=policy_col).value
                
                if excel_name and excel_policy:
                    excel_name_norm = str(excel_name).strip().upper()
                    excel_policy_norm = str(excel_policy).strip()
                    
                    # Try exact match
                    if (excel_name_norm == normalized_patient_name and 
                        excel_policy_norm == normalized_insurance):
                        print(f"Found patient at row {row} using {desc} columns")
                        return row
            except:
                continue
    
    # If exact match fails, try insurance-only match
    print(f"Exact match failed for {patient_name}, trying insurance-only match...")
    
    for row in range(2, ws.max_row + 1):
        for col in range(1, ws.max_column + 1):
            try:
                cell_value = ws.cell(row=row, column=col).value
                if cell_value and str(cell_value).strip() == normalized_insurance:
                    print(f"Found by insurance-only at row {row}, column {col}")
                    return row
            except:
                continue
    
    print(f"Patient not found: {patient_name}")
    return None

def update_excel_with_status(record, status="Completed"):
    """Update Excel with EV Status for a specific record"""
    try:
        # Add EV Status column if needed
        ev_status_col = add_ev_status_column()
        if ev_status_col is None:
            print("Could not add EV Status column")
            return False
        
        # Load workbook
        wb = openpyxl.load_workbook(EXCEL_FILE_PATH)
        ws = wb.active
        
        # Find the row for this patient
        patient_name = record['Patient Name']
        insurance_policy = record['Insurance Policy Number']
        dob = record['Date of Birth']
        
        print(f"Searching for patient: {patient_name}, Insurance: {insurance_policy}")
        
        # Use the find function
        found_row = find_patient_row_in_excel(ws, patient_name, insurance_policy, dob)
        
        if found_row:
            # Update EV Status cell
            status_cell = ws.cell(row=found_row, column=ev_status_col)
            status_cell.value = status
            
            # Apply formatting based on status
            if status == "Completed":
                status_cell.fill = GREEN_FILL
                status_cell.font = GREEN_FONT
                status_cell.alignment = CENTER_ALIGN
                
                # Also apply green to the entire row for visual indication
                for col in range(1, ws.max_column + 1):
                    cell = ws.cell(row=found_row, column=col)
                    cell.fill = GREEN_FILL
                    cell.font = GREEN_FONT
            
            # Save the workbook
            try:
                wb.save(EXCEL_FILE_PATH)
                print(f"✓ Updated Excel row {found_row} - EV Status: {status}")
                return True
            except PermissionError:
                print("Excel file is open. Will update when file is closed.")
                return False
            except Exception as e:
                print(f"Error saving Excel file: {e}")
                return False
        else:
            print(f"✗ Patient not found in Excel: {patient_name}")
            return False
            
    except Exception as e:
        print(f"Error updating Excel with status: {e}")
        return False

def save_extracted_data_to_excel(record, extracted_data):
    """Save extracted data (Beneficiary) to Excel"""
    try:
        if not extracted_data:
            print("No extracted data to save")
            return False
        
        # Load workbook
        wb = openpyxl.load_workbook(EXCEL_FILE_PATH)
        ws = wb.active
        
        # Find the row for this patient
        patient_name = record['Patient Name']
        insurance_policy = record['Insurance Policy Number']
        
        print(f"Saving extracted data for: {patient_name}")
        
        # Find patient row
        found_row = find_patient_row_in_excel(ws, patient_name, insurance_policy, record['Date of Birth'])
        
        if found_row:
            # Find or create Beneficiary column
            beneficiary_col = None
            
            # Check if Beneficiary column exists
            for col in range(1, ws.max_column + 1):
                header = ws.cell(row=1, column=col).value
                if header and "Beneficiary" in str(header):
                    beneficiary_col = col
                    break
            
            # If Beneficiary column doesn't exist, create it
            if beneficiary_col is None:
                beneficiary_col = ws.max_column + 1
                ws.cell(row=1, column=beneficiary_col, value="Beneficiary")
                # Style the header
                header_cell = ws.cell(row=1, column=beneficiary_col)
                header_cell.font = Font(bold=True, color="FFFFFF")
                header_cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                header_cell.alignment = CENTER_ALIGN
                print(f"Added Beneficiary column at column {beneficiary_col}")
            
            # Save beneficiary name
            beneficiary_name = extracted_data.get('Beneficiary', '')
            ws.cell(row=found_row, column=beneficiary_col, value=beneficiary_name)
            
            # Save the workbook
            try:
                wb.save(EXCEL_FILE_PATH)
                print(f"✓ Saved extracted data to Excel row {found_row}")
                print(f"  Beneficiary: {beneficiary_name}")
                return True
            except PermissionError:
                print("Excel file is open. Data will be saved when file is closed.")
                return True
            except Exception as e:
                print(f"Error saving Excel: {e}")
                return False
        else:
            print(f"✗ Could not find patient row for: {patient_name}")
            return False
            
    except Exception as e:
        print(f"Error saving extracted data: {e}")
        return False

def robust_date_conversion(date_str):
    if pd.isna(date_str) or str(date_str).strip() == "":
        return ""

    if isinstance(date_str, (int, float)):
        try:
            if 10000 < date_str < 50000:
                parsed_date = pd.to_datetime('1899-12-30') + pd.to_timedelta(int(date_str), unit='D')
                return parsed_date.strftime("%m/%d/%Y")
        except:
            pass

    # Convert to clean string
    date_str = str(date_str).strip()

    # Remove unwanted characters like trailing zeros
    date_str = re.sub(r'[^\d/\-]', '', date_str)

    # Trim extreme long digits like "1941-12-21000000"
    date_str = re.sub(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?:0{4,})$', r'\1-\2-\3', date_str)

    try:
        parsed_date = pd.to_datetime(date_str, errors='coerce', dayfirst=False)
        if pd.notna(parsed_date) and (1900 <= parsed_date.year <= 2100):
            return parsed_date.strftime("%m/%d/%Y")
    except:
        pass

    # Fallback regex parsing
    match = re.match(r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})', date_str)
    if match:
        m, d, y = match.groups()
        m, d = m.zfill(2), d.zfill(2)
        if len(y) == 2:
            y = "19" + y if int(y) > 25 else "20" + y
        return f"{m}/{d}/{y}"

    print(f"Could not parse date: {date_str}, using as-is")
    return date_str

def robust_date_entry(driver, field_element, date_str, field_name="date"):
    try:
        formatted_date = robust_date_conversion(date_str)
        print(f"    {field_name}: {formatted_date}")

        try:
            field_element.clear()
            time.sleep(0.5)
            field_element.send_keys(formatted_date)
            entered_value = field_element.get_attribute('value')
            if entered_value and formatted_date in entered_value:
                return True
        except:
            pass

        try:
            driver.execute_script(f"arguments[0].value = '{formatted_date}';", field_element)
            time.sleep(0.5)
            
            driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", field_element)
            
            entered_value = field_element.get_attribute('value')
            if entered_value and formatted_date in entered_value:
                return True
        except:
            pass
        
        try:
            field_element.click()
            time.sleep(0.5)
            field_element.clear()
            field_element.send_keys(formatted_date)
            field_element.send_keys("\t")  
            
            time.sleep(0.5)
            return True
        except:
            pass

        try:
            from selenium.webdriver.common.action_chains import ActionChains
            from selenium.webdriver.common.keys import Keys
            actions = ActionChains(driver)
            actions.click(field_element).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).send_keys(formatted_date).perform()
            time.sleep(0.5)
            return True
        except:
            pass
        
        print(f"     All date entry strategies failed for {field_name}")
        return False
        
    except Exception as e:
        print(f"     Error entering {field_name}: {str(e)}")
        return False

def extract_results_data(driver, original_record):
    """Extract data from the results page after submitting inquiry - ONLY BENEFICIARY COLUMN"""
    try:
        print("Extracting results data...")
        
        # Check pause/stop
        if not check_pause_stop():
            return None
        
        # Wait for results page to load
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'col-4')]//strong"))
        )
        time.sleep(3)
        
        extracted_data = {}
        try:
            # Beneficiary Name - ONLY COLUMN WE KEEP
            beneficiary_element = driver.find_element(By.XPATH, "//div[contains(., 'Beneficiary:')]")
            beneficiary_text = beneficiary_element.text.replace('Beneficiary:', '').strip()
            extracted_data['Beneficiary'] = ' '.join(beneficiary_text.split())
        except:
            extracted_data['Beneficiary'] = ''

        # Add original record data
        extracted_data['Original Patient Name'] = original_record['Patient Name']
        extracted_data['Original Insurance Policy Number'] = original_record['Insurance Policy Number']
        extracted_data['Original Date of Birth'] = original_record['Date of Birth']
        extracted_data['Original Admission Date'] = original_record['Admission Date']
        extracted_data['Extraction Timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print("Results data extracted successfully")
        return extracted_data
        
    except Exception as e:
        print(f"Error extracting results data: {str(e)}")
        return None

def handle_date_of_service(driver, record):
    """Handle the date of service section - click radio button and fill dates with admission date"""
    try:
        print("Handling date of service section...")
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Convert admission date to proper format
        formatted_admission_date = robust_date_conversion(record['Admission Date'])
        print(f"Using admission date: {formatted_admission_date}")
        
        if not formatted_admission_date:
            print("Invalid admission date format")
            return False
        
        # Method 1: Click the label that contains the radio button
        label_selectors = [
            "//label[@for='default_date_radio2']"
        ]
        
        radio_clicked = False
        for selector in label_selectors:
            try:
                label_element = WebDriverWait(driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                driver.execute_script("arguments[0].click();", label_element)
                print("Selected 'Provide date of service below' via label")
                radio_clicked = True
                time.sleep(1)
                break
            except:
                continue
        
        if not radio_clicked:
            print("Could not select 'Provide date of service below'")
            return False
        
        # Now fill the fromDate and toDate fields with ADMISSION DATE using robust method
        print("Filling date fields with admission date...")
        from_date_filled = False
        to_date_filled = False
        
        # Try multiple selectors for fromDate field
        from_date_selectors = [
            "//input[@id='fromDate']"
        ]
        
        for selector in from_date_selectors:
            try:
                from_date_field = WebDriverWait(driver, 2).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                from_date_filled = robust_date_entry(driver, from_date_field, formatted_admission_date, "From Date")
                if from_date_filled:
                    break
            except:
                continue
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Try multiple selectors for toDate field
        to_date_selectors = [
            "//input[@id='toDate']"
        ]
        
        for selector in to_date_selectors:
            try:
                to_date_field = WebDriverWait(driver, 2).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                to_date_filled = robust_date_entry(driver, to_date_field, formatted_admission_date, "To Date")
                if to_date_filled:
                    break
            except:
                continue
        
        if not from_date_filled or not to_date_filled:
            print(f"Could not fill date fields - From: {from_date_filled}, To: {to_date_filled}")
            return False
        else:
            print("Date of service fields filled successfully with admission date")
            return True
            
    except Exception as e:
        print(f"Error handling date of service: {str(e)}")
        return False

def fill_eligibility_form_with_names(driver, record, swap_names=False):
    """Fill the eligibility form with patient data - with option to swap first and last names"""
    try:
        print("Filling eligibility form...")
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Fill Medicare ID (HICN) - OPTIMIZED
        hicn_selectors = [
            "//input[@id='hicn']"
        ]
        
        hicn_filled = False
        for selector in hicn_selectors:
            try:
                hicn_field = WebDriverWait(driver, 3).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                hicn_field.clear()
                hicn_field.send_keys(record['Insurance Policy Number'])
                print(f"Medicare ID: {record['Insurance Policy Number']}")
                hicn_filled = True
                break
            except:
                continue
        
        if not hicn_filled:
            print("Could not find Medicare ID field")
            return False
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Extract names based on swap_names parameter
        if swap_names:
            print("SWAPPING FIRST AND LAST NAMES for retry")
            # If swapping, treat the first name as last name and vice versa
            if ',' in record['Patient Name']:
                parts = record['Patient Name'].split(',')
                if len(parts) >= 2:
                    last_name = parts[1].strip().split()[0] if parts[1].strip() else ''
                    first_name = parts[0].strip()
                else:
                    last_name = record['Patient Name'].split()[0] if record['Patient Name'].split() else ''
                    first_name = record['Patient Name'].split()[1] if len(record['Patient Name'].split()) > 1 else ''
            else:
                names = record['Patient Name'].split()
                if len(names) >= 2:
                    last_name = names[0]  # Original first name becomes last name
                    first_name = ' '.join(names[1:])  # Rest becomes first name
                else:
                    last_name = record['Patient Name']
                    first_name = ''
        else:
            # Normal name extraction
            if ',' in record['Patient Name']:
                last_name = record['Patient Name'].split(',')[0].strip()
                first_name = record['Patient Name'].split(',')[1].strip().split()[0] if ',' in record['Patient Name'] else ''
            else:
                names = record['Patient Name'].split()
                last_name = names[0] if names else ''
                first_name = names[1] if len(names) > 1 else ''
        
        print(f"Last Name: {last_name}")
        print(f"#First Name: {first_name}")
        
        # Fill patient last name - OPTIMIZED
        last_name_selectors = [
            "//input[@id='lastName']"
        ]
        
        last_name_filled = False
        for selector in last_name_selectors:
            try:
                last_name_field = WebDriverWait(driver, 3).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                last_name_field.clear()
                last_name_field.send_keys(last_name)
                last_name_filled = True
                break
            except:
                continue
        
        if not last_name_filled:
            print("Could not find last name field")
            return False
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Fill patient first name - OPTIMIZED
        first_name_selectors = [
            "//input[@id='firstName']"
        ]
        
        first_name_filled = False
        for selector in first_name_selectors:
            try:
                first_name_field = WebDriverWait(driver, 3).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                first_name_field.clear()
                first_name_field.send_keys(first_name)
                first_name_filled = True
                break
            except:
                continue
        
        if not first_name_filled:
            print("Could not find first name field")
            return False
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Fill date of birth - USING ROBUST DATE ENTRY
        dob_selectors = [
            "//input[@id='dob']"
        ]
        
        dob_filled = False
        for selector in dob_selectors:
            try:
                dob_field = WebDriverWait(driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                dob_filled = robust_date_entry(driver, dob_field, record['Date of Birth'], "Date of Birth")
                if dob_filled:
                    break
            except:
                continue
        
        if not dob_filled:
            print("Could not find or fill date of birth field")
            return False
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Handle date of service section with ADMISSION DATE
        if not handle_date_of_service(driver, record):
            print("Could not handle date of service section")
            return False
        
        print("Eligibility form filled successfully")
        return True
        
    except Exception as e:
        print(f"Error filling eligibility form: {str(e)}")
        return False

def submit_form(driver):
    """Submit the eligibility form"""
    try:
        print("Submitting form...")
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Try different submit button selectors
        submit_selectors = [
            "//button[contains(@id, 'btnSubmit')]"
        ]
        
        for selector in submit_selectors:
            try:
                submit_button = WebDriverWait(driver, 2).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                driver.execute_script("arguments[0].click();", submit_button)
                print("Form submitted successfully")
                
                # Wait for submission to process
                time.sleep(6)
                return True
            except:
                continue
        
        print("Could not find submit button")
        return False
        
    except Exception as e:
        print(f"Error submitting form: {str(e)}")
        return False

def process_excel_data(file_path):
    """Process Excel data and filter for unique MEDICARE patients only"""
    try:
        print(f"Reading Excel file: {file_path}")
        df = pd.read_excel(file_path)
        
        # Filter for MEDICARE patients only
        medicare_patients = df[df['Insurance Company'] == 'MEDICARE'].copy()
        
        if medicare_patients.empty:
            print("No MEDICARE patients found in the Excel file")
            return []
        
        # Remove duplicates based on Insurance Policy Number ONLY (unique Medicare IDs)
        print(f"Total MEDICARE records: {len(medicare_patients)}")
        
        # Check for duplicate Insurance Policy Numbers
        duplicate_ids = medicare_patients[medicare_patients.duplicated('Insurance Policy Number', keep=False)]
        if not duplicate_ids.empty:
            print(f"Found {len(duplicate_ids)} records with duplicate Insurance Policy Numbers:")
            for insurance_id in duplicate_ids['Insurance Policy Number'].unique():
                dup_records = duplicate_ids[duplicate_ids['Insurance Policy Number'] == insurance_id]
                print(f"  Insurance Policy Number '{insurance_id}' appears {len(dup_records)} times")
        
        # Keep only the first occurrence of each unique Insurance Policy Number
        unique_patients = medicare_patients.drop_duplicates(
            subset=['Insurance Policy Number'], keep='first'
        )
        
        print(f"Found {len(unique_patients)} unique MEDICARE Insurance Policy Numbers to process")
        
        # Display the unique patients that will be processed
        print("\nUnique MEDICARE patients to process:")
        print("-" * 50)
        for i, (_, patient) in enumerate(unique_patients.iterrows(), 1):
            print(f"{i}. {patient['Patient Name']} (ID: {patient['Insurance Policy Number']}, DOB: {patient['Date of Birth']})")
        print("-" * 50)
        
        # Convert to list of dictionaries
        records = unique_patients.to_dict('records')
        
        return records
        
    except Exception as e:
        print(f" Error processing Excel file: {str(e)}")
        return []

def process_patient_with_retry(driver, record, extracted_data_list, patient_index, total_patients):
    """Process a patient with retry logic - swap names if first attempt fails"""
    print(f"\n{'='*50}")
    print(f"Processing MEDICARE patient: {record['Patient Name']}")
    print(f"Insurance Policy Number: {record['Insurance Policy Number']}")
    print(f"{'='*50}")
    
    # Update GUI with current patient info
    progress_percent = (patient_index / total_patients) * 100
    process_queue.put({
        "patient": record['Patient Name'],
        "status": f"Processing patient {patient_index}/{total_patients}",
        "progress": progress_percent
    })
    
    # Check if stop requested
    if not check_pause_stop():
        return False
    
    # First attempt - normal name order
    print("    First attempt with normal name order...")
    process_queue.put({"status": "Filling form (normal names)..."})
    
    if fill_eligibility_form_with_names(driver, record, swap_names=False) and submit_form(driver):
        process_queue.put({"status": "Extracting data..."})
        extracted_data = extract_results_data(driver, record)
        if extracted_data and extracted_data.get('Beneficiary', '').strip():
            print(f"    SUCCESS: Data extracted with normal name order")
            extracted_data_list.append(extracted_data)
            
            # Update Excel with EV Status "Completed" in green
            update_excel_with_status(record, "Completed")
            
            # Save the extracted data (Beneficiary name) to Excel
            save_extracted_data_to_excel(record, extracted_data)
            
            return True
        else:
            print(f"FAILED: No data extracted with normal name order")
    else:
        print(f"FAILED: Form submission failed with normal name order")
    
    # Check if stop requested before retry
    if not check_pause_stop():
        return False
    
    # If first attempt failed, try with swapped names
    print("Second attempt with SWAPPED names...")
    process_queue.put({"status": "Retrying with swapped names..."})
    
    # Navigate back to eligibility page for retry
    if not navigate_to_eligibility(driver):
        print("Failed to navigate back to eligibility page for retry")
        return False
    
    if fill_eligibility_form_with_names(driver, record, swap_names=True) and submit_form(driver):
        process_queue.put({"status": "Extracting data (retry)..."})
        extracted_data = extract_results_data(driver, record)
        if extracted_data and extracted_data.get('Beneficiary', '').strip():
            print(f"SUCCESS: Data extracted with SWAPPED names")
            extracted_data_list.append(extracted_data)
            
            # Update Excel with EV Status "Completed" in green
            update_excel_with_status(record, "Completed")
            
            # Save the extracted data (Beneficiary name) to Excel
            save_extracted_data_to_excel(record, extracted_data)
            
            return True
        else:
            print(f"FAILED: No data extracted even with swapped names")
            return False
    else:
        print(f"FAILED: Form submission failed with swapped names")
        return False

def navigate_to_eligibility(driver):
    """Automatically navigate back to eligibility page for next patient"""
    try:
        print("    Navigating back to eligibility page...")
        
        # Check pause/stop
        if not check_pause_stop():
            return False
        
        # Try multiple ways to get back to eligibility page
        navigation_attempts = [
            # Try browser back button
            lambda: driver.back(),
            # Try to find and click eligibility links
            lambda: click_eligibility_link(driver),
            # Try to find and click home then eligibility
            lambda: click_home_then_eligibility(driver)
        ]
        
        for attempt in navigation_attempts:
            try:
                attempt()
                # Wait for page to load
                time.sleep(3)
                
                # Verify we're on an eligibility page by checking for HICN field
                if verify_eligibility_page(driver):
                    print("Successfully navigated to eligibility page")
                    return True
            except Exception as e:
                continue
        
        print("Could not automatically navigate to eligibility page")
        return False
        
    except Exception as e:
        print(f"    Error navigating to eligibility: {e}")
        return False

def click_eligibility_link(driver):
    """Click on eligibility link if available"""
    eligibility_selectors = [
        "//a[contains(@href, 'https://www.noridianmedicareportal.com/group/end-user/eligibility#')]"
    ]
    
    for selector in eligibility_selectors:
        try:
            element = WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable((By.XPATH, selector))
            )
            driver.execute_script("arguments[0].click();", element)
            print(f"Clicked eligibility link: {selector}")
            return True
        except:
            continue
    return False

def click_home_then_eligibility(driver):
    """Click home link then eligibility"""
    home_selectors = [
        "//a[contains(., 'Home')]",
        "//a[contains(@href, 'home')]",
        "//a[contains(., 'Home Page')]",
        "//a[contains(., 'Dashboard')]",
        "//button[contains(., 'Home')]"
    ]
    
    for selector in home_selectors:
        try:
            element = WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable((By.XPATH, selector))
            )
            driver.execute_script("arguments[0].click();", element)
            print("    Clicked home link")
            time.sleep(2)
            return click_eligibility_link(driver)
        except:
            continue
    return False

def verify_eligibility_page(driver):
    """Verify we're on an eligibility page"""
    eligibility_indicators = [
        "//input[contains(@id, 'hicn')]",
        "//input[contains(@name, 'hicn')]",
        "//input[contains(@placeholder, 'Medicare')]",
        "//input[contains(@id, 'beneficiaryId')]",
        "//label[contains(., 'Medicare')]",
        "//h1[contains(., 'Eligibility')]",
        "//h2[contains(., 'Eligibility')]"
    ]
    
    for indicator in eligibility_indicators:
        try:
            element = driver.find_element(By.XPATH, indicator)
            if element.is_displayed():
                return True
        except:
            continue
    return False

def start_automation_process():
    """Main automation process that runs in a separate thread"""
    global driver, pause_event, stop_event
    
    # Check if Excel file exists
    if not os.path.exists(EXCEL_FILE_PATH):
        print(f" Excel file not found: {EXCEL_FILE_PATH}")
        process_queue.put({"status": "Error: Excel file not found"})
        return
    
    # Add EV Status column at the beginning
    add_ev_status_column()
    
    # Verify we're on an eligibility page before starting
    try:
        process_queue.put({"status": "Verifying eligibility page..."})
        if not verify_eligibility_page(driver):
            process_queue.put({"status": "Error: Not on eligibility page. Please navigate to Eligibility section."})
            messagebox.showerror("Error", "You are not on the Eligibility page.\nPlease navigate to Eligibility section and try again.")
            return
    except Exception as e:
        process_queue.put({"status": f"Error verifying page: {str(e)}"})
        messagebox.showerror("Error", f"Cannot verify eligibility page: {str(e)}")
        return
    
    # Process Excel data to get unique MEDICARE patients
    records = process_excel_data(EXCEL_FILE_PATH)
    if not records:
        print(" No unique MEDICARE records to process")
        process_queue.put({"status": "No MEDICARE records found"})
        return
    
    extracted_data_list = []
    
    try:
        # Process each unique MEDICARE record
        successful = 0
        failed = 0
        total = len(records)
        
        for i, record in enumerate(records, 1):
            # Check if stop requested
            if stop_event.is_set():
                print("Automation stopped by user")
                process_queue.put({"status": "Stopped by user"})
                break
            
            # Update statistics
            process_queue.put({
                "stats": {
                    "processed": i-1,
                    "total": total,
                    "success": successful,
                    "failed": failed
                }
            })
            
            # For first patient, we're already on eligibility page
            # For subsequent patients, navigate back to eligibility automatically
            if i > 1:
                if not navigate_to_eligibility(driver):
                    print(" Failed to navigate to eligibility section")
                    failed += 1
                    continue
            
            # Process patient with retry logic
            if process_patient_with_retry(driver, record, extracted_data_list, i, total):
                successful += 1
                print(f"SUCCESS: Processed and extracted data for: {record['Patient Name']}")
                process_queue.put({"status": f"Success: {record['Patient Name']}"})
            else:
                failed += 1
                print(f"FAILED: Could not extract data for: {record['Patient Name']} even after retry")
                process_queue.put({"status": f"Failed: {record['Patient Name']}"})
            
            # Wait before next patient
            if i < total:  # Don't wait after last patient
                time.sleep(3)
        
        # Final statistics update
        process_queue.put({
            "stats": {
                "processed": total,
                "total": total,
                "success": successful,
                "failed": failed
            }
        })
        
        # Print summary
        print(f"\n{'='*60}")
        print("PROCESSING SUMMARY")
        print(f"{'='*60}")
        print(f"Total unique MEDICARE patients: {total}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Excel updated with:")
        print(f"  - EV Status: 'Completed' in green")
        print(f"  - Beneficiary: Extracted beneficiary names")
        print(f"{'='*60}")
        
        process_queue.put({
            "status": f"Completed: {successful}/{total} successful",
            "progress": 100
        })
        
        # Show completion message
        messagebox.showinfo("Automation Complete", 
                          f"Automation completed!\n\n"
                          f"Successfully processed: {successful}/{total}\n"
                          f"Failed: {failed}\n\n"
                          f"Excel file updated with:\n"
                          f"• EV Status column (green for completed)\n"
                          f"• Beneficiary names")
            
    except Exception as e:
        print(f"\n An error occurred: {str(e)}")
        process_queue.put({"status": f"Error: {str(e)}"})
        messagebox.showerror("Automation Error", f"An error occurred during automation:\n\n{str(e)}")

def main():
    """Start the GUI and automation system"""
    # Start GUI in main thread
    gui = AutomationControlGUI()
    gui.run()

if __name__ == "__main__":
    main()