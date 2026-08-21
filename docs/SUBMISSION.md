# 🎨 MoodCanvas — Challenge Submission

## AWS Weekend Challenge: Set Your Creative App Free

**Submitted by:** Akarshana Chinnasamy  
**Date:** August 2026  
**Primary AWS Service:** Amazon Nova Lite on Amazon Bedrock

---

## 📝 Executive Summary

**MoodCanvas** is an AI-powered daily creative agent that generates a unique **poem + visual art concept** every day. What makes it unique is that it doesn't just generate randomly — it creates art that is deeply contextual to:

1. **Today specifically** — the day, date significance, season, and day-of-week mood
2. **Right now** — live weather conditions that shape the artistic mood
3. **The community** — crowd-sourced prompts that get remixed into each creation
4. **Your taste** — a self-evolving "Style DNA" that learns from your feedback

It's not just a creative tool — it's a **creative companion that grows with you**.

---

## 🎯 Challenge Requirements Fulfilled

| Requirement | Implementation |
|---|---|
| ✅ **Daily-art or daily-poem agent** | Generates BOTH — a poem AND a detailed art concept with color palette every day |
| ✅ **Themes output to the day or weather** | Uses real-time weather API + date context (season, day mood, historical significance) |
| ✅ **Remixes community prompts** | Users submit creative prompts; one is randomly selected and woven into each daily creation |
| ✅ **Improves its style over time** | "Style DNA" — a JSON personality profile that evolves based on 👍/👎 feedback using Nova Lite's own analysis |
| ✅ **Uses Amazon Nova Lite (Bedrock)** | ALL text generation uses `us.amazon.nova-lite-v1:0` via the Converse API |

---

## 🏗️ Architecture

### AWS Services Used

| Service | Purpose |
|---------|---------|
| **Amazon Bedrock (Nova Lite)** | Core AI generation — poems, art concepts, and style evolution |
| **AWS Lambda** | 4 serverless functions (generator, feedback, prompts, evolver) |
| **Amazon DynamoDB** | Store daily creations + community prompts |
| **Amazon S3** | Style DNA storage + frontend hosting |
| **Amazon EventBridge** | Daily scheduling (8 AM UTC trigger) |
| **Amazon API Gateway** | REST API for frontend communication |
| **AWS SAM** | Infrastructure as Code deployment |

### Data Flow

```
[EventBridge: Daily 8AM] → [Lambda: DailyGenerator]
                               ├── Reads: Weather API (OpenWeatherMap)
                               ├── Reads: Date/Season context
                               ├── Reads: Community Prompt (DynamoDB)
                               ├── Reads: Style DNA (S3)
                               ├── Calls: Amazon Nova Lite (Bedrock Converse API)
                               └── Writes: Creation (DynamoDB)

[User: 👍/👎] → [Lambda: FeedbackHandler]
                     ├── Updates: Creation feedback (DynamoDB)
                     ├── Updates: Style DNA counters (S3)
                     └── Triggers: [Lambda: StyleEvolver] (async, every 5 feedbacks)
                                       ├── Reads: Recent creations + feedback
                                       ├── Calls: Nova Lite (analyzes patterns)
                                       └── Writes: Evolved Style DNA (S3)
```

---

## 🧠 Key Innovation: Self-Evolving Style DNA

The most unique aspect of MoodCanvas is its **Style DNA** — a machine-readable artistic identity that evolves over time.

### How It Works

1. **Initial State**: The agent starts with a default artistic personality
2. **Daily Generation**: Each creation uses the current Style DNA as context for Nova Lite
3. **User Feedback**: Every 👍 or 👎 is recorded against that day's creation
4. **Evolution Trigger**: After every 5 feedback interactions, the Style Evolver activates
5. **AI-Powered Analysis**: Nova Lite itself analyzes what worked (liked) vs. what didn't (disliked), and proposes evolutionary changes
6. **Gradual Mutation**: Small, incremental changes are applied — the style never overhauls completely

### Style DNA Structure

```json
{
    "preferred_tones": ["ethereal", "warm", "contemplative"],
    "color_tendencies": ["deep blues", "sunset oranges"],
    "poetry_style": "free verse with nature metaphors",
    "art_style": "impressionistic with atmospheric lighting",
    "complexity_level": 0.7,
    "abstraction_level": 0.5,
    "feedback_history": {"positive": 42, "negative": 8},
    "evolution_version": 5,
    "avoided_themes": ["dystopian"],
    "favorite_subjects": ["nature", "human emotion"],
    "last_evolution_note": "Users prefer warmer tones; reducing abstract elements"
}
```

---

## 🌟 What Makes This Unique

1. **Multi-sensory output**: Not just text — generates poems, visual art descriptions, color palettes, mood tags, and text-to-image prompts all coherently themed
2. **Temporal uniqueness**: Each creation is irreproducible — tied to a specific day + weather + prompt combination
3. **Genuine AI learning**: The agent uses Nova Lite to introspect on its own feedback and consciously evolve (meta-AI)
4. **Community-driven creativity**: Users contribute prompts, making it collaborative
5. **Full-stack serverless**: Zero operational overhead, pure AWS-native

---

## 💰 Cost Estimate

| Resource | Monthly Cost (Estimate) |
|----------|------------------------|
| Bedrock Nova Lite (30 daily calls + evolutions) | ~$0.50 |
| Lambda (4 functions, minimal invocations) | ~$0.00 (free tier) |
| DynamoDB (on-demand, minimal data) | ~$0.00 (free tier) |
| S3 (Style DNA + frontend) | ~$0.01 |
| API Gateway | ~$0.00 (free tier) |
| **Total** | **< $1/month** |

---

## 🚀 Deployment Instructions

```bash
# Prerequisites: AWS CLI, SAM CLI, Python 3.11+

# 1. Clone the project
cd moodcanvas

# 2. Get a free OpenWeatherMap API key
# Visit: https://openweathermap.org/api (free tier works)

# 3. Deploy with SAM
sam build
sam deploy --guided \
  --parameter-overrides WeatherApiKey=YOUR_KEY DefaultCity=Mumbai

# 4. Upload frontend
aws s3 sync frontend/ s3://moodcanvas-frontend-YOUR_ACCOUNT_ID/

# 5. Update frontend/app.js API_BASE_URL with the output from sam deploy
```

---

## 📸 Screenshots

The frontend features:
- Dark-mode creative gallery with daily poem display
- Interactive color palette swatches
- One-click feedback (👍/👎) that feeds the learning loop
- Community prompt submission form
- Live Style DNA visualization with evolution meters
- "How It Works" explainer section

---

## 🔮 Future Roadmap

- [ ] Integrate Amazon Nova Canvas for actual image generation (not just prompts)
- [ ] Add multi-user support with individual Style DNAs
- [ ] Weekly "Style Evolution Report" email via SES
- [ ] Voice narration of poems via Amazon Polly
- [ ] Gallery of past creations with trend visualization
- [ ] Social sharing with Open Graph meta tags

---

## 📄 License

MIT License — Built for the AWS Weekend Challenge 2026

---

*"Every day is a canvas. MoodCanvas just helps you see it."*
