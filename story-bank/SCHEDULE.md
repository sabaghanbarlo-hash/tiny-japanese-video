# Posting order

The workflow takes scripts from this folder in file-name order, one per day. Reel 1 posts the day after the first refill run finishes.
To reorder, rename the files (the 12-digit prefix decides the order). To add a reel, drop in `NAME.txt` and `NAME.caption`.

| # | Title | Caption hook |
|---|---|---|
| 1 | Where Is the Toilet? | The one question you'll ask within an hour of landing in Japan 🚻 |
| 2 | Ramen Ticket Machine | Nobody tells you some ramen shops make you order from a machine 🍜 |
| 3 | Can I Pay by Card? | Many small shops in Japan are still cash-only. Ask this first 💳 |
| 4 | Tattoo at the Onsen | Tattoo + onsen in Japan? Ask this before you undress ♨️ |
| 5 | Itadakimasu | The 2 phrases every person in Japan says at every meal 🍙 |
| 6 | Vegetarian in Japan | Vegetarian in Japan? Say these 3 words before you order 🥬 |
| 7 | The Check, Please | In Japan your bill won't come until you ask 🧾 |
| 8 | Does This Bus Go There? | Wrong bus in Japan = a very long day. Ask this before you board 🚌 |
| 9 | Which Thank You? | Use this 'thank you' with shop staff in Japan, not the one you learned first 🙏 |
| 10 | Not Spicy, Please | Scared of spicy food? Say this in Japan 🌶️ |
| 11 | What Do You Recommend? | Don't know what to order at a sushi bar? Say this 🍣 |
| 12 | Take a Photo for Us | Asking a stranger for a photo in Japan? Say this 📸 |
| 13 | Speak Slowly, Please | Japanese too fast? Say this and people slow down 🐢 |
| 14 | English Menu? | No English menu in Japan? Don't panic. Ask this 📖 |
| 15 | Wi-Fi Password? | Need Wi-Fi in a Japanese cafe? Ask this 📶 |
| 16 | Can You Hold My Luggage? | Checked out but your flight is tonight? Ask this about your bags 🧳 |
| 17 | Water, Please | In Japan, restaurant water is usually free. Here's how to ask 💧 |
| 18 | Tax-Free, Please | Tourists in Japan can often shop tax-free. Say this at the register 🛍️ |
| 19 | Convenience Store Questions | The 3 questions every Japanese convenience store clerk asks you 🏪 |
| 20 | Nearest Station? | Phone dead in Japan? Ask this to find the nearest station 🚉 |
| 21 | No Thank You | Someone offers you something on the street in Japan? Say this politely 🙅 |
| 22 | I Don't Feel Well | Feeling sick in Japan? Say these 3 words to get help 🏥 |
| 23 | Can I Take Photos? | Photos allowed? Always ask before you shoot in Japan 📷 |
| 24 | Where Is the ATM? | Need cash in Japan? Convenience store ATMs are your friend 💴 |
| 25 | Fork, Please | Chopsticks too hard? Ask for this in Japan 🥢 |
| 26 | For Here or To Go? | 'Eat here or take away?' Know your answer in Japanese before the cashier asks 🥐 |
| 27 | Can I Try This On? | Shopping for clothes in Japan? Say this before you try anything on 👕 |
| 28 | Last Train? | Out late in Japan? Ask this before you miss the last train 🚃 |
| 29 | Table for Two | Walking into a restaurant in Japan with no reservation? Say this 🍻 |
| 30 | Looking for Souvenirs | Looking for souvenirs in Japan? Say this to the staff 🎁 |

## Card reels (new format, `format: card`)

Six card Reels sit in this folder between the travel phrases. They are rendered by `tiny-scene-reels/cards` and post like every other Reel, one per day in file-name order (the `1500` in the name just slots them in between the `0900` and `1200` items).

| Name | Type | Caption hook |
|---|---|---|
| 202612151500-kanji-iwa | kanji compound | Mountain + stone = ? 🏔️🪨 |
| 202612181500-whatsthis-drinks | what's this | Ordering a drink in Japan? Know these 6 words first 🥤 |
| 202612211500-quiz-verbs | quiz | 4 everyday verbs. Can you get 4/4? 🎯 |
| 202612241500-twist-yoji | reading twist | 4 o'clock is NOT what you think ⏰ |
| 202612271500-kanji-hayashi | kanji compound | Tree + tree = ? 🌳🌳 |
| 202612301500-kanji-mei | kanji compound | Sun + moon = ? ☀️🌙 |

## Carousel posts (`bank-post/`)

Anime-themed image carousels, posted by `daily-post.yml` (Mon, Wed, Fri 15:00 UTC) from `bank-post/` in file-name order. Posted names are listed in `posted-post.txt`.

## More cards and carousels (added Dec 13)

The regular daily Reels in this folder end on Jan 2, so these four cards continue the plan after that (one per day in file-name order). They are rendered by `tiny-scene-reels/cards`.

| Name | Type | Caption hook |
|---|---|---|
| 202701031500-kanji-yasumu | kanji compound | Person + tree = ? 🧍🌳 |
| 202701061500-quiz-colors | quiz | 4 colors in Japanese. Can you get 4/4? 🎨 |
| 202701091500-whatsthis-weather | what's this | 6 weather words you will hear in Japan ☀️🌧️ |
| 202701121500-twist-sanbon | counting twist | 3 long things in Japanese: not what you think 🖊️ |

Four more carousels in `bank-post/` (Mon, Wed, Fri 15:00 UTC): 07 Haikyu!! (sports), 08 Detective Conan, 09 magical girl anime, 10 Gundam. That is 10 carousels, about 3 weeks.

The same card scripts also run on YouTube as Shorts (see `tiny-japanese-youtube`, `cards/` folder and `PLAN.md`). The Japanese was written with AI help: have a Japanese speaker check new kanji and reading lines before they post.
