import unittest
from unittest.mock import MagicMock, patch

from selenium.common.exceptions import InvalidSessionIdException, TimeoutException

import dpmb


class Clock:
    def __init__(self):
        self.now = 0

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class IdleSession:
    """Model a Grid node that removes a session after 300 idle seconds."""

    def __init__(self, clock, command_duration=0):
        self.clock = clock
        self.last_command = clock.now
        self.command_duration = command_duration
        self.idle_gaps = []

    @property
    def current_url(self):
        idle = self.clock.now - self.last_command
        if idle >= 300:
            raise InvalidSessionIdException('Session expired')
        self.idle_gaps.append(idle)
        self.clock.sleep(self.command_duration)
        self.last_command = self.clock.now
        return 'https://example.test/tickets'


class KeepaliveTests(unittest.TestCase):
    def test_idle_session_expires_during_original_pause(self):
        clock = Clock()
        driver = IdleSession(clock)
        clock.sleep(660)
        with self.assertRaises(InvalidSessionIdException):
            _ = driver.current_url

    def test_full_pause_keeps_session_alive(self):
        clock = Clock()
        driver = IdleSession(clock)
        with patch.object(dpmb.time, 'monotonic', clock.monotonic), \
                patch.object(dpmb.time, 'sleep', clock.sleep):
            dpmb.wait_with_keepalive(driver, 660)
        self.assertEqual(clock.now, 660)
        self.assertTrue(driver.idle_gaps)
        self.assertLessEqual(max(driver.idle_gaps), 60)
        self.assertEqual(driver.current_url, 'https://example.test/tickets')

    def test_partial_interval_accounts_for_command_time(self):
        clock = Clock()
        driver = IdleSession(clock, command_duration=2)
        with patch.object(dpmb.time, 'monotonic', clock.monotonic), \
                patch.object(dpmb.time, 'sleep', clock.sleep):
            dpmb.wait_with_keepalive(driver, 125)
        # A final command may extend the deadline by its own duration only.
        self.assertGreaterEqual(clock.now, 125)
        self.assertLessEqual(clock.now, 127)
        self.assertLessEqual(max(driver.idle_gaps), 60)


class SessionLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.driver = MagicMock()
        self.form = MagicMock()
        self.form.find_elements.return_value = [MagicMock(), MagicMock()]
        self.start_patch('webdriver.Remote', return_value=self.driver)
        self.start_patch('webdriver.Chrome', return_value=self.driver)
        self.authentication = self.start_patch('ensure_logged_in')
        self.wait = self.start_patch('wait_for_element', return_value=self.form)
        self.keepalive = self.start_patch('wait_with_keepalive')
        self.start_patch('time.sleep')

    def start_patch(self, name, **kwargs):
        patcher = patch('dpmb.' + name, **kwargs)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def test_success_preserves_each_item_pause_and_closes_session(self):
        for debug in (False, True):
            with self.subTest(debug=debug):
                self.driver.reset_mock()
                self.keepalive.reset_mock()
                dpmb.get_data(headless=True, debug=debug)
                self.assertEqual(self.keepalive.call_count, 2)
                self.keepalive.assert_called_with(self.driver, 660)
                self.driver.quit.assert_called_once_with()

    def test_setup_failure_closes_session_and_propagates(self):
        error = RuntimeError('Maximize failed')
        self.driver.maximize_window.side_effect = error
        with self.assertRaises(RuntimeError) as caught:
            dpmb.get_data(headless=False, debug=False)
        self.assertIs(caught.exception, error)
        self.driver.quit.assert_called_once_with()

    def test_authentication_failure_closes_session_without_transfer(self):
        self.authentication.side_effect = TimeoutException('Login was rejected')
        with self.assertRaises(TimeoutException):
            dpmb.get_data(headless=False, debug=False)
        self.wait.assert_not_called()
        self.driver.quit.assert_called_once_with()

    def test_session_loss_reaches_retry_without_cleanup_masking_error(self):
        error = InvalidSessionIdException('Session lost during pause')
        self.keepalive.side_effect = error
        self.driver.quit.side_effect = InvalidSessionIdException('Already closed')
        with self.assertLogs(level='WARNING') as logs:
            with self.assertRaises(InvalidSessionIdException) as caught:
                dpmb.get_data(headless=False, debug=False)
        self.assertIs(caught.exception, error)
        self.driver.quit.assert_called_once_with()
        self.assertEqual(self.keepalive.call_count, 1)
        self.assertIn('Failed to close WebDriver session', logs.output[0])


if __name__ == '__main__':
    unittest.main()
