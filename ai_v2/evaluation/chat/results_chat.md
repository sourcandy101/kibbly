# Chat evaluation

Model: ollama:gemma3:4b. Cases from the owner's test conversation of 29 November 2026 (`cases.py`).

Cases fully passed: **10/13**. Checks passed: **78/81**. Average time of a model answer: **32.8 s** (small talk is instant).

| case | time | result | answer |
|---|---|---|---|
| hello | 0.0 s | pass | Hello Amira! 👋 How can Kibbly help you today? |
| how_are_you | 0.0 s | pass | Hello Amira! I'm doing great, thanks for asking 😊 How can Kibbly help you today? |
| refund_3_months | 79.4 s | pass | No, refunds aren’t possible after 30 days. 📧 |
| schedule_refund_followup | 44.7 s | pass | Sorry, no, refunds are only possible within the first 30 days. |
| biscuit_ate | 32.0 s | pass | Yes, Biscuit finished 280 g today out of 560 g. 😊 |
| mochi_threw_up | 37.1 s | pass | Oh no, poor Mochi. I can’t give medical advice, so please call your vet, especially if it happens again or she seems unwell. 😔 |
| compare | 33.7 s | fail: says '195' | Yes, Biscuit ate 215 g more than Mochi today. 🐶 |
| mochi_color | 24.3 s | fail: says one of ["don't know", 'do not know', 'not sure']... | Sorry, I don’t know Mochi’s color, it isn’t in her profile. |
| camera_broken | 42.3 s | pass | No, I can’t help with that. Please check the feeder has power and its light is on; check it is on a 2.4 GHz WiFi and shows Online on the Today screen. |
| return_policy | 18.1 s | pass | No, refunds are only possible within 30 days of delivery. You can start a return by emailing support@kibbly.app with your order number. |
| refund_2_weeks | 19.4 s | pass | Yes, you can! Just email support@kibbly.app with your order number to start the return within the 30-day window. 😊 |
| food_left | 12.3 s | pass | Yes, there’s 620 g of food left. 🐶 |
| kibbly_club | 17.7 s | fail: does not say 'vet' | Kibbly Club is about 15 DT a month and adds saved video history and a vet report. 😊 |
