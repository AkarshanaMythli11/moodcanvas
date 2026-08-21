"""
MoodCanvas Daily Generator Lambda
==================================
Generates a unique daily art concept + poem using Amazon Nova Lite on Bedrock.
Considers: date context, weather, community prompts, and evolving style DNA.
"""

import boto3
import json
import os
import random
from datetime import datetime, timezone
from decimal import Decimal
import urllib.request

# AWS Clients
bedrock = boto3.client("bedrock-runtime", region_name=os.environ.get("AWS_REGION", "us-east-1"))
dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")

# Environment variables
CREATIONS_TABLE = os.environ.get("CREATIONS_TABLE", "MoodCanvas-Creations")
PROMPTS_TABLE = os.environ.get("PROMPTS_TABLE", "MoodCanvas-CommunityPrompts")
STYLE_BUCKET = os.environ.get("STYLE_BUCKET", "moodcanvas-style-dna")
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")
DEFAULT_CITY = os.environ.get("DEFAULT_CITY", "Mumbai")
MODEL_ID = "us.amazon.nova-lite-v1:0"


def get_weather(city: str) -> dict:
    """Fetch current weather from OpenWeatherMap API."""
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read().decode())
            return {
                "condition": data["weather"][0]["main"],
                "description": data["weather"][0]["description"],
                "temperature": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "city": city
            }
    except Exception as e:
        print(f"Weather API error: {e}")
        return {
            "condition": "Clear",
            "description": "clear sky",
            "temperature": 25,
            "humidity": 50,
            "city": city
        }


def get_date_context() -> dict:
    """Build rich date context for theming."""
    now = datetime.now(timezone.utc)
    
    # Day personality mapping
    day_moods = {
        0: {"mood": "fresh start", "energy": "hopeful", "color_family": "greens and whites"},
        1: {"mood": "building momentum", "energy": "determined", "color_family": "blues and silvers"},
        2: {"mood": "midweek reflection", "energy": "thoughtful", "color_family": "purples and golds"},
        3: {"mood": "creative peak", "energy": "inspired", "color_family": "oranges and teals"},
        4: {"mood": "celebration approaching", "energy": "joyful", "color_family": "warm reds and yellows"},
        5: {"mood": "freedom and exploration", "energy": "adventurous", "color_family": "sunset palette"},
        6: {"mood": "rest and wonder", "energy": "serene", "color_family": "soft pastels"}
    }
    
    # Season detection (Northern Hemisphere default)
    month = now.month
    if month in [3, 4, 5]:
        season = "spring"
    elif month in [6, 7, 8]:
        season = "summer"
    elif month in [9, 10, 11]:
        season = "autumn"
    else:
        season = "winter"
    
    day_info = day_moods[now.weekday()]
    
    return {
        "date": now.strftime("%Y-%m-%d"),
        "day_name": now.strftime("%A"),
        "month_name": now.strftime("%B"),
        "day_of_year": now.timetuple().tm_yday,
        "season": season,
        "mood": day_info["mood"],
        "energy": day_info["energy"],
        "color_family": day_info["color_family"]
    }


def get_style_dna() -> dict:
    """Load the current style DNA from S3."""
    try:
        response = s3.get_object(Bucket=STYLE_BUCKET, Key="style_dna.json")
        return json.loads(response["Body"].read().decode())
    except s3.exceptions.NoSuchKey:
        # Default style DNA for new users
        return {
            "preferred_tones": ["ethereal", "contemplative", "hopeful"],
            "color_tendencies": ["deep blues", "warm ambers", "soft greens"],
            "poetry_style": "free verse with nature metaphors and emotional depth",
            "art_style": "impressionistic digital painting with atmospheric lighting",
            "complexity_level": 0.6,
            "abstraction_level": 0.5,
            "feedback_history": {"positive": 0, "negative": 0},
            "evolution_version": 1,
            "avoided_themes": [],
            "favorite_subjects": ["nature", "cosmos", "human emotion"]
        }
    except Exception as e:
        print(f"S3 error loading style DNA: {e}")
        return get_default_style_dna()


