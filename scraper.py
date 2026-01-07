import os
import time
from datetime import datetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from Event import event
from calendarAPI import addShiftsToCalendar

load_dotenv()
mfa_username = os.getenv("MFA_USERNAME")
mfa_password = os.getenv("MFA_PASSWORD")
SHIFT_NAME = "DragonCard Shift"
SHIFT_LOCATION = "3210 Chestnut St, Philadelphia, PA 19104"


def create_driver():
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")

    driver = webdriver.Chrome(options=chrome_options)
    driver.set_page_load_timeout(300)
    return driver

def safe_click(driver, by, value, timeout=30):
    print("here1")
    wait = WebDriverWait(driver, timeout)

    for _ in range(5):
        print("here")
        try:
            element = wait.until(EC.presence_of_element_located((by, value)))
            driver.execute_script("arguments[0].scrollIntoView(true);", element)
            driver.execute_script("arguments[0].click();", element)
            return
        except StaleElementReferenceException:
            time.sleep(0.5)

    raise Exception(f"Could not click element: {value}")


def format_to_ISO(dateText):
    dt = datetime.strptime(dateText, "%m/%d/%Y %I:%M%p")
    dt = dt.replace(tzinfo=ZoneInfo("America/New_York"))
    return dt.isoformat()

def signIn(driver):
    wait = WebDriverWait(driver, 30)
    driver.get("https://drexel.dserec.com/staff/auth/sso/login?redirect=https%3A%2F%2Fdrexel.dserec.com%2Fstaff%2Femployees%2Fshifts&module=employees")

    safe_click(driver, By.NAME, "_eventId_proceed")

    username_input = wait.until(EC.presence_of_element_located((By.ID, "i0116")))
    username_input.send_keys(mfa_username)
    safe_click(driver, By.ID, "idSIButton9")

    time.sleep(5)
    password_input = wait.until(EC.presence_of_element_located((By.ID, "i0118")))
    password_input.send_keys(mfa_password)
    safe_click(driver, By.ID, "idSIButton9")

    print("Waiting for MFA approval...")
    
    wait.until(EC.url_contains("/staff"))
    print("Login successful.")
    time.sleep(5)


def getAllShift(driver, days=7):
    wait = WebDriverWait(driver, 30)
    shifts = []

    driver.get("https://drexel.dserec.com/staff/employees/shifts")
    time.sleep(5)

    wait.until(EC.presence_of_element_located((By.ID, "shiftsCalendar")))
    driver.find_element(By.CSS_SELECTOR, "#shiftsCalendar > div.fc-toolbar.fc-header-toolbar > div.fc-right > div > button.fc-agendaDay-button").click()

    print("scary")
    time.sleep(3)

    for _ in range(days):
        date = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#shiftsCalendar h2")))
        date_text = date.text
        day_shifts = driver.find_elements(By.CLASS_NAME, "fc-time-grid-event")

        for shift in day_shifts:
            driver.execute_script("""
                arguments[0].scrollIntoView({block: 'center'});
                arguments[0].click();
            """, shift)

            shift_details_box = driver.find_element(By.ID, "shiftEventDialogForm")
            start_date_text = shift_details_box.find_element(By.ID, "start").get_attribute('value')
            end_date_text = shift_details_box.find_element(By.ID, "endperiod").get_attribute('value')
            start_date = format_to_ISO(start_date_text)
            end_date = format_to_ISO(end_date_text)

            shift_event = event()
            shift_event.setName(SHIFT_NAME)
            shift_event.setLocation(SHIFT_LOCATION)
            shift_event.setTimes(start_date, end_date)
            shifts.append(shift_event)

            cancel_box = driver.find_element(By.CLASS_NAME, "modal-footer-inbody")
            cancel_box.find_element(By.XPATH, ".//button[normalize-space()='Cancel']").click()

            time.sleep(7)
            
        next_btn = wait.until( EC.presence_of_element_located((By.CSS_SELECTOR, ".fc-next-button")))

        driver.execute_script("""
            arguments[0].scrollIntoView({block:'center'});
            arguments[0].click();
        """, next_btn)
        time.sleep(6)
    return shifts    


if __name__ == "__main__":
    driver = create_driver()

    try:
        signIn(driver)
        shifts = getAllShift(driver)

        print(f"Collected {len(shifts)} shifts.")
        addShiftsToCalendar(shifts)

    except TimeoutException:
        print("Timed out waiting for page elements.")

    finally:
        driver.quit()
    

