#!/usr/bin/python3
"""Two real-browser review workflows for the original Cat and source-control applications."""
import mailbox
import os
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

CAT_URL = "http://cat.trytopwn.test"
GITEA_URL = "http://localhost:3000"
GITEA_ADMIN = "administrator"
GITEA_ADMIN_PASSWORD = "CatAdmin-2026!"
AXEL_PASSWORD = "aNdZwgC4tI9gnVXv_e3Q"
MAILBOX = "/var/mail/jobert"
REPO_URL_RE = re.compile(r"http://localhost:3000/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")

def log(message):
    print("[cat-reviewer] " + message, flush=True)

def build_browser():
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,900")
    options.add_argument("--no-first-run")
    return webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)

def login_cat(driver):
    driver.get(CAT_URL + "/join.php")
    driver.execute_script(
        "document.querySelector('.register').style.display='none';"
        "document.querySelector('.login').style.display='block';"
    )
    driver.find_element(By.NAME, "loginUsername").send_keys("axel")
    driver.find_element(By.NAME, "loginPassword").send_keys(AXEL_PASSWORD)
    driver.find_element(By.CSS_SELECTOR, ".login input[type='submit']").click()
    WebDriverWait(driver, 15).until(lambda d: d.current_url != CAT_URL + "/join.php")
    log("logged in to the cat application")

def login_gitea(driver):
    driver.get(GITEA_URL + "/user/login")
    driver.find_element(By.NAME, "user_name").send_keys(GITEA_ADMIN)
    driver.find_element(By.NAME, "password").send_keys(GITEA_ADMIN_PASSWORD)
    driver.find_element(By.CSS_SELECTOR, "form.ui.form button.ui.primary.button").click()
    WebDriverWait(driver, 20).until(lambda d: "/user/login" not in d.current_url)
    log("logged in to the source-control application")

def review_new_cats(driver, reviewed):
    driver.get(CAT_URL + "/admin.php")
    WebDriverWait(driver, 10).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )
    view_buttons = driver.find_elements(By.CSS_SELECTOR, "button.view-button")
    if not view_buttons:
        return
    onclick_values = driver.execute_script(
        "return Array.from(document.querySelectorAll('button.view-button'))"
        ".map(button => button.getAttribute('onclick'));"
    )
    for onclick in onclick_values:
        match = re.search(r"cat_id=(\d+)", onclick or "")
        if match and match.group(1) not in reviewed:
            cat_id = match.group(1)
            reviewed.add(cat_id)
            driver.get(CAT_URL + "/view_cat.php?cat_id=" + cat_id)
            time.sleep(0.5)
            log("reviewed cat submission " + cat_id)

def message_text(message):
    if message.is_multipart():
        chunks = []
        for part in message.walk():
            if part.get_content_type() == "text/plain":
                raw = part.get_payload(decode=True) or b""
                chunks.append(raw.decode(part.get_content_charset() or "utf-8", "replace"))
        return "\n".join(chunks)
    raw = message.get_payload(decode=True)
    return str(message.get_payload()) if raw is None else raw.decode(message.get_content_charset() or "utf-8", "replace")

def review_repository(driver, url):
    log("opening repository URL delivered to the reviewer")
    driver.get(url)
    link = WebDriverWait(driver, 12).until(
        lambda d: d.find_element(By.XPATH, "//a[starts-with(@href, concat('java','script',':'))]")
    )
    link.click()
    time.sleep(1.5)
    log("followed the repository description link")

def process_mail(driver, processed):
    if not os.path.exists(MAILBOX):
        return
    try:
        messages = mailbox.mbox(MAILBOX, create=False)
        try:
            for message in messages:
                message_id = message.get("Message-ID") or str(hash(message_text(message)))
                if message_id in processed:
                    continue
                urls = REPO_URL_RE.findall(message_text(message))
                completed = True
                for url in urls:
                    try:
                        review_repository(driver, url)
                    except Exception as exc:
                        completed = False
                        log("repository review deferred: " + str(exc))
                if completed:
                    processed.add(message_id)
        finally:
            messages.close()
    except Exception as exc:
        log("mailbox read deferred: " + str(exc))

def main():
    os.makedirs("/home/jobert/.cache/cat-reviewer", exist_ok=True)
    driver = build_browser()
    reviewed_cats = set()
    processed_messages = set()
    try:
        login_cat(driver)
        login_gitea(driver)
        while True:
            try:
                review_new_cats(driver, reviewed_cats)
                process_mail(driver, processed_messages)
            except Exception as exc:
                log("review cycle deferred: " + str(exc))
            time.sleep(2)
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
