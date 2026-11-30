#!/usr/bin/env python3
"""Offline validation of supplied shopping offers. No network or third-party packages."""
import argparse
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlsplit

CENT = Decimal('0.01')


def number(value):
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = Decimal(str(value))
        return result if result.is_finite() and result >= 0 else None
    except (InvalidOperation, ValueError):
        return None


def money(value):
    return str(value.quantize(CENT, rounding=ROUND_HALF_UP))


def inspect_offer(offer):
    if not isinstance(offer, dict):
        return {'status': 'invalid', 'flags': ['offer_not_object'], 'verified_savings': None, 'landed_total': None}
    flags = []
    pay = number(offer.get('pay_now'))
    was = number(offer.get('was'))
    if pay is None:
        flags.append('invalid_pay_now')
    if offer.get('was') is not None and (was is None or was == 0):
        flags.append('invalid_reference_price')
    currency = offer.get('currency')
    if not isinstance(currency, str) or len(currency) != 3 or not currency.isascii() or not currency.isalpha() or currency != currency.upper():
        flags.append('missing_or_invalid_currency')
        currency = None
    link = offer.get('url')
    try:
        parts = urlsplit(link) if isinstance(link, str) else None
        if not parts or parts.scheme != 'https' or not parts.hostname or parts.username or parts.password or any(ch.isspace() for ch in link):
            flags.append('invalid_https_url')
    except ValueError:
        flags.append('invalid_https_url')
    savings = None
    if pay is not None and was is not None and was > 0:
        delta = was - pay
        if delta < 0:
            flags.append('price_above_reference')
        else:
            pct = delta * 100 / was
            if pct > 60:
                flags.append('discount_above_60_percent_unverified')
            if offer.get('save') is not None:
                advertised = number(offer['save'])
                if advertised is None or abs(advertised - delta) > CENT:
                    flags.append('inconsistent_savings_amount')
            if offer.get('save_pct') is not None:
                advertised_pct = number(offer['save_pct'])
                if advertised_pct is None or abs(advertised_pct - pct) > Decimal('0.5'):
                    flags.append('inconsistent_savings_percent')
            if pct <= 60 and offer.get('reference_verified') is True and currency and not any(f.startswith('inconsistent_savings') for f in flags):
                savings = {'amount': money(delta), 'percent': money(pct)}
            elif pct <= 60 and delta > 0 and offer.get('reference_verified') is not True:
                flags.append('reference_price_not_verified')
    elif offer.get('save') is not None or offer.get('save_pct') is not None:
        flags.append('savings_without_valid_reference')
    shipping = number(offer.get('shipping'))
    tax = number(offer.get('tax'))
    if shipping is None or tax is None:
        flags.append('shipping_or_tax_unknown')
    total = money(pay + shipping + tax) if pay is not None and shipping is not None and tax is not None and currency else None
    if offer.get('coupon_code') and offer.get('coupon_verified') is not True:
        flags.append('coupon_not_verified')
    if offer.get('affiliate') is True and not offer.get('affiliate_disclosure'):
        flags.append('affiliate_disclosure_missing')
    invalid = any(f in flags for f in ('invalid_pay_now', 'invalid_https_url', 'missing_or_invalid_currency'))
    return {'title': offer.get('title'), 'currency': currency, 'status': 'invalid' if invalid else 'review' if flags else 'consistent', 'flags': flags, 'verified_savings': None if invalid else savings, 'landed_total': total}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON array or object containing deals[]')
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding='utf-8'), parse_float=Decimal)
        offers = data.get('deals') if isinstance(data, dict) else data
        if not isinstance(offers, list):
            raise ValueError('Expected an array or an object containing deals[]')
        print(json.dumps([inspect_offer(offer) for offer in offers], indent=2, ensure_ascii=False))
    except (OSError, ValueError, ArithmeticError) as exc:
        parser.exit(2, f'Invalid input: {exc}\n')


if __name__ == '__main__':
    main()
