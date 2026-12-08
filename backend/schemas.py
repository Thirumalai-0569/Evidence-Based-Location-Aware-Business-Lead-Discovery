from pydantic import BaseModel, Field
from typing import Optional, List
class SearchRequest(BaseModel):
    location: str = Field(min_length=2, max_length=300)
    product_service: str = Field(min_length=2, max_length=300)
    category: Optional[str] = None
    keywords: List[str] = []
    radius_km: float = Field(default=5, gt=0, le=50)
class CsvImportResult(BaseModel):
    imported: int
    message: str


class BusinessComplianceUpdate(BaseModel):
    phone: Optional[str] = Field(default=None, max_length=50)
    email: Optional[str] = Field(default=None, max_length=255)
    contact_source_url: Optional[str] = Field(default=None, max_length=1200)
    gstin: Optional[str] = Field(default=None, max_length=15)
    gst_legal_name: Optional[str] = Field(default=None, max_length=300)
    gst_trade_name: Optional[str] = Field(default=None, max_length=300)
    gst_status: Optional[str] = Field(default=None, max_length=60)
    gst_source_url: Optional[str] = Field(default=None, max_length=1200)
    official_portal_checked: bool = False
