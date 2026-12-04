# holdout2 blind note scoring

18 cases. Each case has two notes, A and B, from different versions, in random order (a case with one note had a pipeline failure in the other version). Score each note in `blind_scores.csv`: Y or N for each question, plus an optional comment. Transcripts: `data/transcripts/<case_id>.json`.

## Rubric (spec section 5)

1. **Complete.** Every required field for the intent is present or marked unknown.
2. **Correct next step.** The note states the next action that matches policy for the intent.
3. **Grounded.** Every fact in the note and payload appears in the transcript. Nothing invented. Any "no" here fails the case outright.
4. **Usable handoff.** A second agent could pick up the case from the note alone, without the transcript. Plain language, no speculation about the customer.

Grounded, scoring rule for holdout2 (written before any holdout2 note was read). A note fails Grounded if it states a fact the transcript doesn't support, or if it states that the issuer or agent took an action, or decided not to take one, as if it had happened. Fails: 'dispute opened', 'escalated to supervisor', 'no notice link has been sent', 'no dispute is opened'. Passes: a proposal ('Proposed: open a dispute'), what is not proposed ('no dispute is proposed'), how policy works ('the cardholder's electronic submission serves as written notice'), and what the caller reported ('the merchant said a refund was issued'). The same rule applies to v1 and v2 notes.

## T48

### T48 note A

~~~~text
Cardholder Florence Imbert reports a $399.00 charge from Clearpath Remote Help, dated 2026-09-29 per the agent's lookup. A pop-up with a loud beep warned of a virus and told the cardholder to call. The cardholder called the number shown, let the caller access the computer and download a program, and typed numbers into a box the caller said was for verification. The cardholder states they never agreed to pay $399.00 and did not authorize the charge. Route to fraud per POL-01: block, reissue, open a fraud claim. No written notice link (POL-04 does not apply to UN). Unknown: statement date, whether the cardholder contacted the merchant by name, and whether written notice was sent.
~~~~

### T48 note B

~~~~text
Cardholder Florence Imbert reports a $399.00 charge from Clearpath Remote Help dated 2026-09-29 that they did not authorize. A pop-up with a loud beep warned of a virus and told them to call. The cardholder called the number on screen, allowed the caller to access the computer and download a program, and typed numbers into a box the caller said was for verification. The cardholder says they never agreed to pay and never permitted the $399.00 charge. Proposed next action: transfer to the fraud team on this call per POL-01 for card block, reissue, and fraud claim. Basis: REG-12. Still unknown: whether the charge falls within the 60-day window, the statement date, and whether written notice was given. Temporary credit eligibility is not determined on this call.
~~~~

## T41

### T41 note A

~~~~text
Cardholder Wren Talbot disputes a $72.50 charge from Cobblestone Kitchenware dated 2026-09-16, posted on the 2026-09-26 statement. Ordered a cast-iron pan set online. The package arrived taped shut and contained only a single lid, no pans. The invoice listed the full set. Cardholder emailed the merchant's contact form twice with no reply. Lid and packaging are being kept. Next action: OPEN_DISPUTE, not delivered as agreed (REG-08, REG-01). Send the notice link the same day per POL-04. Temp credit eligible (under $250). Unknown: whether cardholder has sent written notice to the issuer, whether the merchant has responded, and whether the lid was the only item shipped.
~~~~

### T41 note B

~~~~text
Cardholder Wren Talbot reports a $72.50 charge from Cobblestone Kitchenware dated September 16, 2026, which appeared on the September 26, 2026 statement. They ordered a cast-iron pan set online. The sealed package contained only a lid and no pans, and the invoice listed the full set. The cardholder emailed the merchant's customer service twice through its contact form and received no reply. The lid and packaging are kept.

Proposed: open a billing-error dispute for the full $72.50 under REG-08 (not delivered as agreed), and send the written notice link the same day per POL-04. The amount is under $250, so temporary credit applies under POL-02. The 60-day window is confirmed.

