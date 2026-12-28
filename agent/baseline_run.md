# Baseline Run (no specification, no grounding pack)
Assistant: Claude (free), on 24 December 2026
## Exact Message Sent

Where is Blinkit's 10-minute promise breaking in Mumbai and Bengaluru, and which three fixes should operations make first?

## Verbatim Assistant Reply

I'll check what's publicly reported about Blinkit's delivery performance in both cities.

**I found no reliable public data showing where Blinkit is missing 10 minutes in Mumbai or Bengaluru.** Also, Blinkit dropped the "10-minute" claim after the Labour Ministry intervened in January 2026, amid concern over rider safety. You can still track 10 minutes internally, but it's no longer the advertised promise.

My search did turn up GitHub projects analyzing this exact question. They look like case-study exercises, and I wouldn't treat their figures as Blinkit's actual performance.

Without order data, these are the three fixes I'd **test first**. They're informed hypotheses, not diagnosed causes.

1. **Clear evening picking queues in the worst stores.** Add pickers for the peak, move fast sellers closer to packing, and pre-weigh and pre-pack produce before the rush.
2. **Match riders to demand by store and hour.** Watch how long packed orders wait for a rider, and schedule or incentivise shifts around those gaps.
3. **Fix the long or congested delivery pockets.** Show longer ETAs during peaks and heavy rain, tighten store catchments where needed, and consider a new store only where lateness persists. Don't recover time by pushing riders to go faster.

To find where it's actually breaking, pull 8 weeks of orders with timestamps for placed, picking started, packed, rider dispatched and delivered, plus store, hour and category. Then rank each store and time slot by **excess late orders**: actual late orders minus what you'd expect at the city's average late rate. This stops a tiny store with a bad percentage from outranking a busy one causing far more delays.

If you have that data, or a case-study dataset, upload it or point me to it in Drive, and I'll name the hotspots and re-rank these fixes based on what it shows.