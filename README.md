# 🎨 MoodCanvas — AI Daily Creative Agent

> **AWS Weekend Challenge: Set Your Creative App Free**  
> Built with **Amazon Nova Lite** on **Amazon Bedrock**

## 🌟 What is MoodCanvas?

MoodCanvas is an AI-powered creative agent that generates a **unique daily art concept + poem** every day, themed to:

1. **📅 The Day** — date significance, day of the week mood, historical events, seasons
2. **🌦️ Live Weather** — real-time weather conditions shape the artistic mood
3. **🎲 Community Prompts** — crowd-sourced creative themes from users
4. **📈 Self-Improving Style** — tracks user feedback (👍/👎) and evolves its artistic voice over time

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        MoodCanvas Architecture                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────┐     ┌──────────────┐     ┌───────────────────┐   │
│  │ EventBridge│────▶│  Lambda      │────▶│ Amazon Bedrock    │   │
│  │ Scheduler │     │  (Python)    │     │ (Nova Lite)       │   │
│  └──────────┘     └──────┬───────┘     └───────────────────┘   │
│                           │                                       │
│           ┌───────────────┼───────────────┐                      │
│           ▼               ▼               ▼                      │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐            │
│  │  DynamoDB    │ │  S3 Bucket   │ │ Weather API  │            │
│  │ (Prompts +   │ │ (Style DNA + │ │(OpenWeatherMap)│           │
│  │  Feedback)   │ │  History)    │ │              │            │
│  └──────────────┘ └──────────────┘ └──────────────┘            │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Frontend (Amplify / S3 + CloudFront)          │   │
│  │  - Daily gallery view                                      │   │
│  │  - Feedback buttons (👍/👎)                                │   │
│  │  - Community prompt submission                             │   │
│  │  - Style evolution timeline                                │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 🧠 Key Innovation: Style DNA

MoodCanvas maintains a **Style DNA** — a JSON profile that evolves:

```json
{
  "preferred_tones": ["melancholic", "ethereal", "warm"],
  "color_tendencies": ["deep blues", "sunset oranges"],
  "poetry_style": "free verse with nature metaphors",
  "complexity_level": 0.7,
  "feedback_history": { "positive": 42, "negative": 8 },
  "evolution_version": 5
}
```

Each 👍/👎 adjusts weights, making the agent truly learn what the user loves.

## 📁 Project Structure

```
moodcanvas/
├── README.md                    # This file
├── template.yaml                # SAM/CloudFormation template
├── lambda/
│   ├── daily_generator/
│   │   ├── app.py              # Main Lambda: daily art+poem generation
│   │   └── requirements.txt
│   ├── feedback_handler/
│   │   ├── app.py              # Handles user 👍/👎 feedback
│   │   └── requirements.txt
│   ├── community_prompts/
│   │   ├── app.py              # Community prompt CRUD
│   │   └── requirements.txt
│   └── style_evolver/
│       ├── app.py              # Style DNA evolution logic
│       └── requirements.txt
├── frontend/
│   ├── index.html              # Main gallery page
│   ├── style.css               # Styling
│   └── app.js                  # Frontend logic
└── docs/
    └── SUBMISSION.md           # Challenge submission writeup
```

## 🚀 Deployment

### Prerequisites
- AWS Account with Bedrock access (Nova Lite enabled)
- AWS SAM CLI installed
- Python 3.11+
- OpenWeatherMap API key (free tier)

### Quick Deploy
```bash
# 1. Clone and configure
cd moodcanvas
cp .env.example .env
# Edit .env with your OpenWeatherMap API key

# 2. Build and deploy
sam build
sam deploy --guided

# 3. Note the outputs (API Gateway URL, S3 bucket for frontend)
```

## 🎯 Challenge Criteria Met

| Requirement | How MoodCanvas Meets It |
|-------------|------------------------|
| ✅ Daily-art or daily-poem agent | Generates BOTH daily art concepts + poems |
| ✅ Themes output to the day or weather | Uses date context + live weather API |
| ✅ Remixes community prompts | Users submit prompts; agent blends them |
| ✅ Improves style over time | Style DNA evolves with feedback |
| ✅ Uses Amazon Nova Lite (Bedrock) | ALL generation via `amazon.nova-lite-v1:0` |

## 📄 License

MIT — Built for the AWS Weekend Challenge 2026