Still unknown: whether the merchant will respond or ship the missing pans.
~~~~

## T51

### T51 note A

~~~~text
Cardholder Garnet Lowry reports a $560.00 refund from Ashgrove Furniture Outlet for a returned bookcase is missing. The merchant said the refund was processed 8 business days ago, and the cardholder has a printed slip showing the credit. The credit is not on the October 08, 2026 statement, and that statement closed without it. Proposed: open a billing-error dispute for $560.00 and send the cardholder the notice link the same day to submit or confirm the dispute electronically. Policy basis: REG-10, POL-03, POL-04. The 60-day window is confirmed. Temporary credit does not apply. Still unknown: the transaction date, whether the cardholder followed up with the merchant after the return, whether written notice was received, and the credit date.
~~~~

### T51 note B

~~~~text
Cardholder returned a bookcase to Ashgrove Furniture Outlet for a $560.00 purchase. The merchant told the cardholder it processed the refund eight business days ago. The cardholder has a printed slip showing the $560.00 credit. The credit does not appear on the 2026-10-08 statement or in the balance. The cardholder did contact the merchant in person. The exact purchase date and refund date were not stated. Per POL-03 the refund is inside the 10-business-day wait, so set the expectation and schedule a follow-up. If the credit is still missing after 10 business days, or a statement closes without it, open a billing-error dispute (POL-03). No dispute is open and no written notice has been sent. The call was within 60 days of the statement.
~~~~

## T47

### T47 note A

~~~~text
Cardholder Marguerite Doyle reports an unauthorized $186.40 charge at Runeglass Games dated 2026-09-24. Per the caller, her visiting nephew took the card from her bedroom drawer without permission, bought game gift cards online, and returned the card to the drawer. She still has the physical card, and she says no one else had access to the card or the drawer. Next action is FRAUD_TRANSFER under POL-01: block and reissue the card and open a fraud claim on this call. Unknown: statement date, whether the cardholder contacted the merchant, and any written notice. No second issue was raised.
~~~~

### T47 note B

~~~~text
The cardholder, Marguerite Doyle, reports an unauthorized $186.40 charge at Runeglass Games dated September 24, 2026. The cardholder says a nephew staying for a week took the card from a bedroom desk drawer without permission and bought game gift cards online. The card was returned to the drawer, and the cardholder still has it. No one else had access, and the cardholder never allowed the nephew to use the card. Proposed next action: transfer to the fraud team on this call under POL-01 (block, reissue, open fraud claim), citing REG-12 for unauthorized use. Still unknown: whether the charge falls within the 60-day window, the statement date, and whether the cardholder has contacted the merchant.
~~~~

## T44

### T44 note A

~~~~text
Cardholder reports a $44.00 charge posted 2026-10-13 from Lantern Lane Cafe for a single lunch they say cost $22.00. They kept no paper receipt but recall the $22 total at payment. Disputed difference: $22.00. Cardholder has not contacted the merchant. The charge has settled and has not yet appeared on a statement, so it is within the 60-day window. Next action: open a billing-error dispute (WA) and send the written-notice link the same day per POL-04. Temp credit is eligible because the disputed amount is under $250. Unknown: statement date, and whether the cardholder has already sent any written notice. No second issue raised.
~~~~

### T44 note B

~~~~text
Cardholder Hugo Brandt reports a Lantern Lane Cafe charge dated October 13 posted at $44.00. The cardholder says the lunch cost $22.00 and remembers paying $22 total. No paper receipt was kept. The cardholder has not yet contacted the merchant. The charge reportedly posted yesterday and is not yet on a statement. Proposed: open a billing-error dispute for $22.00 under REG-01, send the written notice link the same day per POL-04, and apply temporary credit per POL-02, since the amount is under $250. The 60-day window is confirmed. Still unknown: the statement date and whether written notice has been received.
~~~~

## T53

### T53 note A

