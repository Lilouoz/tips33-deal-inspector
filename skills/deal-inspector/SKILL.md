---
name: deal-inspector
description: Check supplied shopping offers for price inconsistencies, unverified discounts, missing delivery costs and affiliate disclosures before recommending a purchase.
---

# Deal Inspector

Inspect offers already returned by a shopping tool or provided by a user. This skill works offline and does not fetch product pages or follow affiliate links.

1. Save supplied offers as a JSON array or `{"deals": [...]}`. Preserve the original prices, currency, URL and any explicit verification metadata. Do not invent missing fields or mark reference prices or coupons as verified without evidence.
2. Run `python3 scripts/inspect_deals.py offers.json` from the skill directory, or use the same validation rules manually if execution is unavailable.
3. Exclude invalid offers. Explain review flags and do not represent unverified discounts as confirmed savings. Unknown shipping or taxes must remain unknown. Compare totals only in the same currency and when the costs cover the same items.
4. Return the original merchant URLs unchanged and disclose affiliate links where applicable. Never make a purchase automatically.

A consistent result means the supplied fields pass the local rules; it does not authenticate the merchant, validate live prices, establish statutory price compliance, or verify historical discounts. The 60% threshold is a conservative TIPS33 heuristic, not a legal standard.
