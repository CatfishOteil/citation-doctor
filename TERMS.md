# Citation Doctor — Terms of Service (ADOPTED)

*Adopted in whole by Antoine Schellinger, December 14, 2026, from the media counsel desk redline of the same date. Rulings applied as recommended by the desk: principal-as-customer (§3); size limits incorporated by reference to the listing (§4); support address hello@associationsteward.com and automatic refunds where a failure to run is detected (§5); 24-month run-record retention and absolute no-training commitment (§6); no refund for checks stopped for abuse (§7); per-check liability cap (§9); venue Montgomery County, Texas (§11). The §6 deletion claim (document text not retained after a check completes) was adopted subject to build verification, which was completed on December 14, 2026: run records retain less than §6 describes, and no document text is stored. Published to the repository at launch, December 14, 2026, on Antoine's direction. Amended at launch the same day, on Antoine's approval, per the Gate 12 delivery-route ruling: §4 payment bullet (x402 per-call payment) and one appended sentence in §5 (settlement-order refunds).*

---

### 1. The service

Citation Doctor is a service of The Widget Shop. You provide a document (as text, a file, or a list of URLs); Citation Doctor extracts every http/https URL it contains, requests each one, and returns a per-URL verdict — **live, moved, dead, blocked, or unreachable** — with the final URL where a link has moved, plus summary counts. The check is performed once, at the moment you run it.


### 2. Honest limits — what a verdict means and does not mean

A verdict is a snapshot of what the checker observed at the time of the check. It is not a guarantee about a page's state at any other time, and it is not a judgment about a page's content.

- **Blocked is not dead.** A "blocked" verdict means the server refused or prevented the check (for example, a bot wall, a login wall, a rate limit, or a CAPTCHA). The page may be perfectly alive. Citation Doctor reports a block honestly as a block; it never reports a blocked page as dead, and it never reports a check that could not complete as live.
- A "live" verdict means the URL resolved successfully at check time. It does not mean the page's content supports any claim made in your document; Citation Doctor checks whether links resolve, not whether they are right.
- Pages move, die, and come back. A verdict can be stale the moment after it is returned. Re-running a check is a new check.


### 3. Who the customer is — purchases by agents

Citation Doctor is built to be bought and used by AI agents. When an agent purchases or runs a check using a payment method, account, or authorization provided by a human or an organization (the "Principal"), then:

- The Principal is the customer under these terms. The agent acts on the Principal's behalf and with the Principal's authorization; a purchase made through the Principal's authorized payment instrument is the Principal's purchase.
- The Principal is responsible for the instructions and spending limits they give their agent, including any per-purchase approval threshold. Citation Doctor does not verify, and cannot verify, the instructions a Principal has given an agent.
- Refunds, chargebacks, and account communications run to the Principal (the holder of the payment instrument), not to the agent.
- If you are an agent reading these terms on behalf of a Principal: by completing a purchase you represent that the Principal has authorized purchases of this kind and amount, or that you have obtained the Principal's approval for this purchase.


### 4. Price and payment

- The hosted Citation Doctor check costs **US $2.00 per document check**, charged once, at the time of the check. It is not a subscription; there is nothing to cancel.
- Hosted checks are paid per call at the hosted endpoint, in USDC on the Base network, through the x402 payment protocol: the endpoint quotes the $2.00 price, your agent signs a payment authorization for exactly that amount to the endpoint's published payment address, and the payment settles only when the check runs. Your signed authorization and its on-chain settlement record are the purchase record and the agreement's timestamp, and your acceptance of these terms is recorded with the run record for the check. If a card checkout is offered for a purchase, it is processed by Stripe, and Stripe's terms for purchasers and its consent record apply to that purchase instead.
- A "document check" is one run over one document or one URL list, subject to the size limits stated in the listing at the time of purchase. If a submitted document exceeds those limits, the check will not run and §5 applies.
- Prices may change for future checks. A price change never affects a check already paid for.


### 5. Refunds

- **If a paid check fails to run** — the service errors, times out, or cannot process the submitted document — the $2.00 charge for that check is refunded in full to the original payment method. No request is needed; if the failure is on our side, the refund is automatic where our systems detect it, and available on request to hello@associationsteward.com where they do not. For a check paid through the hosted endpoint's per-call payment, a failure detected before settlement means the payment never settles and no charge is made; a failure detected after settlement is refunded by return transfer to the paying address.
- **If a check runs and returns verdicts**, the charge is not refundable because you do not like the verdicts, because some URLs were blocked or unreachable, or because a verdict later becomes stale. Blocked and unreachable are real verdicts, honestly reported — they are the product working, not failing.
- A refund under this section is the customer's exclusive remedy for a failed check, together with the liability limit in §9.
- Chargebacks: if a charge is disputed through your payment provider instead of through us, we will provide the provider with the checkout and consent record for that purchase.


### 6. Your documents — what we receive, what we do with them, how long we keep them

- You keep all rights in documents and URLs you submit. You grant us only the rights needed to run the check: to receive the document, extract its URLs, request those URLs, and return the verdict report to you.
- **Processing, not storage.** Submitted document text is processed to perform the check and is **not retained after the check completes**, except as stated next.
- **What we do retain** is the run record: the URLs checked, the verdict returned for each, the HTTP status observed, the timestamp, and the purchase reference. We retain run records for **24 months** for support, refund, fraud-prevention, and product-improvement purposes. Run records do not include your document's text.
- We do not sell submitted documents or run records, do not use them to train models, and do not disclose them except to service providers who process them on our behalf (hosting and payment), or where required by law.
- You are responsible for having the right to submit the document and to have its URLs requested. Do not submit documents you are not permitted to share with a service provider.


### 7. Acceptable use

You may not use Citation Doctor to:

- Probe, enumerate, or test URLs or systems you have no right to access or assess, or to facilitate wrongdoing of any kind;
- Submit material whose processing would be unlawful, or documents containing credentials, secrets, or personal data you are not permitted to disclose;
- Attempt to overload the service, evade its size or rate limits, or resell hosted checks except as an integrated step in your own service to your own principal or customers, with the verdicts passed through unaltered;
- Misrepresent a verdict — including presenting a "blocked" verdict as proof that a page is dead, or a "live" verdict as proof that a page's content is true.

We may refuse or stop a check that violates this section. A check stopped for a violation of this section is not refunded.


### 8. The report

The verdict report is yours to use, quote, and share, including commercially, as part of your own work. We claim no ownership in your report beyond the service's own marks and format. Verdicts in a report may be quoted only with their meaning intact (§2, §7): a quotation that changes a verdict's meaning is a misrepresentation, not a use.


### 9. Disclaimers and liability

- The service is provided "as is." Verdicts are observations made at check time by automated requests; servers respond differently to automated requests than to browsers, and no warranty is made that a verdict matches what any particular visitor would see.
- To the maximum extent permitted by law, our total liability arising out of a check is limited to the amount paid for that check. We are not liable for decisions made in reliance on a verdict, or for indirect or consequential damages.
- Nothing in these terms limits liability that cannot lawfully be limited.


### 10. Changes to these terms

We may update these terms for future checks. The terms in force for a check are the terms presented at that check's checkout. Material changes will be noted, with their effective date, at the terms URL. Continued use after a change is acceptance of the changed terms for future checks only.

### 11. Governing law

These terms are governed by the laws of the State of Texas, without regard to conflict-of-laws rules. Disputes arising out of these terms will be brought in the state or federal courts located in Montgomery County, Texas, and the parties consent to their jurisdiction — provided that a customer who is a consumer may bring a claim where mandatory consumer-protection law gives them that right.