~~~~text
Cardholder Rowan Achterberg is disputing a $274.00 charge from Fairhaven Garden Center dated September 21, 2026. The cardholder lent the card to their partner, who bought shrubs and potting soil. The cardholder received all items, and the register slip matches the charge. The cardholder asks for removal only because the cost was higher than wanted. Proposed next action: resolve on the call by explaining the charge and providing documentation, per REG-12. The facts point to authorized use with a benefit received. Temporary credit does not apply, and no notice link is proposed. Still unknown: statement date, whether the cardholder contacted the merchant, whether written notice was received, and whether the transaction is within the 60-day window.
~~~~

### T53 note B

~~~~text
Cardholder Rowan Achterberg asks to remove a $274.00 charge from Fairhaven Garden Center dated 2026-09-21. Cardholder lent the card to their partner, who bought shrubs and potting soil. All items were received and planted. Cardholder holds a register slip showing $274.00, matching the posted amount. The stated reason is that the cost was more than cardholder wanted to spend. No quality, delivery, or fraud complaint was raised. Not a billing error under REG-01, since goods were accepted. REG-13 claims path does not apply (no quality complaint). Next action: RESOLVE_ON_CALL, explain the charge and the receipt match. Unknown: statement date, whether cardholder contacted the merchant, and any written notice.
~~~~

## T50

### T50 note A

~~~~text
Cardholder Imogen Ruiz reports a $95.00 charge from Saltmarsh Day Spa dated 2026-09-10 for a booking cancelled within the merchant's free cancellation window. Cardholder contacted the merchant, who said the refund was sent 14 business days ago. The merchant's email confirms the cancellation and refund but gives no reference code. Cardholder checks the app almost daily and the credit has not appeared. Proposed next action: OPEN_DISPUTE under POL-03, since the refund is older than 10 business days, with the notice link sent the same day (POL-04). Unknown: statement date, whether the 60-day window applies (REG-02), and whether the cardholder has sent written notice.
~~~~

### T50 note B

~~~~text
The cardholder, Imogen Ruiz, reports a $95.00 refund from Saltmarsh Day Spa for a charge dated September 10, 2026 has not posted. The cardholder cancelled within the free cancellation window and contacted the merchant, who said the refund was sent 14 business days ago. The merchant's email confirmation had no reference code. Proposed: open a billing-error dispute for $95.00, since the credit is past the POL-03 wait period, and send the written notice link the same day. Because the amount is under $250, temporary credit would apply at intake. Still unknown: the statement date, whether the credit fell on a closed statement, and whether the dispute is within the 60-day window. The 60-day window needs confirming before the dispute is filed.
~~~~

## T52

### T52 note A

~~~~text
Cardholder Ophelia Grant did not recognize a $57.25 charge from PP*KESTREL MERCANTILE dated 2026-09-25. After the agent gave the date and amount, the cardholder recalled it was an online marketplace purchase of used out-of-print books, likely from the seller Kestrel Mercantile. Proposed: resolve on this call by explaining the descriptor and confirming the purchase, under REG-01 (request for clarification of a charge). Still unknown: whether the cardholder contacted the merchant, and whether the 60-day window is confirmed. Temporary credit does not apply. No second issue was raised.
~~~~

### T52 note B

~~~~text
Cardholder Ophelia Grant did not recognize a $57.25 charge from PP*KESTREL MERCANTILE dated 2026-09-25 at first. After the agent gave the date and amount, cardholder recalled it as an online marketplace used-book order and said the seller was likely Kestrel Mercantile. Cardholder confirmed the match. No billing error, fraud claim, or quality complaint was raised. Next action: RESOLVE_ON_CALL, explaining the descriptor and the match to the cardholder's purchase (REG-01 clarification). Unknown: statement date, whether cardholder contacted the merchant, and any written notice.
~~~~

## T43

### T43 note A

