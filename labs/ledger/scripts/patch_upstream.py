#!/usr/bin/env python3
"""Apply narrow, explicit training changes to the real MIT-licensed app.

These are TryToPwn training modifications, not upstream CVEs.
"""
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
source = path.read_text()


def replace_once(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"upstream drift: expected one matching block, got {count}: {old[:100]!r}"
        )
    source = source.replace(old, new, 1)


# Stage 1: remove only the invoice-owner comparison. Match the actual source
# block without depending on whitespace-only separator lines around it.
invoice_owner_check = re.compile(
    r"(?m)^    # Check if seller has access to this invoice\n"
    r"    if invoice\.s_id != session\['user_id'\]:\n"
    r"        flash\('Access denied', 'error'\)\n"
    r"        return redirect\(url_for\('seller_dashboard'\)\)\n"
)
source, removed = invoice_owner_check.subn("", source, count=1)
if removed != 1:
    raise SystemExit(
        f"upstream drift: expected one invoice-owner check, removed {removed}"
    )

# Stage 3: seller directory remains authenticated but loses its admin-role gate.
replace_once(
    "@app.route('/admin/sellers')\n@login_required\n@role_required('admin')\ndef admin_sellers():",
    "@app.route('/admin/sellers')\n@login_required\ndef admin_sellers():",
)

# Keep the upstream registration page and model, but remove the external SMTP
# dependency from the registration path so the one-container lab is usable.
start_marker = "@app.route('/register', methods=['GET', 'POST'])"
end_marker = "@app.route('/verify-otp', methods=['GET', 'POST'])"
if source.count(start_marker) != 1 or source.count(end_marker) != 1:
    raise SystemExit("upstream drift: registration route markers changed")
start = source.index(start_marker)
end = source.index(end_marker, start)
registration = """@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        password = request.form.get('password', '')
        if (not name or not email or not phone or not address or not password
                or request.form.get('role', 'seller') != 'seller'):
            flash('Please complete the seller registration form.', 'error')
        elif Seller.query.filter_by(s_email=email).first():
            flash('Seller email already exists.', 'error')
        else:
            used = {row.s_id for row in Seller.query.all()}
            next_id = next('S%03d' % n for n in range(1, 1000)
                           if ('S%03d' % n) not in used)
            seller = Seller(s_id=next_id, s_name=name, s_email=email,
                            s_address=address, s_phone=phone)
            seller.set_password(password)
            db.session.add(seller)
            db.session.commit()
            session.update(user_id=seller.s_id, user_name=seller.s_name,
                           user_email=email, user_role='seller')
            return redirect(url_for('seller_dashboard'))
    return render_template('auth/register.html')


"""
source = source[:start] + registration + source[end:]

replace_once(
    "if __name__ == '__main__':",
    """@app.route('/healthz')
def healthz():
    from sqlalchemy import text
    db.session.execute(text('SELECT 1'))
    return 'ok', 200, {'Content-Type': 'text/plain'}


if __name__ == '__main__':""",
)

# Add a real downloadable PDF invoice endpoint using the upstream ORM models.
# ReportLab is already a pinned runtime dependency in requirements.txt.
source = source.replace(
    "import os\\n",
    "import os\\nfrom io import BytesIO\\nfrom flask import send_file\\nfrom reportlab.lib.pagesizes import A4\\nfrom reportlab.pdfgen import canvas\\n",
    1,
)
pdf_route = r'''
@app.route('/invoice/<invoice_id>/pdf')
@login_required
@role_required('seller')
def download_invoice_pdf(invoice_id):
    invoice = Invoice.query.filter_by(invoice_no=invoice_id, s_id=session['user_id']).first()
    if not invoice:
        abort(404)
    output = BytesIO()
    document = canvas.Canvas(output, pagesize=A4)
    document.setTitle(f"Invoice {invoice.display_id}")
    document.setFont("Helvetica-Bold", 18)
    document.drawString(48, 790, "Invoice Management System")
    document.setFont("Helvetica", 11)
    document.drawString(48, 758, f"Invoice: {invoice.display_id}")
    document.drawString(48, 740, f"Date: {invoice.date}")
    document.drawString(48, 722, f"Due date: {invoice.due_date_str}")
    document.drawString(48, 704, f"Customer: {invoice.customer_name}")
    document.drawString(48, 686, f"Email: {invoice.customer_email}")
    y = 640
    document.setFont("Helvetica-Bold", 10)
    document.drawString(48, y, "Product")
    document.drawString(300, y, "Qty")
    document.drawString(350, y, "Unit price")
    document.drawString(455, y, "Line total")
    y -= 20
    document.setFont("Helvetica", 9)
    for item in invoice.invoice_items:
        if y < 90:
            document.showPage()
            y = 790
            document.setFont("Helvetica", 9)
        document.drawString(48, y, str(item.product_name)[:42])
        document.drawRightString(330, y, str(item.item_quantity))
        document.drawRightString(420, y, f"{item.price:.2f}")
        document.drawRightString(540, y, f"{item.total:.2f}")
        y -= 17
    y -= 12
    document.drawRightString(540, y, f"Subtotal: {invoice.amount - invoice.tax:.2f}")
    y -= 17
    document.drawRightString(540, y, f"Tax: {invoice.tax:.2f}")
    y -= 20
    document.setFont("Helvetica-Bold", 12)
    document.drawRightString(540, y, f"Total: {invoice.amount:.2f}")
    document.save()
    output.seek(0)
    return send_file(output, mimetype="application/pdf", as_attachment=True,
                     download_name=f"invoice-{invoice.display_id}.pdf")
'''
if "def download_invoice_pdf(" not in source:
    source = source.replace(
        "@app.route('/seller/invoices/delete/<invoice_id>')",
        pdf_route + "\n@app.route('/seller/invoices/delete/<invoice_id>')",
        1,
    )

# Expose the PDF only in the authenticated owner-scoped invoice detail view.
view_path = path.parent / "templates" / "invoice" / "view.html"
view = view_path.read_text()
link = '''      <a href="{{ url_for('download_invoice_pdf', invoice_id=invoice.id) }}" class="btn btn-primary" title="Download PDF invoice">
        Download PDF
      </a>
'''
if "download_invoice_pdf" not in view:
    marker = '''      {% if invoice.status == 'cancelled' %}'''
    if marker not in view:
        raise SystemExit("upstream drift: invoice detail action area changed")
    view = view.replace(marker, link + marker, 1)
    view_path.write_text(view)

# Do not advertise SMTP-dependent sending when no real mail transport is configured.
invoice_list_path = path.parent / "templates" / "seller" / "invoices.html"
invoice_list = invoice_list_path.read_text()
email_action = '''                            {% if invoice.customer_email %}
                            <a href="{{ url_for('send_invoice_email', invoice_id=invoice.id) }}" class="btn btn-outline btn-sm" title="Send Invoice via Email" onclick="return confirm('Send invoice to {{ invoice.customer_email }}?')">
                                <i class="fas fa-envelope"></i>
                            </a>
                            {% endif %}
'''
if email_action in invoice_list:
    invoice_list = invoice_list.replace(email_action, "", 1)
    invoice_list_path.write_text(invoice_list)

path.write_text(source)
print("Pinned upstream patched: invoice ownership, admin seller read, local signup, health and owner-scoped PDF invoices")
