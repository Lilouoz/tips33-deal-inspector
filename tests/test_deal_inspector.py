import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/deal-inspector/scripts'))
from inspect_deals import inspect_offer

BASE = {'title':'Example', 'pay_now':'80.00', 'was':'100.00', 'currency':'USD', 'url':'https://example.com/item', 'shipping':5, 'tax':0, 'reference_verified':True}

class Tests(unittest.TestCase):
    def run_offer(self, **kw):
        return inspect_offer(dict(BASE, **kw))
    def test_normal(self):
        r=self.run_offer(); self.assertEqual(r['status'],'consistent'); self.assertEqual(r['landed_total'],'85.00'); self.assertEqual(r['verified_savings']['amount'],'20.00')
    def test_extreme_discount(self):
        r=self.run_offer(pay_now=39); self.assertIn('discount_above_60_percent_unverified',r['flags']); self.assertIsNone(r['verified_savings'])
    def test_boundary(self):
        self.assertEqual(self.run_offer(pay_now=40)['verified_savings']['percent'],'60.00')
    def test_unknown_reference(self):
        self.assertIsNone(self.run_offer(reference_verified=False)['verified_savings'])
    def test_inconsistent_amount(self):
        self.assertIn('inconsistent_savings_amount',self.run_offer(save=99)['flags'])
    def test_inconsistent_percent(self):
        self.assertIsNone(self.run_offer(save_pct=25)['verified_savings'])
    def test_missing_cost(self):
        self.assertIsNone(self.run_offer(shipping=None)['landed_total'])
    def test_negative_price(self):
        self.assertEqual(self.run_offer(pay_now=-1)['status'],'invalid')
    def test_invalid_nonfinite(self):
        self.assertEqual(self.run_offer(pay_now='NaN')['status'],'invalid')
    def test_invalid_url(self):
        self.assertEqual(self.run_offer(url='javascript:alert(1)')['status'],'invalid')
    def test_credentials(self):
        self.assertEqual(self.run_offer(url='https://user:pass@example.com')['status'],'invalid')
    def test_missing_currency(self):
        self.assertEqual(self.run_offer(currency=None)['status'],'invalid')
    def test_coupon(self):
        self.assertIn('coupon_not_verified',self.run_offer(coupon_code='SAVE')['flags'])
    def test_affiliate(self):
        self.assertIn('affiliate_disclosure_missing',self.run_offer(affiliate=True)['flags'])
    def test_bad_shape(self):
        self.assertEqual(inspect_offer(None)['status'],'invalid')
    def test_price_increase(self):
        self.assertIn('price_above_reference',self.run_offer(pay_now=120)['flags'])
    def test_zero_reference(self):
        self.assertIn('invalid_reference_price',self.run_offer(was=0)['flags'])
    def test_boolean_price(self):
        self.assertEqual(self.run_offer(pay_now=True)['status'],'invalid')

if __name__=='__main__': unittest.main()
