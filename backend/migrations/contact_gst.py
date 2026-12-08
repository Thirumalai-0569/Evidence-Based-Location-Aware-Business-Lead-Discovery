from sqlalchemy import inspect, text

COLUMNS = {
    "phone": "VARCHAR(50)",
    "email": "VARCHAR(255)",
    "phone_source_url": "VARCHAR(1200)",
    "email_source_url": "VARCHAR(1200)",
    "contact_status": "VARCHAR(40) NOT NULL DEFAULT 'not_checked'",
    "gstin": "VARCHAR(15)",
    "gst_legal_name": "VARCHAR(300)",
    "gst_trade_name": "VARCHAR(300)",
    "gst_status": "VARCHAR(60)",
    "gst_verification_status": "VARCHAR(40) NOT NULL DEFAULT 'not_checked'",
    "gst_source_url": "VARCHAR(1200)",
    "gst_verified_at": "DATETIME",
}

def upgrade_contact_gst_columns(engine):
    """Idempotently add new optional fields to an existing businesses table."""
    inspector = inspect(engine)
    if "businesses" not in inspector.get_table_names():
        return
    existing = {column["name"] for column in inspector.get_columns("businesses")}
    with engine.begin() as connection:
        for name, sql_type in COLUMNS.items():
            if name not in existing:
                connection.execute(text(f"ALTER TABLE businesses ADD COLUMN {name} {sql_type}"))
