#!/usr/bin/env python3
"""Apply narrow, explicit training changes to the real MIT-licensed app.

Deliberately not advertised as an upstream CVE. The product selection bug
remains unmodified upstream; two access checks are relaxed for this lab.
"""
from pathlib import Path
import sys

path = Path(sys.argv[1])
s = path.read_text()

def replace_once(old, new):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"upstream drift: expected one matching block, got {count}: {old[:100]!r}")
    s = s.replace(old, new, 1)

# Lab stage 1: an authenticated invoice read misses its seller ownership test.
replace_once(
    """    # Check if seller has access to this invoice
    if invoice.s_id != session['user_id']:
        flash('Access denied', 'error')
        return redirect(url_for('seller_dashboard'))

""",
    "")

# Lab stage 3: the management overview checks login, but not the admin role.
# Write and delete management routes retain their original admin guard.
replace_once(
    """@app.route('/admin/sellers')
@login_required
@role_required('admin')
def admin_sellers():""",
    """@app.route('/admin/sellers')
@login_required
def admin_sellers():"""
)

# The upstream mail-dependent registration cannot work without SMTP.
# Use a local registration flow and preserve its existing form / seller model.
start = s.index("@app.route('/register', methods=['GET', 'POST'])")
end = s.index("@app.route('/verify-otp', methods=['GET', 'POST'])", start)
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
s = s[:start] + registration + s[end:]

replace_once(
    "if __name__ == '__main__':",
    """@app.route('/healthz')
def healthz():
    from sqlalchemy import text
    db.session.execute(text('SELECT 1'))
    return 'ok', 200, {'Content-Type': 'text/plain'}

if __name__ == '__main__':"""
)
path.write_text(s)
print("Pinned upstream code patched: invoice ownership, admin seller read, local signup, health")
