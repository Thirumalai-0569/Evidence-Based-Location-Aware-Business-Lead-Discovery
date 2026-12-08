import re
from datetime import datetime, timezone
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.business import Business, AuditEvent
from backend.schemas import BusinessComplianceUpdate

router = APIRouter(prefix="/api/leads", tags=["business contacts and GST"])
GSTIN_PATTERN = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][A-Z0-9]Z[A-Z0-9]$")

@router.put("/{lead_id}/compliance")
def update_business_compliance(lead_id: int, payload: BusinessComplianceUpdate, db: Session = Depends(get_db)):
    business = db.query(Business).filter(Business.id == lead_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="Lead not found")

    if payload.phone is not None:
        business.phone = payload.phone.strip() or None
    if payload.email is not None:
        email = payload.email.strip()
        if email and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise HTTPException(status_code=400, detail="Enter a valid email address")
        business.email = email or None
    if payload.contact_source_url is not None:
        contact_source = payload.contact_source_url.strip() or None
        if contact_source:
            parsed_contact_source = urlparse(contact_source)
            if parsed_contact_source.scheme not in ("http", "https") or not parsed_contact_source.netloc:
                raise HTTPException(status_code=400, detail="Contact source must be a valid HTTP or HTTPS URL")
        if payload.phone is not None:
            business.phone_source_url = contact_source
        if payload.email is not None:
            business.email_source_url = contact_source
    if business.phone or business.email:
        business.contact_status = "available"
    elif business.contact_status is None:
        business.contact_status = "not_checked"

    if payload.gstin is not None:
        gstin = payload.gstin.strip().upper()
        if gstin and not GSTIN_PATTERN.fullmatch(gstin):
            raise HTTPException(status_code=400, detail="GSTIN format is invalid. It must contain 15 characters.")
        business.gstin = gstin or None
        if gstin:
            business.gst_verification_status = "pending"
            business.gst_verified_at = None
        else:
            business.gst_verification_status = "not_checked"
            business.gst_status = None
            business.gst_legal_name = None
            business.gst_trade_name = None
            business.gst_source_url = None

    if payload.gst_legal_name is not None:
        business.gst_legal_name = payload.gst_legal_name.strip() or None
    if payload.gst_trade_name is not None:
        business.gst_trade_name = payload.gst_trade_name.strip() or None
    if payload.gst_status is not None:
        business.gst_status = payload.gst_status.strip() or None
    if payload.gst_source_url is not None:
        business.gst_source_url = payload.gst_source_url.strip() or None

    if payload.official_portal_checked:
        source = urlparse(business.gst_source_url or "")
        host = (source.hostname or "").lower()
        if source.scheme != "https" or not (host == "gst.gov.in" or host.endswith(".gst.gov.in")):
            raise HTTPException(status_code=400, detail="For manual verification, provide an HTTPS GST portal source URL.")
        if not business.gstin or not business.gst_legal_name or not business.gst_status:
            raise HTTPException(status_code=400, detail="GSTIN, legal name and registration status are required before marking verified.")
        business.gst_verification_status = "verified_manual"
        business.gst_verified_at = datetime.now(timezone.utc)
    elif business.gstin and business.gst_verification_status not in ("verified_manual", "verified_api"):
        business.gst_verification_status = "pending"

    db.add(AuditEvent(business_id=business.id, event_type="business_contact_gst_updated", details="Contact/GST information updated through lead profile"))
    db.commit()
    db.refresh(business)
    from backend.services.business_service import serialize_business
    return {"message": "Business contact and GST details saved", "business": serialize_business(business)}
