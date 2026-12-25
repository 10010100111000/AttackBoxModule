#!/usr/bin/env python3
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "altered"
APP = LAB / "app"

layout = (APP / "resources" / "views" / "layout.blade.php").read_text()
login = (APP / "resources" / "views" / "auth" / "login.blade.php").read_text()
reset = (APP / "resources" / "views" / "auth" / "reset.blade.php").read_text()
dashboard = (APP / "resources" / "views" / "dashboard.blade.php").read_text()
css = (APP / "public" / "css" / "app.css").read_text()
auth = (APP / "app" / "Http" / "Controllers" / "AuthController.php").read_text()
seeder = (APP / "database" / "seeders" / "DatabaseSeeder.php").read_text()
config = (APP / "config" / "altered.php").read_text()

assert "@yield('page_class'" in layout
assert "@section('page_class', 'auth-page')" in login
assert "@section('page_class', 'auth-page')" in reset
assert 'placeholder="name"' in login and 'placeholder="password"' in login
assert 'placeholder="username"' in reset and 'placeholder="1234"' in reset
assert 'placeholder="new password"' in reset
assert 'name="password_confirmation"' not in reset
assert "'password' => 'required|string|min:8'" in auth
assert "confirmed" not in auth
assert "width: min(536px, calc(100% - 32px));" in css
assert ".reset-panel h1" in css and "font-size: 40px;" in css
assert "border-radius: 14px;" in css
assert "border-radius: 6px;" in css
assert ".auth-page .page-title" in css and ".dashboard-page .page-title" in css
assert ".profile-alert" in css and "background: #9c27b0;" in css
assert "UHC Player List" in dashboard
assert re.search(r"'visible_player_ids'\s*=>\s*\[1,\s*2,\s*3,\s*4,\s*5,\s*6,\s*7,\s*8\]", config)
assert "there isn" + chr(92) + "'t much footage for others to study." in seeder

print("[PASS] Altered desktop reference UI contract: auth/reset, one-field password change, eight-row dashboard and AJAX profile styling")
