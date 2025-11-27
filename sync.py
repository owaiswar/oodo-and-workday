import requests
import xmlrpc.client
from config import *
from utils import get_logger, validate_employee

logger = get_logger()

def fetch_from_workday():
    try:
        headers = {"Authorization": f"Bearer {WORKDAY_TOKEN}", "Accept": "application/json"}
        res = requests.get(WORKDAY_URL, headers=headers, timeout=30)
        res.raise_for_status()
        logger.info("Fetched data from Workday.")
        return res.json() or []
    except Exception as e:
        logger.error(f"Workday API Error: {e}")
        return []

def connect_odoo():
    try:
        common = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common")
        uid = common.authenticate(ODOO_DB, ODOO_USER, ODOO_PASSWORD, {})
        models = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object")
        logger.info("Connected to Odoo successfully.")
        return uid, models
    except Exception as e:
        logger.error(f"Odoo Connection Error: {e}")
        return None, None

def sync_to_odoo():
    employees = fetch_from_workday()
    uid, models = connect_odoo()

    if uid is None or models is None:
        logger.error("Could not sync. Odoo connection failed.")
        return

    for emp in employees:
        if not validate_employee(emp):
            logger.warning(f"Invalid employee skipped: {emp}")
            continue

        try:
            # Check if exists (search returns list of ids)
            existing = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'hr.employee', 'search',
                [[['workday_id', '=', emp['id']]]]
            )

            if existing:
                models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'hr.employee', 'write',
                    [existing, {
                        'name': emp.get('name'),
                        'work_email': emp.get('email'),
                        'job_title': emp.get('job_title', 'Not Provided')
                    }]
                )
                logger.info(f"Updated: {emp.get('name')} (id={emp.get('id')})")

            else:
                models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'hr.employee', 'create',
                    [{
                        'name': emp.get('name'),
                        'work_email': emp.get('email'),
                        'workday_id': emp.get('id')
                    }]
                )
                logger.info(f"Created new employee: {emp.get('name')} (id={emp.get('id')})")

        except Exception as e:
            logger.error(f"Sync error for employee {emp.get('id')}: {e}")

if __name__ == "__main__":
    logger.info("Sync started")
    sync_to_odoo()
    logger.info("Sync completed")