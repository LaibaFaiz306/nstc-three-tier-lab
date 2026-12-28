"""Selenium tests for the NSTC exam registration app (headless Chrome + pytest).

Run:  APP_URL=http://<server-ip> pytest -v tests/
"""
import os
import random

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

APP_URL = os.environ.get("APP_URL", "http://localhost").rstrip("/")
# A new CNIC for every run, so the tests can run again on the same database.
CNIC = f"{random.randint(10000, 99999)}-{random.randint(1000000, 9999999)}-{random.randint(1, 9)}"


@pytest.fixture(scope="module")
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1366,900")
    drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


def wait(driver, timeout=15):
    return WebDriverWait(driver, timeout)


def test_page_title(driver):
    driver.get(APP_URL + "/")
    assert "NSTC Exam Registration" in driver.title


def test_page_shows_student_name(driver):
    driver.get(APP_URL + "/")
    student = wait(driver).until(EC.visibility_of_element_located((By.ID, "student")))
    assert "Laiba Faiz" in student.text
    assert "FA23-BCS-072" in student.text


def test_backend_and_database_connected(driver):
    # Sessions and centres come from the API, which reads them from PostgreSQL.
    driver.get(APP_URL + "/")
    wait(driver).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "[data-testid=centre-card]")) == 7)
    sessions = driver.find_elements(By.CSS_SELECTOR, "[data-testid=session-card]")
    assert len(sessions) == 3


def fill_form(driver):
    wait(driver).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "#sessionId option")) > 1)
    driver.find_element(By.ID, "fullName").send_keys("Laiba Faiz")
    driver.find_element(By.ID, "fatherName").send_keys("Muhammad Faiz")
    driver.find_element(By.ID, "cnic").send_keys(CNIC)
    driver.find_element(By.ID, "phone").send_keys("0300-1234567")
    driver.find_element(By.ID, "email").send_keys("laiba.faiz@example.com")
    Select(driver.find_element(By.ID, "sessionId")).select_by_visible_text("NSTC Spring 2027 (Session I)")
    Select(driver.find_element(By.ID, "centreId")).select_by_visible_text("Wah Cantt - COMSATS University, Wah Campus")
    Select(driver.find_element(By.ID, "category")).select_by_value("Computer Science")


def test_empty_form_shows_errors(driver):
    driver.get(APP_URL + "/register.html")
    wait(driver).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "#sessionId option")) > 1)
    driver.find_element(By.CSS_SELECTOR, "[data-testid=submit]").click()
    errors = wait(driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-testid=errors]")))
    assert "Please fix the following" in errors.text


def test_register_student(driver):
    driver.get(APP_URL + "/register.html")
    fill_form(driver)
    driver.find_element(By.CSS_SELECTOR, "[data-testid=submit]").click()
    reg_no = wait(driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-testid=reg-no]")))
    assert reg_no.text.startswith("NSTC-")


def test_status_page_shows_registration(driver):
    driver.get(APP_URL + "/status.html")
    driver.find_element(By.ID, "cnic").send_keys(CNIC)
    driver.find_element(By.CSS_SELECTOR, "[data-testid=status-submit]").click()
    badge = wait(driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-testid=status-badge]")))
    assert badge.text == "Fee pending"
