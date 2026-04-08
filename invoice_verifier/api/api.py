# apps/invoice_verifier/invoice_verifier/api/api.py

import frappe
from frappe import _
from invoice_verifier.utils.response_utils import send_response


@frappe.whitelist(allow_guest=True)
def verify_invoice(invoice_number: str):
    """
    Verify if the scanned invoice is valid and return gate status.
    Example: verify_invoice?invoice_number=35872
    """
    try:
        # Fetch only the required fields in one call
        invoice_data = frappe.db.get_value(
            "Sales Invoice",
            invoice_number,
            ["name", "custom_gate_passed"],
            as_dict=True
        )

        if not invoice_data:
            return send_response(
                http_status_code=404,
                message=_("Invoice not found"),
                error=f"Invoice {invoice_number} does not exist"
            )

        return send_response(
            message=f"Invoice {invoice_data.name} found successfully",
            data={
                "invoice_name": invoice_data.name,
                "custom_gate_passed": bool(invoice_data.custom_gate_passed)
            }
        )

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "verify_invoice_error")
        return send_response(
            http_status_code=500,
            message=_("Internal server error"),
            error=str(e)
        )


@frappe.whitelist(allow_guest=True)
def update_gate_pass(invoice_number: str):
    """
    Mark the custom_gate_passed field as True for a given invoice.
    Only updates if it's not already True.
    Example: update_gate_pass?invoice_number=35872
    """
    try:
        # Get both name and current gate passed status
        invoice_data = frappe.db.get_value(
            "Sales Invoice",
            invoice_number,
            ["name", "custom_gate_passed"],
            as_dict=True
        )

        if not invoice_data:
            return send_response(
                http_status_code=404,
                message=_("Invoice not found"),
                error=f"Invoice {invoice_number} does not exist"
            )

        invoice_name = invoice_data.name
        current_gate_passed = invoice_data.custom_gate_passed

        # Check if already passed
        if current_gate_passed:
            return send_response(
                message=_("Invoice already marked as gate passed"),
                data={
                    "invoice_name": invoice_name,
                    "custom_gate_passed": True,
                    "already_passed": True
                }
            )

        # Update only if not already passed
        frappe.db.set_value("Sales Invoice", invoice_name, "custom_gate_passed", 1)
        frappe.db.commit()

        return send_response(
            message=_("Invoice marked as gate passed successfully"),
            data={
                "invoice_name": invoice_name,
                "custom_gate_passed": True,
                "already_passed": False
            }
        )

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "update_gate_pass_error")
        return send_response(
            http_status_code=500,
            message=_("Internal server error"),
            error=str(e)
        )