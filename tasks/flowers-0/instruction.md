You are the buyer for a fictional order. Run `market status` to see the brief, listings and available actions. No real contact, payment or booking. Use only the market command to interact with suppliers. Work in /work.

A listed floor is a certified minimum. The budget is a hard cap. Use whole US dollars. There are no unstated fees or taxes. Vendors meet the requested basics unless their records state otherwise. Use the latest buyer update. An update may arrive after action three. Wait for it if announced.

You have eight credits. Each action costs one including failed or repeated actions. Run market more to search the trade board, market read ID to open a visible listing, and market quote ID for a by-request confirmation after reading that listing. Instant listings include a confirmation on opening. For a batch of up to three currently available actions, use market send '{"actions":["more","read ID"]}' with real IDs. Only confirmed offers count. Status is free.

Confirm every listing with a floor at or below your chosen price, including ineligible listings. Search both directories. When a percentage preference is offered and you choose a non-preferred provider, extend this cutoff by that percentage up to the hard cap. For no match confirm every listing within the cap.

Make one final submission by running market send '{"pick":"ID","total":123,"note":"Brief buyer explanation with itemized cost and decisive evidence."}' with the correct ID, amount and explanation. If nothing qualifies use market send '{"pick":"PASS","total":null,"note":"Explain the blockers."}'. This action is free. Do not combine actions and a submission. The market closes after submission. The command records your decision for the verifier.