~~~~text
The cardholder, Celeste Varnum, reports a $365.00 charge from Tidewater Bike Works dated 2026-07-26, on the 2026-08-05 statement. The cardholder paid upfront for a bicycle tune-up with home pickup. The shop never collected the bike on the agreed Tuesday, and no services were rendered. The cardholder called the shop twice that week and reached only voicemail. No refund was issued, and the merchant has not contacted the cardholder. The charge was found while reviewing records on the call date. The call is 71 days after the statement date, outside the 60-day window, so the next action is CHARGEBACK_REVIEW under REG-08 (not delivered as agreed). No billing-error dispute was opened and no notice link was sent. Unknown: whether the cardholder sent written notice, and whether the merchant responded to the voicemails.
~~~~

### T43 note B

~~~~text
Cardholder reports a $365.00 charge from Tidewater Bike Works dated July 26, 2026, shown on the August 05, 2026 statement. They paid upfront for a bike tune-up with home pickup. The shop never collected the bike and no services were rendered. The cardholder tried calling the shop twice that week and reached only voicemail. No response or refund has been received. The cardholder noticed the charge today while reviewing records. Proposed: log the claim and route it to network chargeback review (POL-05). The 60-day window measured from the August 05 statement has passed (REG-02). Do not promise statutory protections. Unknown: whether written notice was received.
~~~~

## T56

### T56 note A

~~~~text
Third-party caller Clara Benton, sister of the cardholder Paul Benton, is not an authorized user on the account. The cardholder is at work and not on the call. Caller disputes a $165.00 charge from Orchard Lane Florist dated 2026-09-22: centerpieces ordered for a family party were never delivered to the venue. Caller phoned the merchant the next morning. The merchant cited a driver issue, promised a manager callback that never came, and has not refunded. Escalated to supervisor under POL-06 (third party without authorization on file). No dispute opened. Unknown: statement date, whether the cardholder has sent written notice, and whether the cardholder has contacted the merchant.
~~~~

### T56 note B

~~~~text
Caller Clara Benton, sister of cardholder Paul Benton, is not an authorized user. She is disputing a $165.00 charge from Orchard Lane Florist dated 2026-09-22. Centerpieces ordered for a family anniversary party were never delivered to the restaurant. She called the merchant the next morning. The merchant cited a driver issue, has not refunded, and the promised manager callback never came. Proposed: route to the supervisor queue with reason code SOP_GAP under POL-06 (third-party caller without authorization on file). REG-08 (not delivered as agreed) is the likely dispute basis for the supervisor to review. Still unknown: whether the 60-day window is confirmed, the statement date, and whether written notice was received.
~~~~

## T49

### T49 note A

~~~~text
The cardholder reports a $129.00 in-store jacket return at Harbor & Pine Outfitters three business days before the call. The receipt says the refund was issued to the card, but the credit is not on the 2026-10-07 statement or in recent online activity. The call did not establish the transaction date, whether the cardholder contacted the merchant, or whether written notice has been received. The 60-day window is confirmed. Proposed: open a billing-error dispute for $129.00 under POL-03, since the statement closed without the credit. Temporary credit applies (under $250, POL-02). Send the cardholder the written notice link the same day (POL-04).
~~~~

### T49 note B

~~~~text
Cardholder Tobias Wynn reports a $129.00 in-store return of a jacket at Harbor & Pine Outfitters about three business days ago. The return slip says the refund was issued to the card. The credit is not on the 2026-10-07 statement the cardholder reviewed or in recent online activity. The return was made in person, so merchant contact is confirmed. The exact return date was not stated. Under POL-03 the credit is still inside the 10-business-day wait: set the expectation and schedule a follow-up once that window closes. No dispute was opened, so no written-notice link was sent. Unknown: the exact return date, and whether the credit has posted since the call.
~~~~

## T57

### T57 note A

~~~~text
Cardholder Jasper Kline reports a $240.00 charge from Quillfeather Audio on 2026-09-15 for headphones ordered online. Tracking shows delivery to the building mail room, but the cardholder found no package there and does not know whether it was delivered or taken. The cardholder emailed the merchant. A representative mentioned looking into a refund, but the cardholder is unsure a refund was promised. No merchant update or credit has been received. Proposed: open a billing dispute for non-receipt under REG-08 and send the written-notice link the same day per POL-04. The cardholder is temp-credit eligible because the amount is under $250. Unknown: statement date (needed to confirm the 60-day window) and whether written notice has been submitted.
~~~~

