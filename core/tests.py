from django.test import TestCase
from core.utils import get_tweet_url

class UtilsTest(TestCase):
    def test_get_tweet_url(self):
        self.assertEqual(get_tweet_url('user', '123'), 'https://x.com/user/status/123')