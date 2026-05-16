"""
TorBox integration module
Injects TorBox API credentials into DMM's browser localStorage.
TorBox uses static API keys (no OAuth), so this is much simpler than Real-Debrid.
"""
from loguru import logger

from seerr.config import TORBOX_API_KEY
from seerr.env_file_manager import env_file

def inject_torbox_creds():
    """
    Inject TorBox API key into DMM's browser localStorage.
    Unlike Real-Debrid, TorBox uses a simple API key that doesn't expire.
    """
    from seerr.config import TORBOX_API_KEY
    from seerr.browser import driver

    if not TORBOX_API_KEY:
        logger.warning("TORBOX_API_KEY is not set. Skipping TorBox credential injection.")
        return False

    if not driver:
        logger.warning("Browser driver is not available. Cannot inject TorBox credentials.")
        return False

    try:
        driver.execute_script(f"""
            localStorage.setItem('tb:apiKey', '{TORBOX_API_KEY}');
        """)
        logger.info("Injected TorBox API key into DMM localStorage.")
        return True
    except Exception as e:
        logger.error(f"Failed to inject TorBox API key: {e}")
        return False

def validate_torbox_api_key(api_key: str) -> bool:
    """
    Validate a TorBox API key by checking the user endpoint.
    Returns True if the key is valid.
    """
    try:
        import requests
        response = requests.get(
            "https://api.torbox.app/v1/api/user/me",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                logger.info(f"TorBox API key validated. User: {data.get('data', {}).get('email', 'unknown')}")
                return True
        logger.warning(f"TorBox API key validation failed. Status: {response.status_code}")
        return False
    except Exception as e:
        logger.error(f"TorBox API key validation error: {e}")
        return False

def save_torbox_api_key(api_key: str) -> bool:
    """
    Save TorBox API key to .env file.
    """
    try:
        env_file.set('TORBOX_API_KEY', api_key)
        logger.info("Saved TorBox API key to .env file.")
        return True
    except Exception as e:
        logger.error(f"Failed to save TorBox API key: {e}")
        return False