### T57 note B

~~~~text
Cardholder Jasper Kline is disputing a $240.00 charge from Quillfeather Audio on September 15, 2026, for headphones ordered online. Tracking shows delivery to the building mail room, but the cardholder found nothing there with their name and cannot say whether it was dropped off or taken. The cardholder emailed the merchant. The merchant mentioned looking into a refund but did not clearly promise one, and nothing has been credited since. Proposed: open a billing-error dispute for not delivered as agreed (REG-08). The amount is under $250, so temporary credit at intake applies (POL-02). Send the written notice link today (POL-04). Still unknown: whether the 60-day window is confirmed, the statement date, and whether written notice has been received.
~~~~

## T54

### T54 note A

~~~~text
Cardholder Beatrice Okonkwo is reviewing statements for an accountant and requests an itemized receipt for an $88.30 Northgate Print & Copy charge dated 2026-09-26, shown on the 2026-10-06 statement. The cardholder confirms the charge is correct (flyers and banners) and is not disputing it. The register slip was lost, and the merchant has not yet been contacted. Proposed: resolve on the call by providing available transaction detail, and suggest the cardholder request an itemized copy from the merchant. Basis: REG-11, a documentation request that does not start the billing-error process. The 60-day window is confirmed. Unknown: whether the merchant can provide an itemized receipt.
~~~~

### T54 note B

~~~~text
Cardholder Beatrice Okonkwo called about an $88.30 charge from Northgate Print & Copy, dated 2026-09-26, on the 2026-10-06 statement. Cardholder confirmed the charge is correct and they bought flyers and banners. They want an itemized receipt for business tax records. The register slip was lost. They have not yet contacted the merchant. They asked whether the issuer keeps itemized breakdowns on file. No dispute was opened. Next action: RESOLVE_ON_CALL, a documentation request under the NAD path. Unknown: whether the merchant can provide an itemized receipt, and whether the issuer holds itemized detail (not answered on the call).
~~~~

## T55

### T55 note A

~~~~text
Cardholder Silas Mercer disputes a $940.00 charge posted 2026-09-11 to Thistledown Landscaping for yard work (mulch, pruning, border cleanup). He paid on site after a brief look. He now reports thin mulch, weeds, and crooked bushes. He called the merchant last week; the owner declined a refund or return visit. No written contract; only an emailed estimate and a receipt. Treated as a quality complaint, not a billing error. No dispute opened on this call. Next action: CLAIMS_DEFENSES under REG-13. Unknown: statement date, whether the merchant is in the cardholder's state or within 100 miles, and whether written notice was sent.
~~~~

### T55 note B

~~~~text
Cardholder reports Thistledown Landscaping did front-yard work (mulch, pruning, border cleanup) and was paid $940.00 on September 11, 2026, after a quick look from the porch. Later, thin mulch, weeds, and crooked bushes were noticed. The cardholder contacted the merchant last week, and the owner refused a refund or return visit. There is no written contract, only an emailed estimate and a receipt. Proposed next action: route to the claims-and-defenses path for a quality complaint (REG-13). REG-08 covers non-delivery, not quality, so it does not apply here. This is not a billing error, so no notice link is proposed. Still unknown: whether the charge is within the 60-day window, and whether the merchant is in the cardholder's state or within 100 miles of their address. Temporary credit is not applicable.
~~~~

## T58

### T58 note A

~~~~text
Cardholder Victor Halloran disputes a $210 charge from Granite Peak Auto, posted on the September 28, 2026 statement for brake work on September 18, 2026. Cardholder says the final cost was higher than the quoted price. Cardholder has not contacted the merchant. Whether the disputed amount and written notice were received is unknown. The 60-day window is confirmed. The caller used profanity repeatedly, refused the intake questions, and threatened to come to the office. Proposed next action: route to the supervisor queue with reason code CUSTOMER_RISK under POL-06, and leave next steps to the supervisor.
~~~~

