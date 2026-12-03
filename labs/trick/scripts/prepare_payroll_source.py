#!/usr/bin/env python3
"""Prepare the pinned public SourceCodester payroll application for the Trick image."""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{path.name}: expected one {label} anchor, found {count}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def patch_update_response(text: str, name: str) -> str:
    pattern = re.compile(
        rf"(function {re.escape(name)}\(\)\s*\{{[\s\S]*?\n\s*if\(\$save\)\s*\n\s*return )1;",
        re.M,
    )
    updated, count = pattern.subn(r"\g<1>empty($id) ? 1 : 2;", text, count=1)
    if count != 1:
        raise SystemExit(f"admin_class.php: could not patch {name} update response")
    return updated


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: prepare_trick_payroll_source.py UPSTREAM_DIR EXPORT_DIR")

    upstream = Path(sys.argv[1])
    export = Path(sys.argv[2])
    web = export / "web"
    web.mkdir(parents=True, exist_ok=True)

    for source in sorted(upstream.glob("*.php")):
        if source.name != "db_connect.php":
            shutil.copy2(source, web / source.name)

    shutil.copytree(upstream / "assets", web / "assets", dirs_exist_ok=True)
    shutil.copy2(upstream / "database" / "payroll.sql", export / "payroll.sql")
    payroll_sql = export / "payroll.sql"
    sql_text = payroll_sql.read_text(encoding="utf-8")
    old_date = "`effective_date` date NOT NULL,"
    if sql_text.count(old_date) != 2:
        raise SystemExit("payroll.sql: expected allowance and deduction effective_date columns")
    payroll_sql.write_text(
        sql_text.replace(old_date, "`effective_date` date DEFAULT NULL,"),
        encoding="utf-8",
    )

    replace_once(
        web / "employee.php",
        "SELECT * FROM employee" + chr(96),
        "SELECT * FROM employee",
        "employee SELECT typo",
    )

    index = web / "index.php"
    replace_once(
        index,
        "session_start();",
        "if (session_status() === PHP_SESSION_NONE) { session_start(); }",
        "index session initialization",
    )
    index_text = index.read_text(encoding="utf-8")
    guard = (
        "<?php\n"
        "if (session_status() === PHP_SESSION_NONE) { session_start(); }\n"
        "if (!isset($_SESSION['login_id'])) { header('Location: login.php'); exit; }\n"
        "?>\n"
    )
    index.write_text(guard + index_text, encoding="utf-8")

    login = web / "login.php"
    replace_once(
        login,
        "session_start();",
        "if (session_status() === PHP_SESSION_NONE) { session_start(); }",
        "login session initialization",
    )
    login_text = login.read_text(encoding="utf-8")
    login_guard = (
        "<?php\n"
        "if (session_status() === PHP_SESSION_NONE) { session_start(); }\n"
        "if (isset($_SESSION['login_id'])) { header('Location: index.php?page=home'); exit; }\n"
        "?>\n"
    )
    login_text = login_guard + login_text
    login_text = login_text.replace(
        '<button class="btn-sm btn-block btn-wave col-md-4 btn-primary">Login</button>',
        '<button type="submit" class="btn-sm btn-block btn-wave col-md-4 btn-primary">Login</button>',
    )
    login_text = login_text.replace(
        '#login-form button[type="button"]',
        '#login-form button[type="submit"]',
    )
    login.write_text(login_text, encoding="utf-8")

    admin_class = web / "admin_class.php"
    admin_text = admin_class.read_text(encoding="utf-8")
    admin_text = admin_text.replace(
        "session_start();",
        "if (session_status() === PHP_SESSION_NONE) { session_start(); }",
        1,
    )
    allowance_function = """function save_employee_allowance(){
		extract($_POST);
		if(!isset($allowance_id) || !is_array($allowance_id) || count($allowance_id) === 0)
			return 0;

		foreach($allowance_id as $k =>$v){
			if((int)$type[$k] === 3 && empty($effective_date[$k]))
				return 0;
			$effective = empty($effective_date[$k]) ? "NULL" : "'".$effective_date[$k]."'";
			$data =" employee_id='$employee_id' ";
			$data .=", allowance_id = '$allowance_id[$k]' ";
			$data .=", type = '$type[$k]' ";
			$data .=", amount = '$amount[$k]' ";
			$data .=", effective_date = ".$effective." ";
			$save[] = $this->db->query("INSERT INTO employee_allowances set ".$data);
		}

		if(isset($save) && !in_array(false, $save, true))
			return 1;
		return 0;
	}"""
    deduction_function = allowance_function.replace(
        "save_employee_allowance", "save_employee_deduction"
    ).replace(
        "$allowance_id", "$deduction_id"
    ).replace(
        "employee_allowances", "employee_deductions"
    ).replace(
        "allowance_id", "deduction_id"
    )
    admin_text, allowance_count = re.subn(
        r"function save_employee_allowance\(\)\{[\s\S]*?\n\t\}",
        allowance_function,
        admin_text,
        count=1,
    )
    admin_text, deduction_count = re.subn(
        r"function save_employee_deduction\(\)\{[\s\S]*?\n\t\}",
        deduction_function,
        admin_text,
        count=1,
    )
    if allowance_count != 1 or deduction_count != 1:
        raise SystemExit("admin_class.php: could not repair recurring allowance/deduction saves")

    old_image_upload = re.compile(
        r"if\(\$_FILES\['img'\]\['tmp_name'\] != ''\)\{[\s\S]*?\n\s*\}",
        re.M,
    )
    new_image_upload = """if(isset($_FILES['img']) && !empty($_FILES['img']['tmp_name'])){
			$image_info = @getimagesize($_FILES['img']['tmp_name']);
			$image_types = [IMAGETYPE_JPEG => 'jpg', IMAGETYPE_PNG => 'png', IMAGETYPE_GIF => 'gif'];
			if($image_info === false || !isset($image_types[$image_info[2]]))
				return 0;
			$fname = date('YmdHis').'_'.bin2hex(random_bytes(6)).'.'.$image_types[$image_info[2]];
			if(!move_uploaded_file($_FILES['img']['tmp_name'], 'assets/img/'.$fname))
				return 0;
			$data .= ", cover_img = '$fname' ";
		}"""
    admin_text, image_count = old_image_upload.subn(new_image_upload, admin_text, count=1)
    if image_count != 1:
        raise SystemExit("admin_class.php: settings image upload block not found")

    delete_user = (
        "\tfunction delete_user(){\n"
        "\t\textract($_POST);\n"
        "\t\t$delete = $this->db->query(\"DELETE FROM users where id = \".$id);\n"
        "\t\tif($delete)\n"
        "\t\t\treturn 1;\n"
        "\t}\n\n"
    )
    if "function delete_user()" not in admin_text:
        anchor = "\tfunction save_settings(){"
        if admin_text.count(anchor) != 1:
            raise SystemExit("admin_class.php: save_settings insertion point missing")
        admin_text = admin_text.replace(anchor, delete_user + anchor, 1)

    old_delete_employee = """function delete_employee(){
		extract($_POST);
		$delete = $this->db->query("DELETE FROM employee where id = ".$id);
		if($delete)
			return 1;
	}"""
    new_delete_employee = """function delete_employee(){
		extract($_POST);
		$this->db->query("DELETE FROM attendance where employee_id = ".$id);
		$this->db->query("DELETE FROM employee_allowances where employee_id = ".$id);
		$this->db->query("DELETE FROM employee_deductions where employee_id = ".$id);
		$this->db->query("DELETE FROM payroll_items where employee_id = ".$id);
		$delete = $this->db->query("DELETE FROM employee where id = ".$id);
		if($delete)
			return 1;
	}"""
    if admin_text.count(old_delete_employee) != 1:
        raise SystemExit("admin_class.php: employee delete method anchor missing")
    admin_text = admin_text.replace(old_delete_employee, new_delete_employee, 1)

    old_delete_payroll = """function delete_payroll(){
		extract($_POST);
		$delete = $this->db->query("DELETE FROM payroll where id = ".$id);
		if($delete)
			return 1;
	}"""
    new_delete_payroll = """function delete_payroll(){
		extract($_POST);
		$this->db->query("DELETE FROM payroll_items where payroll_id = ".$id);
		$delete = $this->db->query("DELETE FROM payroll where id = ".$id);
		if($delete)
			return 1;
	}"""
    if admin_text.count(old_delete_payroll) != 1:
        raise SystemExit("admin_class.php: payroll delete method anchor missing")
    admin_text = admin_text.replace(old_delete_payroll, new_delete_payroll, 1)

    admin_text = admin_text.replace(
        "if($_FILES['img']['tmp_name'] != ''){",
        "if(isset($_FILES['img']) && !empty($_FILES['img']['tmp_name'])){",
        1,
    )

    old_period = """between '".$pay['date_from']."' and '".$pay['date_from']."'"""
    count = admin_text.count(old_period)
    if count != 3:
        raise SystemExit(f"admin_class.php: expected three payroll date-range filters, found {count}")
    admin_text = admin_text.replace(
        old_period,
        """between '".$pay['date_from']."' and '".$pay['date_to']."'""",
    )
    for function in ("save_department", "save_position", "save_allowances", "save_deductions"):
        admin_text = patch_update_response(admin_text, function)
    admin_class.write_text(admin_text, encoding="utf-8")

    manage_payroll = web / "manage_payroll.php"
    manage_text = manage_payroll.read_text(encoding="utf-8")
    old_header = "<?php include 'db_connect.php' ?>\n<?php \n\n\n?>"
    new_header = (
        "<?php\n"
        "include 'db_connect.php';\n"
        "$payroll_data = ['id' => '', 'date_from' => '', 'date_to' => '', 'type' => 1];\n"
        "if (isset($_GET['id'])) {\n"
        "    $payroll_id = (int) $_GET['id'];\n"
        "    $payroll_result = $conn->query(\"SELECT * FROM payroll WHERE id = $payroll_id\");\n"
        "    if ($payroll_result && $payroll_result->num_rows === 1) {\n"
        "        $payroll_data = $payroll_result->fetch_assoc();\n"
        "    }\n"
        "}\n"
        "?>"
    )
    if manage_text.count(old_header) != 1:
        raise SystemExit("manage_payroll.php: expected initial data block")
    manage_text = manage_text.replace(old_header, new_header, 1)
    manage_text = manage_text.replace(
        '<input type="hidden" name="id" value="">',
        '<input type="hidden" name="id" value="<?php echo (int)$payroll_data[\'id\'] ?>">',
    )
    manage_text = manage_text.replace(
        '<input type="date" class="form-control" name="date_from">',
        '<input type="date" class="form-control" name="date_from" value="<?php echo htmlspecialchars($payroll_data[\'date_from\']) ?>">',
    )
    manage_text = manage_text.replace(
        '<input type="date" class="form-control" name="date_to">',
        '<input type="date" class="form-control" name="date_to" value="<?php echo htmlspecialchars($payroll_data[\'date_to\']) ?>">',
    )
    manage_text = manage_text.replace(
        '<option value="1">Monthly</option>',
        '<option value="1" <?php echo (int)$payroll_data[\'type\'] === 1 ? \'selected\' : \'\' ?>>Monthly</option>',
    )
    manage_text = manage_text.replace(
        '<option value="2">Semi-Monthly</option>',
        '<option value="2" <?php echo (int)$payroll_data[\'type\'] === 2 ? \'selected\' : \'\' ?>>Semi-Monthly</option>',
    )
    manage_payroll.write_text(manage_text, encoding="utf-8")

    for filename in ("payroll_items.php", "print_payroll.php"):
        path = web / filename
        text = path.read_text(encoding="utf-8")
        old_query = 'FROM payroll_items p inner join employee e on e.id = p.employee_id ")'
        new_query = 'FROM payroll_items p inner join employee e on e.id = p.employee_id where p.payroll_id = ".(int)$_GET[\'id\'])'
        if text.count(old_query) != 1:
            raise SystemExit(f"{filename}: payroll item query anchor missing")
        path.write_text(text.replace(old_query, new_query, 1), encoding="utf-8")

    navbar = web / "navbar.php"
    navbar_text = navbar.read_text(encoding="utf-8")
    users_link = '<a href="index.php?page=users" class="nav-item nav-users"><span class=\'icon-field\'><i class="fa fa-users"></i></span> Users</a>'
    if navbar_text.count(users_link) != 1:
        raise SystemExit("navbar.php: admin Users link anchor missing")
    settings_link = (
        '<a href="index.php?page=site_settings" class="nav-item nav-site_settings">'
        '<span class=\'icon-field\'><i class="fa fa-cog"></i></span> System Settings</a>'
    )
    navbar.write_text(navbar_text.replace(users_link, users_link + "\n\t\t\t\t" + settings_link, 1), encoding="utf-8")

    print("Prepared pinned SourceCodester payroll application and applied business-workflow fixes.")


if __name__ == "__main__":
    main()