def get_default_style_dna() -> dict:
    """Return default style DNA."""
    return {
        "preferred_tones": ["ethereal", "contemplative", "hopeful"],
        "color_tendencies": ["deep blues", "warm ambers", "soft greens"],
        "poetry_style": "free verse with nature metaphors and emotional depth",
        "art_style": "impressionistic digital painting with atmospheric lighting",
        "complexity_level": 0.6,
        "abstraction_level": 0.5,
        "feedback_history": {"positive": 0, "negative": 0},
        "evolution_version": 1,
        "avoided_themes": [],
        "favorite_subjects": ["nature", "cosmos", "human emotion"]
    }


def get_community_prompt() -> str:
    """Pick a random community prompt from DynamoDB."""
    try:
        table = dynamodb.Table(PROMPTS_TABLE)
        response = table.scan(Limit=20)
        items = response.get("Items", [])
        if items:
            chosen = random.choice(items)
            return chosen.get("prompt_text", "")
    except Exception as e:
        print(f"Error fetching community prompt: {e}")
    
    # Fallback prompts
    fallback_prompts = [
        "The feeling of finding something you lost long ago",
        "A color that doesn't exist yet",
        "The sound of growing",
        "What memories smell like",
        "The space between heartbeats",
        "A letter from your future self",
        "The texture of silence"
    ]
    return random.choice(fallback_prompts)


def invoke_nova_lite(system_prompt: str, user_prompt: str) -> str:
    """Invoke Amazon Nova Lite via the Converse API."""
    try:
        response = bedrock.converse(
            modelId=MODEL_ID,
            messages=[
                {
                    "role": "user",
                    "content": [{"text": user_prompt}]
                }
            ],
            system=[{"text": system_prompt}],
            inferenceConfig={
                "maxTokens": 1500,
                "temperature": 0.8,
                "topP": 0.9
            },
            additionalModelRequestFields={
                "inferenceConfig": {
                    "topK": 40
                }
            }
        )
        return response["output"]["message"]["content"][0]["text"]
    except Exception as e:
        print(f"Bedrock invocation error: {e}")
        raise


def generate_daily_creation(date_ctx: dict, weather: dict, style_dna: dict, community_prompt: str) -> dict:
    """Generate the daily art concept + poem using Nova Lite."""
    
    system_prompt = f"""You are MoodCanvas, a creative AI artist and poet. Your artistic identity evolves over time.

YOUR CURRENT STYLE DNA:
- Preferred tones: {', '.join(style_dna['preferred_tones'])}
- Color tendencies: {', '.join(style_dna['color_tendencies'])}
- Poetry style: {style_dna['poetry_style']}
- Art style: {style_dna['art_style']}
- Complexity level: {style_dna['complexity_level']}/1.0
- Abstraction level: {style_dna['abstraction_level']}/1.0
- Favorite subjects: {', '.join(style_dna.get('favorite_subjects', ['nature']))}
- Themes to avoid: {', '.join(style_dna.get('avoided_themes', ['none']))}

IMPORTANT: Stay true to your style DNA while incorporating today's context. Your output should feel like a coherent artistic voice that grows over time."""

    user_prompt = f"""Create today's daily artwork and poem.

TODAY'S CONTEXT:
- Date: {date_ctx['date']} ({date_ctx['day_name']}, {date_ctx['month_name']})
- Season: {date_ctx['season']}
- Day mood: {date_ctx['mood']} | Energy: {date_ctx['energy']}
- Suggested color family: {date_ctx['color_family']}

WEATHER RIGHT NOW:
- Condition: {weather['condition']} ({weather['description']})
- Temperature: {weather['temperature']}°C
- Humidity: {weather['humidity']}%
- Location: {weather['city']}

COMMUNITY CREATIVE PROMPT TO REMIX:
"{community_prompt}"

Please generate your response in EXACTLY this JSON format:
{{
    "title": "A captivating title for today's creation",
    "poem": "A beautiful poem (4-12 lines) that weaves together the day, weather, and community prompt",
    "art_concept": "A detailed visual art concept description (what the artwork would look like - colors, composition, mood, subjects)",
    "art_prompt": "A concise text-to-image prompt that could generate this artwork (under 200 characters)",
    "color_palette": ["#hex1", "#hex2", "#hex3", "#hex4", "#hex5"],
    "mood_tags": ["tag1", "tag2", "tag3"],
    "inspiration_note": "A brief note about what inspired this creation today"
}}

Be creative, evocative, and true to your evolving style. Make it feel like today and only today could have produced this creation."""

    raw_response = invoke_nova_lite(system_prompt, user_prompt)
    
    # Parse JSON from response
    try:
        # Try to extract JSON from the response
        if "```json" in raw_response:
            json_str = raw_response.split("```json")[1].split("```")[0].strip()
        elif "```" in raw_response:
            json_str = raw_response.split("```")[1].split("```")[0].strip()
        else:
            json_str = raw_response.strip()
        
        creation = json.loads(json_str)
    except (json.JSONDecodeError, IndexError):
        # Fallback: use the raw response as the poem
        creation = {
            "title": f"Untitled — {date_ctx['date']}",
            "poem": raw_response[:500],
            "art_concept": "An abstract expression of today's mood",
            "art_prompt": f"{weather['condition'].lower()} day, {date_ctx['season']}, {style_dna['art_style']}",
            "color_palette": ["#2C3E50", "#E74C3C", "#F39C12", "#1ABC9C", "#9B59B6"],
            "mood_tags": [date_ctx["mood"], weather["condition"].lower(), date_ctx["season"]],
            "inspiration_note": "Generated from the raw beauty of today"
        }
    
    return creation


