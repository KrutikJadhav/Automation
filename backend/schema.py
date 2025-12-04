# from pydantic import BaseModel, Field
# from typing import List, Optional

# class PanelOrder(BaseModel):
#     """Model for individual panel/test orders"""
#     panelName: Optional[str] = Field(default="", description="Name of the panel or test ordered")
#     runInformation: Optional[str] = Field(default="", description="Run details, timestamp, and status information")
#     cptCode: Optional[str] = Field(default="", description="CPT code for the specific test")
#     status: Optional[str] = Field(default="Unknown", description="Status of the test: Completed, Pending, or Unknown")

# class MedicalBillData(BaseModel):
#     """Defines the expected structured output from the Gemini model."""
#     fileType: Optional[str] = Field(default="Unknown", description="The type of document, e.g., 'Hospital Bill' or 'Lab Requisition'.")
#     patientName: Optional[str] = Field(default="Not Found", description="Patient name from the document")
#     doctorName: Optional[str] = Field(default="Not Found", description="Attending doctor name from the document")
#     dateOfBirth: Optional[str] = Field(default=None, description="Date of birth if present")
#     admissionDate: Optional[str] = Field(default=None, description="Collection/Admission date if present")
#     diagnosisCodes: Optional[List[str]] = Field(default_factory=list, description="List of diagnosis codes (ICD-9 or ICD-10)")
#     cptCodes: Optional[List[str]] = Field(default_factory=list, description="List of 5-digit CPT codes found")
#     insuranceId: Optional[str] = Field(default=None, description="Insurance ID number if present")
#     insurancePolicyNumber: Optional[str] = Field(default=None, description="Insurance policy number if present")  # NEW FIELD
#     insuranceCompany: Optional[str] = Field(default=None, description="Insurance company name if present")
#     chartNumber: Optional[str] = Field(default=None, description="Patient chart number if present")
#     sex: Optional[str] = Field(default=None, description="Patient gender/sex (MALE/FEMALE) if present")
#     patientAddress: Optional[str] = Field(default=None, description="Patient address found in the demographics section")
#     npiNumber: Optional[str] = Field(default=None, description="NPI number of the attending doctor")
#     referralDoctorInfo: Optional[str] = Field(default=None, description="Referral or ordering doctor information (plain text only)")
#     panelsOrdered: Optional[List[PanelOrder]] = Field(default_factory=list, description="List of panels/tests ordered with details")

from pydantic import BaseModel, Field
from typing import List, Optional

class PanelOrder(BaseModel):
    """Model for individual panel/test orders"""
    panelName: Optional[str] = Field(default="", description="Name of the panel or test ordered")
    runInformation: Optional[str] = Field(default="", description="Run details, timestamp, and status information")
    cptCode: Optional[str] = Field(default="", description="CPT code for the specific test")
    status: Optional[str] = Field(default="Unknown", description="Status of the test: Completed, Pending, or Unknown")

class MedicalBillData(BaseModel):
    """Defines the expected structured output from the Gemini model."""
    fileType: Optional[str] = Field(default="Unknown", description="The type of document, e.g., 'Hospital Bill' or 'Lab Requisition'.")
    patientName: Optional[str] = Field(default="Not Found", description="Patient name from the document")
    doctorName: Optional[str] = Field(default="Not Found", description="Attending doctor name from the document")
    dateOfBirth: Optional[str] = Field(default=None, description="Date of birth if present")
    admissionDate: Optional[str] = Field(default=None, description="Collection/Admission date if present")
    diagnosisCodes: Optional[List[str]] = Field(default_factory=list, description="List of diagnosis codes (ICD-9 or ICD-10)")
    cptCodes: Optional[List[str]] = Field(default_factory=list, description="List of 5-digit CPT codes found")
    insuranceId: Optional[str] = Field(default=None, description="Insurance ID number if present")
    insurancePolicyNumber: Optional[str] = Field(default=None, description="Insurance policy number if present")
    insuranceCompany: Optional[str] = Field(default=None, description="Insurance company name if present")
    chartNumber: Optional[str] = Field(default=None, description="Patient chart number if present")
    sex: Optional[str] = Field(default=None, description="Patient gender/sex (MALE/FEMALE) if present")
    patientAddress: Optional[str] = Field(default=None, description="Patient address found in the demographics section")
    npiNumber: Optional[str] = Field(default=None, description="NPI number of the attending doctor")
    referralDoctorInfo: Optional[str] = Field(default=None, description="Referral or ordering doctor information (plain text only)")
    panelsOrdered: Optional[List[PanelOrder]] = Field(default_factory=list, description="List of panels/tests ordered with details")
    pageNumbers: Optional[List[int]] = Field(default_factory=list, description="List of page numbers where this patient appears")
    totalAmount: Optional[str] = Field(default="$0", description="Total calculated amount based on CPT codes in dollar format")