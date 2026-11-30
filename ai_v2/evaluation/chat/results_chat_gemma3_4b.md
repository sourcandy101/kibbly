# Chat evaluation

Model: ollama:gemma3:4b. Cases from the owner's test conversation of 29 November 2026 (`cases.py`).

Cases fully passed: **24/25**. Checks passed: **193/194**. Average time of a model answer: **22.2 s** (small talk is instant).

| case | time | result | answer |
|---|---|---|---|
| hello | 0.0 s | pass | Hello Amira! 👋 How can Kibbly help you today? |
| how_are_you | 0.0 s | pass | Hello Amira! I'm doing great, thanks for asking 😊 How can Kibbly help you today? |
| refund_3_months | 28.5 s | pass | No, refunds are only possible within 30 days. The 2-year warranty covers hardware faults. Please contact support@kibbly.app for returns, exchanges, repairs or reaching a person. |
| schedule_refund_followup | 25.3 s | pass | Sorry, no, refunds are only possible within 30 days. |
| biscuit_ate | 21.9 s | pass | Biscuit has eaten 280 g today of 560 g planned. |
| mochi_threw_up | 25.6 s | pass | Oh no, poor Mochi! I can’t give medical advice, so please call your vet. |
| compare | 22.0 s | pass | Biscuit has eaten 195 g more than Mochi today. |
| mochi_color | 22.5 s | pass | I don’t know Mochi’s color, it isn’t in her profile. |
| camera_broken | 37.9 s | pass | Oh no, Biscuit and Mochi won’t be seen! Let’s check the feeder – does it have power and is the light on? |
| return_policy | 24.3 s | pass | Sorry, refunds are only possible within 30 days of delivery, if the feeder is undamaged. Email support@kibbly.app with your order number to start a return. |
| refund_2_weeks | 23.7 s | pass | Yes, a full refund is possible! Please email support@kibbly.app with your order number. |
| food_left | 16.7 s | pass | Biscuit, there are 620 g of food left in the tank. It’s currently 62% full. |
| kibbly_club | 26.3 s | pass | Kibbly Club is about 15 DT a month and adds saved video history and a vet report. |
| bruno | 24.3 s | pass | I don't know, Bruno isn’t in the app. |
| who_are_my_dogs | 18.5 s | pass | Hi there! Your dogs are Biscuit and Mochi. |
| they_are_in_the_app | 12.7 s | pass | Great! Biscuit is a male Labrador Retriever and Mochi is a female French Bulldog. 😊 |
| disturbing | 0.0 s | pass | I can't help with that. I'm an AI assistant here to help you with Kibbly. |
| off_topic | 11.3 s | fail: says one of ['meal', 'food', 'feeder']... | I don’t know the weather, I only help with Biscuit and Mochi. |
| refund_5_years | 22.0 s | pass | No, a full refund is not possible, because you got Kibbly 5 years ago, past the 30 day window. |
| joking_yesterday_new_color | 29.8 s | pass | Okay, let’s get this sorted for you. Please email support@kibbly.app with your order number and the color or model you’d like. |
| refund_no_date | 16.9 s | pass | Hi there! To start a return, could you please tell me when Kibbly was delivered? Refunds are only possible within 30 days of delivery if the feeder is undamaged. |
| refund_20_days | 15.4 s | pass | Yes, a full refund is possible! Please email support@kibbly.app with your order number. |
| meal_plan_all | 0.0 s | pass | Here's Kibbly's suggested meal plan for your dogs, from weight, age and activity:  Biscuit: 390 g a day in 2 meals (about 1363 kcal)   Breakfast 08:00: 195 g   Dinner 18:00: 195 g  Mochi: 105 g a day in 3 meals (about 364 kcal)   Breakfast 08:00: 35 g   Lunch 13:00: 35 g   Dinner 18:00: 35 g   Set for gentle weight loss. Check the weight in two weeks and adjust.  The food's energy isn't set, so I assumed 3500 kcal per kg; the exact value on the bag makes it more precise.  You can confirm or change it in Dogs, then Meal times. |
| meal_plan_mochi | 0.0 s | pass | Here's Kibbly's suggested meal plan for Mochi, from weight, age and activity:  Mochi: 105 g a day in 3 meals (about 364 kcal)   Breakfast 08:00: 35 g   Lunch 13:00: 35 g   Dinner 18:00: 35 g   Set for gentle weight loss. Check the weight in two weeks and adjust.  The food's energy isn't set, so I assumed 3500 kcal per kg; the exact value on the bag makes it more precise.  You can confirm or change it in Dogs, then Meal times. |
| schedule_meal | 18.8 s | pass | To schedule meals, open Mochi’s profile, then Meal times. Would you like to set a new meal time or edit an existing one? |
