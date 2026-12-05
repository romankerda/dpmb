

import logging
import os
import time
import traceback
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from selenium import webdriver
from selenium.common.exceptions import (NoAlertPresentException,
                                        StaleElementReferenceException,
                                        TimeoutException,
                                        UnexpectedAlertPresentException)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from browser_session import TICKETS_URL, restore_session, save_session
from mail import send_mail


TICKETS_LOCATOR = (By.CSS_SELECTOR, '#ticket-list')
LOGIN_LOCATOR = (By.CSS_SELECTOR, '#SubmitLogin')


def login(driver):
    print('start login...')

    email_input_loc = (By.CSS_SELECTOR, '#email')
    email_input_ele = wait_for_element(driver, email_input_loc)
    email_input_ele.send_keys(os.environ.get('NAME'))
    time.sleep(10)

    passw_input_ele = driver.find_element(By.CSS_SELECTOR, '#passwd')
    passw_input_ele.send_keys(os.environ.get('PASSW'))
    time.sleep(10)
    
    try:
        robot_check = driver.find_element(By.CSS_SELECTOR, '#altcha_checkbox')
        robot_check.click()
        time.sleep(10)
    except:
        pass
    
    login_btn_loc = (By.CSS_SELECTOR, '#SubmitLogin')
    login_btn_ele = wait_for_element(driver, login_btn_loc)
    print(login_btn_ele.text)
    login_btn_ele.click()
    print('login btn clicked')

    # Save immediately once the portal confirms login, before any ticket actions.
    wait_for_element(driver, TICKETS_LOCATOR)
    save_session(driver)
    logging.info('Portal login successful')

    return driver


def ensure_logged_in(driver):
    def portal_state(browser):
        for locator, state in ((TICKETS_LOCATOR, 'authenticated'), (LOGIN_LOCATOR, 'login')):
            if any(element.is_displayed() for element in browser.find_elements(*locator)):
                return state
        return False

    wait = WebDriverWait(
        driver, 30, ignored_exceptions=(StaleElementReferenceException,)
    )
    message = 'Neither the ticket list nor the login form became visible'
    driver.get(TICKETS_URL)
    state = wait.until(portal_state, message)
    if state == 'login' and restore_session(driver):
        driver.get(TICKETS_URL)
        state = wait.until(portal_state, message)
    if state == 'login':
        logging.info('Portal login required')
        login(driver)
    else:
        logging.info('Portal session is already authenticated; skipping login')
        save_session(driver)


def wait_for_element(driver, locator, timeout=30):
    wait = WebDriverWait(driver, timeout)
    try:
        element = wait.until(EC.visibility_of_element_located(locator))
        return element
    except UnexpectedAlertPresentException:
        try:
            WebDriverWait(driver, 10).until(EC.alert_is_present())
            alert = driver.switch_to.alert
            print(f"Unexpected alert: {alert.text}")
            alert.accept()
            time.sleep(2)  # give page a second to settle
            return wait.until(EC.visibility_of_element_located(locator))  # retry
        except NoAlertPresentException:
            print("Alert disappeared before handling.")
            return wait.until(EC.visibility_of_element_located(locator))
    except TimeoutException:
        print(f"Timeout waiting for element: {locator}")
        raise


def wait_with_keepalive(driver, seconds):
    """Keep the Grid session active without changing the portal during a pause."""
    deadline = time.monotonic() + seconds
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return
        time.sleep(min(60, remaining))
        # A session-scoped command resets the Grid node's inactivity timeout.
        _ = driver.current_url


def get_data(headless, debug):
    options = Options()
    options.add_argument("--disable-search-engine-choice-screen")
    # Disable notification pop-ups
    options.add_argument("--disable-notifications")

    if headless:
        options.add_argument('--headless=new')

    if debug:
        driver = webdriver.Chrome(options=options)
    else:
        host = os.getenv('HOST')
        driver = webdriver.Remote(command_executor=host, options=options)

    try:
        driver.maximize_window()
        print('webdriver ok')
        logging.info('webdriver ok')
        driver.implicitly_wait(3)

        ensure_logged_in(driver)
        
        prenest_loc = (By.CSS_SELECTOR, '#ticket-list > tbody > tr:nth-child(1) > td:nth-child(4) > form > input.anchor')
        prenest_ele = wait_for_element(driver, prenest_loc)
        prenest_ele.click()

        form_loc = (By.CLASS_NAME, 'customer-tokens')
        form_ele = wait_for_element(driver, form_loc)
        labels = form_ele.find_elements(By.TAG_NAME, 'label')
        labels_nr = len(labels)

        for i in range(labels_nr):
            
            j = 4 - i
            
            for _ in range(2):
                form_loc = (By.CLASS_NAME, 'customer-tokens')
                form_ele = wait_for_element(driver, form_loc)
                labels = form_ele.find_elements(By.TAG_NAME, 'label')
                labels[j].click()
                time.sleep(1)

                potvrdit_loc = (By.CSS_SELECTOR, '#my-tickets > main > div.customer-tokens > form > input.btn.btn-default.pull-right')
                potvrdit_ele = wait_for_element(driver, potvrdit_loc)
                potvrdit_ele.click()

                time.sleep(3)

                prenest_loc = (By.CSS_SELECTOR, '#ticket-list > tbody > tr:nth-child(1) > td:nth-child(4) > form > input.anchor')
                prenest_ele = wait_for_element(driver, prenest_loc)
                prenest_ele.click()

                time.sleep(3)

            form_ele = wait_for_element(driver, form_loc)
            items = form_ele.find_elements(By.TAG_NAME, 'em')
            print(f'round finished for item: {items[j].text}')
            logging.info(f'round finished for item: {items[j].text}')
            wait_with_keepalive(driver, 660)
    finally:
        try:
            driver.quit()
        except Exception:
            logging.warning('Failed to close WebDriver session', exc_info=True)


if __name__ == '__main__':

    DEBUG = False
    HEADLESS = False
    finished_ok = False

    load_dotenv()

    Path('./logs').mkdir(exist_ok=True)
    logfile = f'logs/dpmb{date.today()}.log'
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    handler = logging.FileHandler(logfile, 'a', 'utf-8')
    handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'))
    root_logger.addHandler(handler)

    print('program started')
    logging.info('program started')

    if DEBUG:
        get_data(HEADLESS, DEBUG)  # debug ON
    else:
        for i in range(3):
            try:
                get_data(HEADLESS, DEBUG)
                print('finished normally')
                logging.info('finished normally')
                finished_ok = True
                break
            except Exception as e:
                error_message = traceback.format_exc()
                print(f'Exception occured: {error_message}')
                logging.error(f'Exception occured: {error_message}')
                time.sleep(180)

        if not finished_ok:
            send_mail('salinkarta issue...', None)
