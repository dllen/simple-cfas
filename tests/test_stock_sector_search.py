import unittest
from unittest.mock import patch
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from demo import YFinanceClient, demo_stock_search


class TestYFinanceClient(unittest.TestCase):
    def test_get_summary_success(self):
        class FakeTicker:
            def __init__(self, symbol):
                self.info = {
                    'sector': 'Financial Services',
                    'regularMarketPrice': 100.0,
                    'regularMarketChangePercent': 1.23,
                    'marketCap': 1000000000,
                    'beta': 0.8,
                    'trailingPE': 12.5,
                    'profitMargins': 0.15
                }
                self.fast_info = { 'last_price': 100.0 }
        class FakeYF:
            def Ticker(self, symbol):
                return FakeTicker(symbol)
        client = YFinanceClient(yf_module=FakeYF())
        data = client.get_summary('000001.SZ')
        self.assertEqual(data['symbol'], '000001.SZ')
        self.assertEqual(data['sector'], 'Financial Services')
        self.assertEqual(data['regularMarketPrice'], 100.0)
        self.assertEqual(data['trailingPE'], 12.5)

    def test_get_summary_error(self):
        class BadYF:
            def Ticker(self, symbol):
                raise Exception('network')
        client = YFinanceClient(yf_module=BadYF())
        with self.assertRaises(RuntimeError):
            client.get_summary('000001.SZ')


class TestSectorSearch(unittest.TestCase):
    @patch.object(YFinanceClient, 'get_summary')
    def test_sector_filtering(self, mock_summary):
        def fake(symbol):
            return {
                'symbol': symbol,
                'sector': 'Financial Services' if symbol.endswith('.SZ') else 'Consumer Defensive',
                'regularMarketPrice': 10.0,
                'regularMarketChangePercent': 1.0,
                'marketCap': 100,
                'beta': 1.0,
                'trailingPE': 10.0,
                'profitMargins': 0.1,
            }
        mock_summary.side_effect = fake
        res = demo_stock_search('Financial Services')
        self.assertGreaterEqual(res['summary']['count'], 1)
        for item in res['items']:
            self.assertEqual(item['sector'], 'Financial Services')

    @patch.object(YFinanceClient, 'get_summary')
    def test_error_handling(self, mock_summary):
        mock_summary.side_effect = RuntimeError('bad')
        res = demo_stock_search('Technology')
        self.assertEqual(res['summary']['count'], 0)


if __name__ == '__main__':
    unittest.main()