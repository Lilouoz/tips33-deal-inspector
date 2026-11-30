# TIPS33 Deal Inspector

An offline, dependency-free Python validator for shopping offers supplied by AI agents, APIs or users. It flags inconsistent discounts, missing delivery costs, unverified coupons and absent affiliate disclosures without following merchant links.

## Quick start

Requires Python 3.10+; no credentials, account or network access.

```sh
python3 skills/deal-inspector/scripts/inspect_deals.py examples/offers.json
python3 -m unittest discover -s tests -v
```

The included Agent Skill can also be loaded by compatible skill runtimes. See [SKILL.md](skills/deal-inspector/SKILL.md).

## Input

Supply a JSON array of offers or an object containing `deals`. `pay_now`, `currency` (three uppercase letters) and an HTTPS `url` are required for a valid result. Optional fields: `title`, `was`, `save`, `save_pct`, `reference_verified`, `shipping`, `tax`, `coupon_code`, `coupon_verified`, `affiliate`, `affiliate_disclosure`. Use explicit zero for confirmed free delivery or tax; omit unknown values. All money amounts should be denominated in the same currency. Use decimal strings for prices when possible. The current formatter uses two decimal places; it does not implement currency-specific minor units or FX conversion.

## Output

Each offer receives `consistent`, `review` or `invalid`, a list of flags, and when supported by the input, calculated savings and a landed total. The savings field depends on the caller's explicit `reference_verified` assertion; the tool does not independently verify it. Discounts above 60% are flagged under a conservative heuristic, not a legal rule. Compare totals only for equivalent items and currencies.

The inspector does not verify merchants, live prices, historical price claims, coupon validity, or legal compliance. It does not open URLs, make purchases, or transmit personal data. Affiliate disclosures must remain visible when applicable.

## Contributing

Bug reports, reproducible examples and test-backed improvements are welcome. Use synthetic data with no personal information, credentials or private merchant feeds. Run the tests before submitting a pull request. Disclose AI-assisted work as appropriate and review changes before submission.

Related project: [TIPS33 Skills](https://github.com/inf-opc/tips33-skills).

## License

MIT. See [LICENSE](LICENSE).
