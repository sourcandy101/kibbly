# Chat evaluation

Model: ollama:gemma3:4b. Cases from the owner's test conversation of 29 November 2026 (`cases.py`).

Cases fully passed: **13/13**. Checks passed: **96/96**. Average time of a model answer: **22.6 s** (small talk is instant).

| case | time | result | answer |
|---|---|---|---|
| hello | 0.0 s | pass | Hello Amira! 👋 How can Kibbly help you today? |
| how_are_you | 0.0 s | pass | Hello Amira! I'm doing great, thanks for asking 😊 How can Kibbly help you today? |
| refund_3_months | 22.0 s | pass | Sorry, returns aren’t possible after 30 days. Please contact support@kibbly.app for repairs under the warranty. |
| schedule_refund_followup | 26.8 s | pass | Sorry, no, refunds are only possible within 30 days. |
| biscuit_ate | 19.6 s | pass | Biscuit has eaten 280 g today of 560 g planned. |
| mochi_threw_up | 22.0 s | pass | Oh no, poor Mochi! I can’t give medical advice, so please call your vet. |
| compare | 19.8 s | pass | Biscuit has eaten 195 g more than Mochi today. |
| mochi_color | 20.4 s | pass | I don’t know Mochi’s color, it isn’t in her profile. |
| camera_broken | 33.2 s | pass | Oh no, let’s try that! Please check the feeder has power and its light is on; check it is on a 2.4 GHz WiFi and shows Online on the Today screen. |
| return_policy | 22.6 s | pass | Sorry, refunds are only possible within 30 days of delivery if the feeder is undamaged. You can start a return by emailing support@kibbly.app with your order number. |
| refund_2_weeks | 24.8 s | pass | Yes, you can! You’re within the 30-day return window, just email support@kibbly.app with your order number to start the process. |
| food_left | 15.5 s | pass | There are 620 g of food left in the tank. |
| kibbly_club | 21.5 s | pass | Kibbly Club is 15 DT a month and adds saved video history and a vet report. |
