import json
import os
import stat
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from selenium.common.exceptions import InvalidSessionIdException, TimeoutException

import browser_session
import dpmb


class PortalBrowser:
    """An offline portal accepting one cookie as an authenticated session."""

    def __init__(self):
        self.current_url = browser_session.PORTAL_ORIGIN
        self.cookies = []
        self.local_storage = {}
        self.session_storage = {}
        self.authenticated = False
        self.visited = []

    def get(self, url):
        self.visited.append(url)
        self.current_url = url
        self.authenticated = any(
            cookie['name'] == 'session' and cookie['value'] == 'valid'
            for cookie in self.cookies
        )

    def add_cookie(self, cookie):
        self.cookies.append(cookie)

    def get_cookies(self):
        return self.cookies

    def execute_script(self, script, *args):
        if script == browser_session.READ_STORAGE:
            return {
                'local_storage': self.local_storage.copy(),
                'session_storage': self.session_storage.copy(),
            }
        if script == browser_session.RESTORE_STORAGE:
            self.local_storage.update(args[0])
            self.session_storage.update(args[1])
            return
        raise AssertionError('Unexpected script')

    def find_elements(self, *locator):
        visible = (
            locator == dpmb.TICKETS_LOCATOR and self.authenticated
        ) or (locator == dpmb.LOGIN_LOCATOR and not self.authenticated)
        return [MagicMock(is_displayed=lambda: True)] if visible else []


class BrowserSessionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'state/session.json'
        environment = patch.dict(os.environ, {
            'SESSION_FILE': str(self.path),
            'NAME': 'test@example.test',
        })
        environment.start()
        self.addCleanup(environment.stop)
        login_patch = patch('dpmb.login', side_effect=self.login_and_save)
        self.login = login_patch.start()
        self.addCleanup(login_patch.stop)
        wait_patch = patch('dpmb.wait_for_element', side_effect=self.require_tickets)
        self.wait = wait_patch.start()
        self.addCleanup(wait_patch.stop)

    @staticmethod
    def authenticate(driver):
        driver.cookies = [{
            'name': 'session', 'value': 'valid', 'domain': 'www.brnoid.cz',
            'path': '/', 'secure': True, 'httpOnly': True,
        }]
        driver.local_storage['preference'] = 'saved'
        driver.session_storage['token'] = 'saved'
        driver.get(browser_session.TICKETS_URL)
        return driver

    @staticmethod
    def require_tickets(driver, locator):
        if not driver.authenticated or locator != dpmb.TICKETS_LOCATOR:
            raise TimeoutException('Login was rejected')
        return MagicMock()

    def login_and_save(self, driver):
        self.authenticate(driver)
        self.require_tickets(driver, dpmb.TICKETS_LOCATOR)
        browser_session.save_session(driver)
        return driver

    def test_first_login_and_next_browser_reuses_all_state(self):
        first = PortalBrowser()
        dpmb.ensure_logged_in(first)
        self.login.assert_called_once_with(first)
        self.assertTrue(self.path.is_file())
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

        second = PortalBrowser()
        dpmb.ensure_logged_in(second)
        self.assertEqual(self.login.call_count, 1)
        self.assertTrue(second.authenticated)
        self.assertEqual(second.local_storage, first.local_storage)
        self.assertEqual(second.session_storage, first.session_storage)
        self.assertEqual(second.visited, [
            browser_session.TICKETS_URL, browser_session.TICKETS_URL,
        ])

    def test_already_authenticated_browser_skips_login_and_refreshes_snapshot(self):
        driver = PortalBrowser()
        self.authenticate(driver)
        dpmb.ensure_logged_in(driver)
        self.login.assert_not_called()
        driver.local_storage['preference'] = 'updated'
        dpmb.ensure_logged_in(driver)
        saved = json.loads(self.path.read_text())
        self.assertEqual(saved['local_storage']['preference'], 'updated')
        self.assertEqual(saved['cookies'], driver.cookies)

    def test_expired_or_revoked_session_falls_back_to_login(self):
        for expired in (False, True):
            with self.subTest(expired=expired):
                self.login.reset_mock()
                previous = PortalBrowser()
                self.authenticate(previous)
                if expired:
                    previous.cookies[0]['expiry'] = int(time.time()) - 10
                else:
                    previous.cookies[0]['value'] = 'revoked'
                browser_session.save_session(previous)
                driver = PortalBrowser()
                dpmb.ensure_logged_in(driver)
                self.login.assert_called_once_with(driver)
                self.assertEqual(json.loads(self.path.read_text())['cookies'], driver.cookies)

    def test_corrupt_or_other_account_state_falls_back_to_login(self):
        previous = PortalBrowser()
        self.authenticate(previous)
        browser_session.save_session(previous)
        state = json.loads(self.path.read_text())
        state['account'] = 'another@example.test'
        for invalid in ('not json', json.dumps(state), '{"version": 2}', '[]'):
            with self.subTest(invalid=invalid):
                self.path.write_text(invalid)
                self.login.reset_mock()
                driver = PortalBrowser()
                with self.assertLogs(level='WARNING'):
                    dpmb.ensure_logged_in(driver)
                self.login.assert_called_once_with(driver)

    def test_rejected_login_does_not_replace_saved_state(self):
        previous = PortalBrowser()
        self.authenticate(previous)
        previous.cookies[0]['value'] = 'revoked'
        browser_session.save_session(previous)
        before = self.path.read_bytes()
        self.login.side_effect = TimeoutException('Login was rejected')
        with self.assertRaises(TimeoutException):
            dpmb.ensure_logged_in(PortalBrowser())
        self.assertEqual(self.path.read_bytes(), before)

    def test_failed_atomic_save_preserves_previous_snapshot(self):
        driver = PortalBrowser()
        self.authenticate(driver)
        browser_session.save_session(driver)
        before = self.path.read_bytes()
        driver.local_storage['preference'] = 'changed'
        with patch.object(browser_session.os, 'replace', side_effect=OSError), \
                self.assertLogs(level='WARNING'):
            browser_session.save_session(driver)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_wrong_origin_cannot_receive_saved_state(self):
        driver = PortalBrowser()
        self.authenticate(driver)
        browser_session.save_session(driver)
        driver.current_url = 'https://other.example.test/'
        with self.assertRaises(RuntimeError):
            browser_session.restore_session(driver)

    def test_session_loss_is_not_silently_treated_as_cookie_rejection(self):
        driver = PortalBrowser()
        self.authenticate(driver)
        browser_session.save_session(driver)
        driver.add_cookie = MagicMock(side_effect=InvalidSessionIdException)
        with self.assertRaises(InvalidSessionIdException):
            browser_session.restore_session(driver)


class LoginSaveTimingTests(unittest.TestCase):
    def test_login_saves_immediately_after_confirmation(self):
        driver = MagicMock()
        events = []

        def find_element(browser, locator):
            events.append(locator)
            return MagicMock()

        with patch('dpmb.wait_for_element', side_effect=find_element), \
                patch('dpmb.time.sleep'), \
                patch('dpmb.save_session', side_effect=lambda browser: events.append('save')) as save:
            self.assertIs(dpmb.login(driver), driver)
        self.assertEqual(events[-2:], [dpmb.TICKETS_LOCATOR, 'save'])
        save.assert_called_once_with(driver)

    def test_login_does_not_save_when_confirmation_fails(self):
        def find_element(browser, locator):
            if locator == dpmb.TICKETS_LOCATOR:
                raise TimeoutException('Login was rejected')
            return MagicMock()

        with patch('dpmb.wait_for_element', side_effect=find_element), \
                patch('dpmb.time.sleep'), patch('dpmb.save_session') as save:
            with self.assertRaises(TimeoutException):
                dpmb.login(MagicMock())
        save.assert_not_called()


if __name__ == '__main__':
    unittest.main()
