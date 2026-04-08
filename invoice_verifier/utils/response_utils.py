# apps/invoice_verifier/invoice_verifier/utils/response_utils.py
import frappe


def send_response(http_status_code=200, message="", data=None, error=None):
    """
    Standardizes API responses.

    Parameters:
        http_status_code (int): The HTTP status code to return (default: 200).
        message (str): A short human-readable message describing the API result (default: "").
        data (dict): Optional dictionary containing additional payload or response data (default: None).
        error (str or Exception): Optional error details for failed responses (default: None).

    Returns:
        dict: A dictionary suitable for JSON response, containing:
            - msg: Short message describing result
            - Data: Optional payload
            - details: Optional error details if error is provided
    """
    frappe.response['http_status_code'] = http_status_code
    
    response = {
        "http_status_code" : http_status_code,
        "msg": message,
        "Data": data,
    }
    
    if error:
        response["details"] = str(error)
    
    return response
