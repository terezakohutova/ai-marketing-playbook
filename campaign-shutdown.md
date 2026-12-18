# Campaign shutdown

**Solves:** a sale ends at midnight and for weeks afterwards the old discount still shows up somewhere: an ad, a banner on the mobile homepage, a welcome e-mail, a pinned post.

## The problem

Launching a campaign gets a plan. Ending it gets a reminder at best. A sale of any size lives in ten or more places, set up by different people over several weeks, and each place has its own off switch. Most of them do not end by themselves: a promotion asset in an ads account, a coupon code inside an e-mail automation, a product description that says "-20 % until Sunday", a pinned social post. Customers find them, try the code, and either get angry or get a discount you did not mean to give.

Asking an agent to "turn the sale off everywhere" is the wrong fix. It would need write access to every ads account, the shop admin and the e-mail tool, and one mistake there is live.

## The pattern

1. **Collect the search terms first,** and the moment the sale is over (`ends_at`: midnight, not 23:59). Sale name, discount in every spelling ("-20 %", "20%", "20 percent"), coupon code, end date as written in texts, campaign or UTM name. Missing ones are a question to the person, not a guess.
2. **One row per place, from a fixed list.** Ads (each network and market), website banners (desktop and mobile separately, because the mobile carousel is often a different image), landing page, coupon and sale prices, product texts and blog, e-mail automations and scheduled e-mails, social (pinned posts, bio link, highlights, scheduled posts), comparison and marketplace sites, the list of approved marketing claims, if you keep one (mark the sale as ended so nobody reuses its wording), drafts that could publish the sale again.
3. **The agent only reads.** It fetches pages, greps texts, runs a read-only audit of the ads accounts. It changes nothing.
4. **Every row gets a status with proof.** PASS = provably gone, with evidence and the time it was checked, after the end. FAIL = still there, exactly what and where. UNKNOWN = could not check, why, and who can. UNKNOWN is never a pass.
5. **Every FAIL and UNKNOWN gets an owner and a concrete next step.** "Remove the promotion asset on the brand campaign", not "check Google".
6. **People make the changes, then the agent reads again.** The same checks, the status rewritten. The checklist is closed when every row is PASS, or a named person accepted leaving a specific UNKNOWN.

## Why this beats the alternatives

- **Versus a person ticking a to-do list:** "banners: done" with no evidence and no time is the line that turns out wrong. A row that must say what was seen, and when, after the end, catches the checks done from memory or done the afternoon before.
- **Versus an agent with write access:** finding the leftovers is most of the work and needs only read access. Turning them off is a handful of clicks per place, made by whoever owns that place.
- **Versus waiting for complaints:** the first complaint arrives after the damage, from the one customer who bothered to write.

## Where this breaks down

- Places nobody can read from outside (the e-mail tool's automations, a seller admin) stay UNKNOWN until the owner looks. The checklist makes that visible; it cannot make it go away.
- Text inside images (banners, ad creatives) does not show up in a page fetch. Compare with the campaign's design folder or look at the page.
- Feeds and caches lag. A comparison site may show the sale price for hours after the shop changed it. Record the time and check again.

## Checking it after the fact

[`tools/shutdown_check.py`](tools/shutdown_check.py) checks the finished checklist: every place on the list has a row and every row is on the list (K1), every PASS has evidence and a check time (K2) that is after the campaign ended and not in the future (K3), every FAIL and UNKNOWN has an owner and a next step (K4), and nothing is marked closed while a row is FAIL or an UNKNOWN nobody accepted (K5). An [example checklist](examples/shutdown/) has one planted case per rule. The check sees that every claim of proof has a what and a when; whether the evidence is true, a person still reads.

## Minimal implementation

A skill with the fixed list of places and the search terms as input, read-only tools (page fetch, grep over your texts, a read-only ads audit where you have one), and an output file per campaign in the shape of the example. Run it on the morning after the end, and once more after the owners have made their changes.
