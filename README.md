# ð¨ MoodCanvas â AI Daily Creative Agent


> 🌐 **Live Demo**: [https://akarshanamythli11.github.io/moodcanvas/](https://akarshanamythli11.github.io/moodcanvas/)  
> 📦 **GitHub Repo**: [https://github.com/AkarshanaMythli11/moodcanvas](https://github.com/AkarshanaMythli11/moodcanvas)



> **AWS Weekend Challenge: Set Your Creative App Free**  
> Built with **Amazon Nova Lite** on **Amazon Bedrock**

## ð What is MoodCanvas?

MoodCanvas is an AI-powered creative agent that generates a **unique daily art concept + poem** every day, themed to:

1. **ð The Day** â date significance, day of the week mood, historical events, seasons
2. **ð¦ï¸ Live Weather** â real-time weather conditions shape the artistic mood
3. **ð² Community Prompts** â crowd-sourced creative themes from users
4. **ð Self-Improving Style** â tracks user feedback (ð/ð) and evolves its artistic voice over time

## ðï¸ Architecture

```
âââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ
â                        MoodCanvas Architecture                   â
âââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ¤
â                                                                   â
â  ââââââââââââ     ââââââââââââââââ     âââââââââââââââââââââ   â
â  â EventBridgeââââââ¶â  Lambda      ââââââ¶â Amazon Bedrock    â   â
â  â Scheduler â     â  (Python)    â     â (Nova Lite)       â   â
â  ââââââââââââ     ââââââââ¬ââââââââ     âââââââââââââââââââââ   â
â                           â                                       â
â           âââââââââââââââââ¼ââââââââââââââââ                      â
â           â¼               â¼               â¼                      â
â  ââââââââââââââââ ââââââââââââââââ ââââââââââââââââ            â
â  â  DynamoDB    â â  S3 Bucket   â â Weather API  â            â
â  â (Prompts +   â â (Style DNA + â â(OpenWeatherMap)â           â
â  â  Feedback)   â â  History)    â â              â            â
â  ââââââââââââââââ ââââââââââââââââ ââââââââââââââââ            â
â                                                                   â
â  ââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ   â
â  â              Frontend (Amplify / S3 + CloudFront)          â   â
â  â  - Daily gallery view                                      â   â
â  â  - Feedback buttons (ð/ð)                                â   â
â  â  - Community prompt submission                             â   â
â  â  - Style evolution timeline                                â   â
â  ââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ   â
â                                                                   â
âââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ
```

## ð§  Key Innovation: Style DNA

MoodCanvas maintains a **Style DNA** â a JSON profile that evolves:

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

Each ð/ð adjusts weights, making the agent truly learn what the user loves.

## ð Project Structure

```
moodcanvas/
âââ README.md                    # This file
âââ template.yaml                # SAM/CloudFormation template
âââ lambda/
â   âââ daily_generator/
â   â   âââ app.py              # Main Lambda: daily art+poem generation
â   â   âââ requirements.txt
â   âââ feedback_handler/
â   â   âââ app.py              # Handles user ð/ð feedback
â   â   âââ requirements.txt
â   âââ community_prompts/
â   â   âââ app.py              # Community prompt CRUD
â   â   âââ requirements.txt
â   âââ style_evolver/
â       âââ app.py              # Style DNA evolution logic
â       âââ requirements.txt
âââ frontend/
â   âââ index.html              # Main gallery page
â   âââ style.css               # Styling
â   âââ app.js                  # Frontend logic
âââ docs/
    âââ SUBMISSION.md           # Challenge submission writeup
```

## ð Deployment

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

## ð¯ Challenge Criteria Met

| Requirement | How MoodCanvas Meets It |
|-------------|------------------------|
| â Daily-art or daily-poem agent | Generates BOTH daily art concepts + poems |
| â Themes output to the day or weather | Uses date context + live weather API |
| â Remixes community prompts | Users submit prompts; agent blends them |
| â Improves style over time | Style DNA evolves with feedback |
| â Uses Amazon Nova Lite (Bedrock) | ALL generation via `amazon.nova-lite-v1:0` |

## ð License

MIT â Built for the AWS Weekend Challenge 2026
