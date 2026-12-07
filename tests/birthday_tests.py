import logging
from pathlib import Path
import sys
import unittest
from zoneinfo import ZoneInfo

PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from cogs.autocalendar import AutoCalendar, DEFAULT_TIMEZONE, get_next_date, get_timezone, is_valid_timezone


class BirthdayTimezoneTests(unittest.TestCase):
    def test_default_timezone(self):
        self.assertEqual(DEFAULT_TIMEZONE, 'GMT')
        self.assertEqual(get_timezone().key, 'GMT')

    def test_valid_timezone(self):
        self.assertTrue(is_valid_timezone('Europe/Berlin'))
        self.assertEqual(get_timezone('Europe/Berlin'), ZoneInfo('Europe/Berlin'))

    def test_invalid_timezone_falls_back_to_gmt(self):
        self.assertFalse(is_valid_timezone('Not/A_Timezone'))
        self.assertFalse(is_valid_timezone('/etc/passwd'))
        self.assertEqual(get_timezone('Not/A_Timezone').key, DEFAULT_TIMEZONE)

    def test_next_date_is_timezone_aware(self):
        birthday = get_next_date(1, 1, 'America/New_York')
        self.assertEqual(birthday.tzinfo, ZoneInfo('America/New_York'))


class BirthdayDeletionTests(unittest.TestCase):
    def setUp(self):
        self.calendar = object.__new__(AutoCalendar)
        self.calendar.caches = {
            'birthdays': [
                [1, 2, 'First User', 123, DEFAULT_TIMEZONE],
                [3, 4, 'Second User', 456, DEFAULT_TIMEZONE],
            ]
        }
        self.calendar.logger = logging.getLogger(__name__)

    def test_delete_birthday_removes_only_matching_user(self):
        self.assertTrue(self.calendar.delete_birthday(123))
        self.assertEqual(
            [[3, 4, 'Second User', 456, DEFAULT_TIMEZONE]],
            self.calendar.caches['birthdays'])

    def test_delete_birthday_returns_false_when_not_registered(self):
        birthdays = list(self.calendar.caches['birthdays'])
        self.assertFalse(self.calendar.delete_birthday(789))
        self.assertEqual(birthdays, self.calendar.caches['birthdays'])


if __name__ == '__main__':
    unittest.main()