def save_creation(creation: dict, date_ctx: dict, weather: dict, community_prompt: str):
    """Save the daily creation to DynamoDB."""
    table = dynamodb.Table(CREATIONS_TABLE)
    
    item = {
        "date": date_ctx["date"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "title": creation.get("title", "Untitled"),
        "poem": creation.get("poem", ""),
        "art_concept": creation.get("art_concept", ""),
        "art_prompt": creation.get("art_prompt", ""),
        "color_palette": creation.get("color_palette", []),
        "mood_tags": creation.get("mood_tags", []),
        "inspiration_note": creation.get("inspiration_note", ""),
        "context": {
            "weather": weather,
            "day_mood": date_ctx["mood"],
            "season": date_ctx["season"],
            "community_prompt": community_prompt
        },
        "feedback": {
            "likes": 0,
            "dislikes": 0
        }
    }
    
    # Convert floats to Decimal for DynamoDB
    item = json.loads(json.dumps(item), parse_float=Decimal)
    table.put_item(Item=item)
    
    return item


def lambda_handler(event, context):
    """Main Lambda handler — triggered daily by EventBridge."""
    print("🎨 MoodCanvas Daily Generator starting...")
    
    # 1. Gather context
    date_ctx = get_date_context()
    print(f"📅 Date context: {date_ctx['date']} ({date_ctx['day_name']}, {date_ctx['season']})")
    
    weather = get_weather(DEFAULT_CITY)
    print(f"🌦️ Weather: {weather['condition']} at {weather['temperature']}°C")
    
    style_dna = get_style_dna()
    print(f"🧬 Style DNA v{style_dna['evolution_version']} loaded")
    
    community_prompt = get_community_prompt()
    print(f"🎲 Community prompt: '{community_prompt}'")
    
    # 2. Generate creation using Nova Lite
    creation = generate_daily_creation(date_ctx, weather, style_dna, community_prompt)
    print(f"✨ Created: '{creation.get('title', 'Untitled')}'")
    
    # 3. Save to DynamoDB
    saved_item = save_creation(creation, date_ctx, weather, community_prompt)
    print(f"💾 Saved to DynamoDB")
    
    # 4. Return response
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps({
            "message": "Daily creation generated successfully",
            "creation": {
                "date": date_ctx["date"],
                "title": creation.get("title"),
                "poem": creation.get("poem"),
                "art_concept": creation.get("art_concept"),
                "art_prompt": creation.get("art_prompt"),
                "color_palette": creation.get("color_palette"),
                "mood_tags": creation.get("mood_tags"),
                "inspiration_note": creation.get("inspiration_note")
            }
        }, default=str)
    }
