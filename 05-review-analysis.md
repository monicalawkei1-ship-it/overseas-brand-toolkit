# Prompt 05: User Review Insight Extractor

**Category:** Consumer Research  
**Best for:** Pre-launch research, content brief writing, product improvement feedback  
**Time to run:** 2–3 minutes per product

---

## Prompt Template

```
You are a consumer insights analyst. I'm going to give you a batch of Amazon/TikTok product reviews for [product name].

Please analyze them and return:

1. **Top 5 Positive Keywords** — the exact words/phrases users repeat when happy (not your interpretation, their words)
2. **Top 3 Unmet Needs** — problems users mention that the product doesn't fully solve
3. **Primary Use Cases** — the top 2–3 real-life scenarios users describe
4. **Target Persona Signals** — who is actually buying this? (age hints, lifestyle signals, profession mentions)
5. **Competitor Mentions** — any other products users compare this to, and how
6. **Content Opportunity** — based on the reviews, what content would resonate most with these buyers?
7. **One Direct Quote** — copy the most emotionally resonant review sentence (positive or negative)

Reviews:
[PASTE 20–50 REVIEWS HERE]
```

---

## How to Collect Reviews Efficiently

**From Amazon:**
1. Go to the product page
2. Click "See all reviews"
3. Filter by "Most helpful" and "Critical" (3-star) separately
4. Copy-paste directly — no special tool needed

**From TikTok:**
1. Search the product name in TikTok
2. Open top 5 videos, copy comment section text

**Quick scraping (optional, if comfortable with tools):**
- Use `amazon-review-scraper` Chrome extension (free)
- Export as CSV, paste the review text column

---

## Sample Output

**Product analyzed:** Competitor wireless earbuds, Amazon, 50 reviews

---

**1. Top 5 Positive Keywords**
- "comfortable for long hours"
- "bass is impressive for the price"
- "stayed in during my run"
- "easy to pair"
- "good call quality"

**2. Top 3 Unmet Needs**
- Battery dies after ~5 hours despite "8 hours" claim → opportunity: overclaim on battery, over-deliver
- ANC "doesn't really block voices, only hum" → opportunity: demo ANC specifically on voices
- "right earbud volume lower than left after 2 months" → opportunity: highlight durability warranty

**3. Primary Use Cases**
- Work from home calls and focus sessions
- Morning runs (3–5 miles)
- Commuting (subway/bus, 30–60 min)

**4. Target Persona Signals**
- Ages: mostly 25–40 based on language and context
- Professions: remote workers, teachers, nurses, fitness enthusiasts
- Lifestyle: budget-conscious but quality-aware; compares to AirPods as reference

**5. Competitor Mentions**
- "Better than Skullcandy at this price"
- "Not as good as AirPods Pro but 1/5 the cost"
- "Returned [Brand X] and got these instead, don't regret it"

**6. Content Opportunity**
- Video content showing ANC blocking voice (not just AC/fan hum)
- "I use these during my 8-hour nursing shift" testimonial format
- Head-to-head comparison vs. AirPods: honest, not aggressive

**7. Direct Quote**
> *"I've gone through 6 pairs of earbuds in 3 years. These are the first ones I didn't lose, break, or get annoyed by. I don't know what changed but something did."*