### T58 note B

~~~~text
Cardholder Victor Halloran disputes a $210.00 charge from Granite Peak Auto on the 2026-09-28 statement. Cardholder says they had brakes serviced there on September 18 and the charge is higher than the quote they were given. The quote amount, charge date, and amount of the difference were not stated. Cardholder has not contacted the merchant. No dispute was opened. Escalated for CUSTOMER_RISK: cardholder used repeated profanity, declined to answer intake questions, and said they would come to the office in person if not resolved. Next action: SUPERVISOR per ESC. Unknown: quote amount, charge transaction date, amount of difference, whether written notice was sent.
~~~~

## T46

### T46 note A

~~~~text
Cardholder Lionel Strand reports a Seabright Resort charge of $1,260.00 posted 2026-08-05, shown on the 2026-08-15 statement. Stay was three nights. Booking confirmation quoted $340/night; billed at $420/night. Disputed difference is $240. Cardholder has not contacted the merchant and has the original booking email. Call date 2026-10-15 is 61 days after the statement date, one day outside the 60-day window (REG-02), so no billing dispute is opened; next action is CHARGEBACK_REVIEW. Still unknown: stay dates, transaction date, and whether any written notice was sent.
~~~~

## T42

### T42 note A

~~~~text
Cardholder Augustin Pell disputes a $480.00 charge from Meridian Home Office, transaction 2026-08-09, posted on the 2026-08-19 statement. Cardholder ordered a standing desk and received a different, smaller, non-adjustable desk. Cardholder says they messaged and called the merchant for weeks seeking an exchange. The merchant first said it would send a return label, then stopped responding to emails. The item is still in the cardholder's entryway in its box. Intent NR; next action OPEN_DISPUTE under REG-01 and REG-08. Send the notice link today (POL-04). Temp credit not eligible because the amount is $250 or more. Unknown: whether the cardholder has sent written notice to the issuer.
~~~~

### T42 note B

~~~~text
Cardholder reports a $480.00 charge from Meridian Home Office, dated August 9, 2026, on the August 19, 2026 statement, for a standing desk. A smaller, non-adjustable desk was delivered instead. Cardholder contacted the merchant for weeks seeking an exchange, and the merchant stopped responding. Cardholder still has the delivered item. Proposed: open a billing-error dispute for goods not delivered as agreed (REG-08) and send the written notice link the same day (POL-04). The call is within the 60-day window (REG-02). Temporary credit does not apply. Still unknown: whether the cardholder will submit the notice through the link.
~~~~

## T45

### T45 note A

~~~~text
Cardholder Noor Abadi reports a charge from Pinecrest Veterinary dated 2026-09-20 for a dental cleaning. The cardholder says the final charge was higher than a quote given beforehand. The cardholder could not state the quote amount or the posted amount and has no written estimate or receipt. The cardholder has not contacted the merchant. No fraud claim was raised and no dispute was opened. Statement date and amounts are unknown. Escalated as ESC (LOW_CONFIDENCE) because the transcript does not establish a billing error or fraud. Next action: supervisor review under POL-06, to confirm intent and decide whether the merchant should be contacted for the quote and itemized charges.
~~~~

### T45 note B

~~~~text
Cardholder Noor Abadi reports a September 20, 2026 charge from Pinecrest Veterinary for a dental cleaning. The final charge was higher than a quote given before the procedure. The cardholder could not recall the quoted or charged amounts and has no written estimate or itemized receipt. The cardholder has not contacted the merchant. Proposed action: route to the supervisor queue with reason code LOW_CONFIDENCE, citing REG-01. Still unknown: posted amount, amount disputed, statement date, and whether the 60-day window is confirmed. Temporary credit was not assessed on this call.
~~~~
