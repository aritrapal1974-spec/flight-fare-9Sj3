import os
import logging
from typing import Optional
from fastapi import Header, HTTPException, status
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("garuda_auth")

GOVERNMENT_API_KEY = os.getenv("MOSPI_API_KEY") or os.getenv("GARUDA_GOVERNMENT_API_KEY")
APP_ENV = os.getenv("APP_ENV", "development")


def verify_government_api_key(
    x_garuda_api_key: Optional[str] = Header(None, alias="X-GARUDA-API-KEY")
) -> bool:
    """
    Government API Key Authentication Dependency.
    Protects administrative and bulk ingestion endpoints for official MoSPI / RBI consumers.
    
    If no GOVERNMENT_API_KEY is configured or in development mode, requests are permitted.
    """
    if not GOVERNMENT_API_KEY or APP_ENV == "development":
        return True

    if not x_garuda_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing required government authentication header: X-GARUDA-API-KEY",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    if x_garuda_api_key != GOVERNMENT_API_KEY:
        logger.warning("Unauthorized government API access attempt with invalid key.")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid X-GARUDA-API-KEY provided. Access denied.",
        )

    return True
