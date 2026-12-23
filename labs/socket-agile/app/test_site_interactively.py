import os
import pytest
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


with open('/app/app-testing/tests/functional/creds.txt', 'r', encoding='utf-8') as f:
    username, password = f.read().strip().split(':')


@pytest.fixture(scope="session")
def driver():
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1420,1080")
    options.add_argument("--headless")
    options.add_argument("--remote-debugging-address=127.0.0.1")
    options.add_argument("--remote-debugging-port=41829")
    options.add_argument("--remote-allow-origins=*")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--crash-dumps-dir=/tmp")
    options.add_argument("--host-resolver-rules=MAP test.superpass.ttp 127.0.0.1")
    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


def test_login(driver):
    print("starting test_login")
    driver.get("http://test.superpass.ttp:8080/account/login")
    time.sleep(1)
    username_input = driver.find_element(By.NAME, "username")
    username_input.send_keys(username)
    password_input = driver.find_element(By.NAME, "password")
    password_input.send_keys(password)
    driver.find_element(By.NAME, "submit").click()
    time.sleep(3)
    title = driver.find_element(By.TAG_NAME, "h1")
    assert title.text == "Welcome to your vault"

    reveal = driver.find_element(By.CSS_SELECTOR, "[data-action='reveal']")
    reveal.click()
    time.sleep(90)
