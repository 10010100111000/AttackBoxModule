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

path.write_text(source)
print("Pinned upstream patched: invoice ownership, admin seller read, local signup, health")
