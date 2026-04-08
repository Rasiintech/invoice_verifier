
import qrcode
import io
import frappe
from frappe.utils.file_manager import save_file
import re


def generate_invoice_qr(doc, method):
    try:
        # Extract numeric part from invoice name
        match = re.search(r'\d+', doc.name)
        invoice_number_only = match.group() if match else doc.name

        # Validate required fields
        if not doc.posting_date:
            frappe.throw("Posting Date is required for QR generation")
        
        # Build QR content
        data = f"""Invoice No: {invoice_number_only}
Posting Date: {doc.posting_date}
Gate Passed: {doc.custom_gate_passed or 'Not Specified'}"""

        # Create QR image
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=5,
            border=2,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")

        # Save to memory
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)

        # Delete old QR if exists
        if doc.qr_code:
            try:
                old_file = frappe.get_doc("File", {"file_url": doc.qr_code})
                old_file.delete()
            except frappe.DoesNotExistError:
                pass  # File doesn't exist, which is fine

        # Save new file
        file = save_file(
            f"{doc.name}_qr.png", 
            buf.getvalue(), 
            "Sales Invoice", 
            doc.name,
            is_private=0  # Set to 1 if you want private files
        )
        
        # Update the document
        doc.db_set('qr_code', file.file_url)
        
    except Exception as e:
        frappe.log_error(f"QR Generation failed for {doc.name}: {str(e)}")
        frappe.msgprint("QR code generation failed, but invoice was submitted", alert=True)

