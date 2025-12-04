import React, { useState, useEffect } from "react";
import * as XLSX from "xlsx";
import { 
  FaStethoscope, 
  FaSync, 
  FaCheckCircle, 
  FaBroom, 
  FaFolderOpen, 
  FaFileInvoiceDollar,
  FaUpload,
  FaShieldAlt,
  FaFileExcel,
  FaDollarSign
} from "react-icons/fa";
import "./App.css";

function App() {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState([]);
  const [error, setError] = useState(null);
  const [serverExcelPath, setServerExcelPath] = useState("");
  const [eligibilityStatus, setEligibilityStatus] = useState(null);
  const [runningEligibility, setRunningEligibility] = useState(false);
  const [cleaningFile, setCleaningFile] = useState(false);
  const [cleaningResult, setCleaningResult] = useState(null);
  const [runningBilling, setRunningBilling] = useState(false);
  const [billingStatus, setBillingStatus] = useState(null);
  
  // New state for independent file selection
  const [eligibilityExcelFile, setEligibilityExcelFile] = useState(null);
  const [cleaningExcelFile, setCleaningExcelFile] = useState(null);
  const [billingExcelFile, setBillingExcelFile] = useState(null);

  const handleFileChange = (e) => setFiles(Array.from(e.target.files));

  // Medical Analysis Functions
  const handleSubmit = async () => {
    if (!files.length) return alert("Please select at least one PDF file!");
    setLoading(true);
    setError(null);
    setResults([]);
    setServerExcelPath("");
    setEligibilityStatus(null);

    const formData = new FormData();
    files.forEach((file) => formData.append("medicalFiles", file));

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/analyze-medical-bill",
        { method: "POST", body: formData }
      );
      if (!response.ok) throw new Error(`Server error: ${response.status}`);
      const data = await response.json();
      setResults(data.results || []);

      if (data.results && data.results.length > 0 && data.results[0].excel_file_path) {
        if (!data.results[0].excel_file_path.startsWith("Error")) {
          setServerExcelPath(data.results[0].excel_file_path);
        }
      }

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // File Selection Functions
  const handleEligibilityFileSelect = (event) => {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.name.endsWith('.xlsx')) {
      alert("Please select an Excel file (.xlsx)");
      return;
    }

    setEligibilityExcelFile(file);
    setEligibilityStatus(null);
  };

  const handleCleaningFileSelect = (event) => {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.name.endsWith('.xlsx')) {
      alert("Please select an Excel file (.xlsx)");
      return;
    }

    setCleaningExcelFile(file);
    setCleaningResult(null);
  };

  const handleBillingFileSelect = (event) => {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.name.endsWith('.xlsx')) {
      alert("Please select an Excel file (.xlsx)");
      return;
    }

    setBillingExcelFile(file);
    setBillingStatus(null);
  };

  // Independent Eligibility Functions
  const handleRunIndependentEligibilityCheck = async () => {
    if (!eligibilityExcelFile) {
      alert("Please select an Excel file first!");
      return;
    }

    setRunningEligibility(true);
    setEligibilityStatus(null);

    try {
      // Upload the Excel file directly for eligibility check (NO CLEANING)
      const formData = new FormData();
      formData.append("file", eligibilityExcelFile);

      // Call the new endpoint that accepts file uploads directly
      const eligibilityResponse = await fetch('http://127.0.0.1:8000/api/run-eligibility-check-file', {
        method: 'POST',
        body: formData
      });

      const data = await eligibilityResponse.json();
      setEligibilityStatus(data.eligibility_check);

      if (data.eligibility_check.success) {
        alert("✅ Eligibility verification completed successfully!");
      } else {
        alert(`❌ Eligibility verification failed: ${data.eligibility_check.error}`);
      }

    } catch (error) {
      alert(`❌ Error running eligibility check: ${error.message}`);
      setEligibilityStatus({
        success: false,
        error: error.message
      });
    } finally {
      setRunningEligibility(false);
    }
  };

  // Independent Cleaning Functions
  const handleRunIndependentCleaning = async () => {
    if (!cleaningExcelFile) {
      alert("Please select an Excel file first!");
      return;
    }

    setCleaningFile(true);
    setCleaningResult(null);

    const formData = new FormData();
    formData.append("file", cleaningExcelFile);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/clean-excel-file', {
        method: 'POST',
        body: formData
      });

      const result = await response.json();
      setCleaningResult(result);

      if (result.success) {
        alert(`✅ Excel file cleaned successfully!\nProcessed ${result.records_processed} records.\n\n📁 Saved as: ${result.cleaned_filename}\n📍 Location: ${result.save_location}`);
      } else {
        alert(`❌ Error cleaning file: ${result.error}`);
      }
    } catch (error) {
      alert(`❌ Error: ${error.message}`);
    } finally {
      setCleaningFile(false);
    }
  };

  // Independent Billing Functions
  const handleRunIndependentBilling = async () => {
    if (!billingExcelFile) {
      alert("Please select an Excel file first!");
      return;
    }

    setRunningBilling(true);
    setBillingStatus(null);

    try {
      const formData = new FormData();
      formData.append("file", billingExcelFile);

      const response = await fetch('http://127.0.0.1:8000/api/run-billing-process-file', {
        method: 'POST',
        body: formData
      });

      const data = await response.json();
      setBillingStatus(data.billing_process);

      if (data.billing_process.success) {
        alert("✅ Billing process completed successfully!");
      } else {
        alert(`❌ Billing process failed: ${data.billing_process.error}`);
      }

    } catch (error) {
      alert(`❌ Error running billing process: ${error.message}`);
    } finally {
      setRunningBilling(false);
    }
  };

  // Quick Functions (using server file)
  const handleQuickEligibilityCheck = async () => {
    setRunningEligibility(true);
    setEligibilityStatus(null);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/run-eligibility-check', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          excel_file_path: "C:/Users/dev/Desktop/EligibilityVerification/Input_Details.xlsx"
        })
      });

      const data = await response.json();
      setEligibilityStatus(data.eligibility_check);

      if (data.eligibility_check.success) {
        alert("✅ Eligibility verification completed successfully!");
      } else {
        alert(`❌ Eligibility verification failed: ${data.eligibility_check.error}`);
      }

    } catch (error) {
      alert(`❌ Error running eligibility check: ${error.message}`);
    } finally {
      setRunningEligibility(false);
    }
  };

  // FIXED: Quick Cleaning Function - works like Quick EV
  const handleQuickCleaning = async () => {
    setCleaningFile(true);
    setCleaningResult(null);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/quick-clean-excel-file', {
        method: 'POST'
        // No body needed - it uses the fixed server path like Quick EV
      });

      const result = await response.json();
      setCleaningResult(result);

      if (result.success) {
        alert(`✅ Quick cleaning completed successfully!\nProcessed ${result.records_processed} records.\n\n📁 File: ${result.cleaned_filename}\n📍 Location: ${result.save_location}`);
      } else {
        alert(`❌ Quick cleaning failed: ${result.error}`);
      }
    } catch (error) {
      alert(`❌ Error during quick cleaning: ${error.message}`);
    } finally {
      setCleaningFile(false);
    }
  };

  const handleQuickBilling = async () => {
    setRunningBilling(true);
    setBillingStatus(null);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/run-billing-process', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          excel_file_path: "C:/Users/dev/Desktop/EligibilityVerification/Input_Details.xlsx"
        })
      });

      const data = await response.json();
      setBillingStatus(data.billing_process);

      if (data.billing_process.success) {
        alert("✅ Billing process completed successfully!");
      } else {
        alert(`❌ Billing process failed: ${data.billing_process.error}`);
      }

    } catch (error) {
      alert(`❌ Error running billing process: ${error.message}`);
    } finally {
      setRunningBilling(false);
    }
  };

  const handleDownloadExcel = async (runEligibilityCheck = false) => {
    if (!results.length) return alert("No data to export!");

    if (runEligibilityCheck) {
      setRunningEligibility(true);
      setEligibilityStatus(null);
    }

    try {
      const response = await fetch('http://127.0.0.1:8000/api/generate-excel', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          results: results,
          run_eligibility_check: runEligibilityCheck
        })
      });

      const data = await response.json();

      if (data.success) {
        setServerExcelPath(data.file_path);

        if (runEligibilityCheck && data.eligibility_check) {
          setEligibilityStatus(data.eligibility_check);
          if (data.eligibility_check.success) {
            alert(`✅ Excel file saved and eligibility verification completed!\nFile: ${data.file_path}`);
          } else {
            alert(`⚠️ Excel file saved but eligibility check had issues:\n${data.eligibility_check.error}`);
          }
        } else {
          alert(`✅ Excel file saved to:\n${data.file_path}`);
        }

        downloadClientSideExcel();
      } else {
        alert(`❌ Error: ${data.error}`);
      }
    } catch (error) {
      alert(`❌ Server error: ${error.message}`);
      downloadClientSideExcel();
    } finally {
      setRunningEligibility(false);
    }
  };

  // Helper Functions
  const downloadClientSideExcel = () => {
    const combinedData = [];

    results.forEach((item) => {
      // Calculate CPT count for this patient
      const cptCount = item.cptCodes ? item.cptCodes.length : 0;
      
      // Get total amount from the result
      const totalAmount = item.totalAmount || "$0";
      
      if (item.panelsOrdered && item.panelsOrdered.length > 0) {
        item.panelsOrdered.forEach((panel, panelIndex) => {
          combinedData.push({
            "File Name": item.filename || "",
            "File Type": item.fileType || "",
            "Patient Name": item.patientName || "",
            "Doctor Name": item.doctorName || "",
            "NPI Number": item.npiNumber || "N/A",
            "Patient Address": item.patientAddress || "N/A",
            "Referral Doctor Info": item.referralDoctorInfo || "N/A",
            "Date of Birth": item.dateOfBirth || "",
            "Admission Date": item.admissionDate || "",
            "Sex": item.sex || "",
            "Insurance ID": item.insuranceId || "",
            "Insurance Policy Number": item.insurancePolicyNumber || "",
            "Insurance Company": item.insuranceCompany || "",
            "Chart Number": item.chartNumber || "",
            "Diagnosis Codes": Array.isArray(item.diagnosisCodes)
              ? item.diagnosisCodes.join(", ")
              : item.diagnosisCodes || "",
            "Patient CPT Codes": Array.isArray(item.cptCodes)
              ? item.cptCodes.join(", ")
              : item.cptCodes || "",
            "CPT Count": cptCount, // NEW: CPT Count column
            "Total Amount": totalAmount, // NEW: Total Amount column
            "Panel Number": panelIndex + 1,
            "Panel Name": panel.panelName || "",
            "Run Information": panel.runInformation || "",
            "Panel CPT Code": panel.cptCode || "",
            "Status": panel.status || "Unknown",
            "Page Numbers": item.pageNumbers ? item.pageNumbers.join(", ") : "N/A", // NEW: Page Numbers
            "Patient Index": item.patient_index || 1,
          });
        });
      } else {
        combinedData.push({
          "File Name": item.filename || "",
          "File Type": item.fileType || "",
          "Patient Name": item.patientName || "",
          "Doctor Name": item.doctorName || "",
          "NPI Number": item.npiNumber || "N/A",
          "Patient Address": item.patientAddress || "N/A",
          "Referral Doctor Info": item.referralDoctorInfo || "N/A",
          "Date of Birth": item.dateOfBirth || "",
          "Admission Date": item.admissionDate || "",
          "Sex": item.sex || "",
          "Insurance ID": item.insuranceId || "",
          "Insurance Policy Number": item.insurancePolicyNumber || "",
          "Insurance Company": item.insuranceCompany || "",
          "Chart Number": item.chartNumber || "",
          "Diagnosis Codes": Array.isArray(item.diagnosisCodes)
            ? item.diagnosisCodes.join(", ")
            : item.diagnosisCodes || "",
          "Patient CPT Codes": Array.isArray(item.cptCodes)
            ? item.cptCodes.join(", ")
            : item.cptCodes || "",
          "CPT Count": cptCount, // NEW: CPT Count column
          "Total Amount": totalAmount, // NEW: Total Amount column
          "Panel Number": "No panels",
          "Panel Name": "",
          "Run Information": "",
          "Panel CPT Code": "",
          "Status": "",
          "Page Numbers": item.pageNumbers ? item.pageNumbers.join(", ") : "N/A", // NEW: Page Numbers
          "Patient Index": item.patient_index || 1,
        });
      }
    });

    const workbook = XLSX.utils.book_new();
    const worksheet = XLSX.utils.json_to_sheet(combinedData);
    XLSX.utils.book_append_sheet(workbook, worksheet, "Medical Data");

    const adjustColumnWidths = (data) => {
      return data.reduce((widths, row) => {
        Object.keys(row).forEach((key) => {
          const value = row[key] || "";
          const length = value.toString().length;
          if (!widths[key] || length > widths[key]) widths[key] = length;
        });
        return widths;
      }, {});
    };

    worksheet["!cols"] = Object.keys(adjustColumnWidths(combinedData)).map(
      (key) => ({
        wch: Math.min(Math.max(adjustColumnWidths(combinedData)[key] + 2, 10), 50),
      })
    );

    const filename = `Input_Details.xlsx`;
    XLSX.writeFile(workbook, filename);
  };

  const handleClearResults = () => {
    setResults([]);
    setFiles([]);
    setError(null);
    setServerExcelPath("");
    setEligibilityStatus(null);
    setCleaningResult(null);
    setBillingStatus(null);
    setEligibilityExcelFile(null);
    setCleaningExcelFile(null);
    setBillingExcelFile(null);
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case "completed":
        return "#28a745";
      case "pending":
        return "#ffc107";
      case "unknown":
      default:
        return "#6c757d";
    }
  };

  const getAmountColor = (amount) => {
    if (!amount || amount === "$0") return "#6c757d";
    const numericAmount = parseFloat(amount.replace('$', '').replace(',', ''));
    if (numericAmount > 500) return "#dc3545"; // Red for high amounts
    if (numericAmount > 200) return "#ffc107"; // Yellow for medium amounts
    return "#28a745"; // Green for low amounts
  };

  return (
    <div className="app">
      <div className="header">
        <h1>
          <FaStethoscope className="stethoscope-icon" /> AI Medical Analyzer
        </h1>
        <p className="subtitle">
          Analyze and extract data from medical bills seamlessly
        </p>
      </div>

      {/* Grid Layout for Sections */}
      <div className="sections-grid">
        
        {/* Medical Analysis Section */}
        <div className="section-card">
          <div className="section-header">
            <FaUpload className="section-icon" />
            <h3>Medical Analysis</h3>
          </div>
          <div className="section-content">
            <p>Upload and analyze PDF medical bills to extract patient data and generate structured Excel files.</p>
            
            <div className="dropzone">
              <input type="file" accept="application/pdf" multiple onChange={handleFileChange} />
              <button
                className="upload-btn"
                onClick={handleSubmit}
                disabled={loading || !files.length}
              >
                {loading ? "⏳ Analyzing..." : "📤 Upload & Analyze"}
              </button>
              {files.length > 0 && <div className="placeholder">{files.length} file(s) selected</div>}
            </div>

            {results.length > 0 && (
              <div className="section-actions">
                <button
                  onClick={() => handleDownloadExcel(false)}
                  disabled={runningEligibility}
                >
                  💾 Save Excel to Server
                </button>

                <button
                  onClick={() => handleDownloadExcel(true)}
                  disabled={runningEligibility}
                  className="eligibility-btn"
                >
                  {runningEligibility ? "⏳ Processing..." : "🔍 Save + Run EV"}
                </button>

                <button onClick={downloadClientSideExcel}>
                  📥 Download to Computer
                </button>

                <button onClick={handleClearResults} className="clear-btn">
                  🗑️ Clear Results
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Eligibility Verification Section */}
        <div className="section-card">
          <div className="section-header">
            <FaShieldAlt className="section-icon" />
            <h3>Eligibility Verification</h3>
          </div>
          <div className="section-content">
            <p>Run eligibility verification on any Excel file. Upload a file or use the existing server file.</p>
            
            <div className="eligibility-actions">
              {/* Option 1: Upload and run on any Excel file */}
              <div className="file-upload-group">
                <input
                  type="file"
                  id="eligibility-file-input"
                  accept=".xlsx"
                  onChange={handleEligibilityFileSelect}
                  style={{ display: 'none' }}
                />
                <button
                  onClick={() => document.getElementById('eligibility-file-input').click()}
                  className="file-select-btn"
                >
                  <FaFileExcel style={{ marginRight: '8px' }} />
                  {eligibilityExcelFile ? `📄 ${eligibilityExcelFile.name}` : "📁 Select Excel File"}
                </button>
                
                {eligibilityExcelFile && (
                  <button
                    onClick={handleRunIndependentEligibilityCheck}
                    disabled={runningEligibility}
                    className="eligibility-btn"
                  >
                    {runningEligibility ? "⏳ Checking..." : "🔍 Run EV on Selected File"}
                  </button>
                )}
              </div>

              {/* Option 2: Quick check on server file */}
              <div className="quick-check-group">
                <p className="quick-check-label">Or run on existing server file:</p>
                <button
                  onClick={handleQuickEligibilityCheck}
                  disabled={runningEligibility}
                  className="quick-eligibility-btn"
                >
                  {runningEligibility ? "⏳ Checking..." : "⚡ Quick EV Check"}
                </button>
              </div>
            </div>

            {eligibilityStatus && (
              <div className={`status-result ${eligibilityStatus.success ? 'success' : 'error'}`}>
                <h4>
                  <FaSync /> Eligibility Status
                  {eligibilityStatus.success && <FaCheckCircle style={{ color: '#28a745', marginLeft: '10px' }} />}
                </h4>
                <p><strong>Status:</strong> {eligibilityStatus.success ? 'Success' : 'Failed'}</p>
                <p><strong>Message:</strong> {eligibilityStatus.message || eligibilityStatus.error}</p>
                {eligibilityStatus.output && (
                  <details>
                    <summary>View Output Details</summary>
                    <pre>{eligibilityStatus.output}</pre>
                  </details>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Clean Excel Files Section */}
        <div className="section-card">
          <div className="section-header">
            <FaBroom className="section-icon" />
            <h3>Clean Excel Files</h3>
          </div>
          <div className="section-content">
            <p>Clean messy Excel files and save as <strong>Input_Details.xlsx</strong> in the server location.</p>

            <div className="cleaning-actions">
              {/* Option 1: Upload and clean any Excel file */}
              <div className="file-upload-group">
                <input
                  type="file"
                  id="cleaning-file-input"
                  accept=".xlsx"
                  onChange={handleCleaningFileSelect}
                  style={{ display: 'none' }}
                />
                <button
                  onClick={() => document.getElementById('cleaning-file-input').click()}
                  className="file-select-btn"
                >
                  <FaFileExcel style={{ marginRight: '8px' }} />
                  {cleaningExcelFile ? `📄 ${cleaningExcelFile.name}` : "📁 Select Excel File"}
                </button>
                
                {cleaningExcelFile && (
                  <button
                    onClick={handleRunIndependentCleaning}
                    disabled={cleaningFile}
                    className="cleaning-btn"
                  >
                    {cleaningFile ? "⏳ Cleaning..." : "🧹 Clean Selected File"}
                  </button>
                )}
              </div>

              {/* FIXED: Option 2: Quick cleaning on server file */}
              <div className="quick-check-group">
                <p className="quick-check-label">Or run on existing server file:</p>
                <button
                  onClick={handleQuickCleaning}
                  disabled={cleaningFile}
                  className="quick-cleaning-btn"
                >
                  {cleaningFile ? "⏳ Cleaning..." : "⚡ Quick Cleaning"}
                </button>
              </div>
            </div>

            {cleaningResult && (
              <div className={`status-result ${cleaningResult.success ? 'success' : 'error'}`}>
                <h4>
                  <FaBroom /> Cleaning Status
                  {cleaningResult.success && <FaCheckCircle style={{ color: '#28a745', marginLeft: '10px' }} />}
                </h4>
                <p><strong>Status:</strong> {cleaningResult.success ? 'Success' : 'Failed'}</p>
                <p><strong>Message:</strong> {cleaningResult.message || cleaningResult.error}</p>
                {cleaningResult.records_processed !== undefined && (
                  <p><strong>Records Processed:</strong> {cleaningResult.records_processed}</p>
                )}
                {cleaningResult.cleaned_filename && (
                  <p><strong>Saved as:</strong> {cleaningResult.cleaned_filename}</p>
                )}
                {cleaningResult.save_location && (
                  <p><strong>Location:</strong> {cleaningResult.save_location}</p>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Billing Process Section */}
        <div className="section-card">
          <div className="section-header">
            <FaFileInvoiceDollar className="section-icon" />
            <h3>Billing Process</h3>
          </div>
          <div className="section-content">
            <p>Run billing process on any Excel file. Upload a file or use the existing server file.</p>

            <div className="billing-actions">
              {/* Option 1: Upload and run on any Excel file */}
              <div className="file-upload-group">
                <input
                  type="file"
                  id="billing-file-input"
                  accept=".xlsx"
                  onChange={handleBillingFileSelect}
                  style={{ display: 'none' }}
                />
                <button
                  onClick={() => document.getElementById('billing-file-input').click()}
                  className="file-select-btn"
                >
                  <FaFileExcel style={{ marginRight: '8px' }} />
                  {billingExcelFile ? `📄 ${billingExcelFile.name}` : "📁 Select Excel File"}
                </button>
                
                {billingExcelFile && (
                  <button
                    onClick={handleRunIndependentBilling}
                    disabled={runningBilling}
                    className="billing-btn"
                  >
                    {runningBilling ? "⏳ Processing..." : "💰 Run Billing on Selected File"}
                  </button>
                )}
              </div>

              {/* Option 2: Quick billing on server file */}
              <div className="quick-check-group">
                <p className="quick-check-label">Or run on existing server file:</p>
                <button
                  onClick={handleQuickBilling}
                  disabled={runningBilling}
                  className="quick-billing-btn"
                >
                  {runningBilling ? "⏳ Processing..." : "⚡ Quick Billing"}
                </button>
              </div>
            </div>

            {billingStatus && (
              <div className={`status-result ${billingStatus.success ? 'success' : 'error'}`}>
                <h4>Billing Process Result</h4>
                <p><strong>Status:</strong> {billingStatus.success ? 'Success' : 'Failed'}</p>
                <p><strong>Message:</strong> {billingStatus.message || billingStatus.error}</p>
                {billingStatus.output && (
                  <details>
                    <summary>View Output Details</summary>
                    <pre>{billingStatus.output}</pre>
                  </details>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Error Display */}
      {error && <div className="error-box">❌ {error}</div>}

      {/* Results Display */}
      {results.map((item, idx) => (
        <div key={idx} className="result-card">
          <h3>
            📁 Patient {idx + 1}: {item.patientName || "Unnamed"}
            {item.patient_index && item.patient_index > 1 && (
              <span className="patient-index">(Index {item.patient_index})</span>
            )}
          </h3>

          <div className="grid">
            <div>👤 Patient: {item.patientName || "N/A"}</div>
            <div>👨‍⚕️ Doctor: {item.doctorName || "N/A"}</div>
            <div>🧾 NPI: {item.npiNumber || "N/A"}</div>
            <div>🏠 Address: {item.patientAddress || "N/A"}</div>
            <div>⚧️ Sex: {item.sex || "N/A"}</div>
            <div>🏥 Insurance ID: {item.insuranceId || "N/A"}</div>
            <div>🔑 Insurance Policy: {item.insurancePolicyNumber || "N/A"}</div>
            <div>🏢 Insurance Company: {item.insuranceCompany || "N/A"}</div>
            <div>📄 File Type: {item.fileType || "N/A"}</div>
            <div>🩺 Chart #: {item.chartNumber || "N/A"}</div>
            <div>🔬 Panels: {item.panelsOrdered ? item.panelsOrdered.length : 0}</div>
            <div>📊 CPT Count: {item.cptCodes ? item.cptCodes.length : 0}</div>
            <div style={{ color: getAmountColor(item.totalAmount), fontWeight: "bold" }}>
              💰 Total Amount: {item.totalAmount || "$0"}
            </div>
            <div>📑 Page Numbers: {item.pageNumbers ? item.pageNumbers.join(", ") : "N/A"}</div>
            <div>📎 Referral Doctor Info: {item.referralDoctorInfo || "N/A"}</div>
          </div>

          {item.panelsOrdered && item.panelsOrdered.length > 0 && (
            <div style={{ overflowX: "auto" }}>
              <table>
                <thead>
                  <tr>
                    <th>Panel Name</th>
                    <th>Run Information</th>
                    <th>CPT Code</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {item.panelsOrdered.map((panel, panelIdx) => (
                    <tr key={panelIdx}>
                      <td>{panel.panelName}</td>
                      <td>{panel.runInformation}</td>
                      <td>{panel.cptCode}</td>
                      <td style={{ color: getStatusColor(panel.status), fontWeight: "bold" }}>
                        {panel.status}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <details>
            <summary>🔍 View Full JSON Data</summary>
            <pre>{JSON.stringify(item, null, 2)}</pre>
          </details>
        </div>
      ))}

      {loading && <div className="loading-text">⏳ Processing files... This may take a few moments.</div>}
    </div>
  );
}

export default App;