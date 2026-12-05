"""Persist Brno iD browser state on the machine running the Python script."""

import json
import logging
import os
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from selenium.common.exceptions import (
    InvalidArgumentException,
    InvalidCookieDomainException,
    JavascriptException,
    UnableToSetCookieException,
)


PORTAL_ORIGIN = 'https://www.brnoid.cz'
TICKETS_URL = PORTAL_ORIGIN + '/cs/moje-jizdenky?from=idsjmk'
DEFAULT_SESSION_FILE = Path(__file__).resolve().parent / '.state/brnoid-session.json'

READ_STORAGE = """
return {
    local_storage: Object.assign({}, window.localStorage),
    session_storage: Object.assign({}, window.sessionStorage)
};
"""
RESTORE_STORAGE = """
for (const [key, value] of Object.entries(arguments[0])) {
    window.localStorage.setItem(key, value);
}
for (const [key, value] of Object.entries(arguments[1])) {
    window.sessionStorage.setItem(key, value);
}
"""


def session_file():
    return Path(os.getenv('SESSION_FILE') or DEFAULT_SESSION_FILE).expanduser()


def require_portal_origin(driver):
    url = urlsplit(driver.current_url)
    if (url.scheme, url.netloc) != ('https', 'www.brnoid.cz'):
        raise RuntimeError('Browser session state requires the Brno iD origin')


def validate_state(state):
    if not isinstance(state, dict) or state.get('version') != 1:
        raise ValueError('Unsupported browser session format')
    if state.get('origin') != PORTAL_ORIGIN:
        raise ValueError('Browser session belongs to another origin')
    if state.get('account') != os.getenv('NAME'):
        raise ValueError('Browser session belongs to another account')
    cookies = state.get('cookies')
    if not isinstance(cookies, list):
        raise ValueError('Invalid cookies')
    for cookie in cookies:
        if not isinstance(cookie, dict) or any(
            not isinstance(cookie.get(key), str) for key in ('name', 'value')
        ):
            raise ValueError('Invalid cookie')
        if 'expiry' in cookie and not isinstance(cookie['expiry'], int):
            raise ValueError('Invalid cookie expiry')
    for key in ('local_storage', 'session_storage'):
        storage = state.get(key)
        if not isinstance(storage, dict) or any(
            not isinstance(k, str) or not isinstance(v, str)
            for k, v in storage.items()
        ):
            raise ValueError('Invalid browser storage')


def restore_session(driver):
    path = session_file()
    try:
        state = json.loads(path.read_text(encoding='utf-8'))
        validate_state(state)
    except FileNotFoundError:
        return False
    except (OSError, ValueError):
        logging.warning('Saved browser session unavailable or incompatible; checking portal login')
        return False

    # Selenium requires navigation to the cookie's domain before adding cookies.
    require_portal_origin(driver)
    for cookie in state['cookies']:
        if cookie.get('expiry', float('inf')) <= time.time():
            continue
        try:
            driver.add_cookie(cookie)
        except (InvalidArgumentException, InvalidCookieDomainException, UnableToSetCookieException):
            logging.warning('Skipped a browser cookie rejected by WebDriver')
    try:
        driver.execute_script(RESTORE_STORAGE, state['local_storage'], state['session_storage'])
    except JavascriptException:
        logging.warning('Could not restore browser storage; checking portal login with cookies')
    logging.info('Restored saved browser session')
    return True


def save_session(driver):
    require_portal_origin(driver)
    try:
        storage = driver.execute_script(READ_STORAGE)
    except JavascriptException:
        logging.warning('Browser storage unavailable; saving cookies only')
        storage = {'local_storage': {}, 'session_storage': {}}
    state = {
        'version': 1,
        'origin': PORTAL_ORIGIN,
        'account': os.getenv('NAME'),
        'cookies': driver.get_cookies(),
        **storage,
    }
    path = session_file()
    temporary_path = None
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        # A temporary file has mode 0600; replacement also keeps previous state
        # intact if writing fails before the new snapshot is complete.
        with tempfile.NamedTemporaryFile(
            mode='w', encoding='utf-8', dir=path.parent, delete=False
        ) as snapshot:
            temporary_path = Path(snapshot.name)
            json.dump(state, snapshot)
        os.replace(temporary_path, path)
    except OSError:
        logging.warning('Could not save browser session to %s', path)
        return
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    logging.info('Saved browser session to %s', path)
