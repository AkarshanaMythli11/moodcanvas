"""
MoodCanvas Style Evolver Lambda
=================================
Uses Amazon Nova Lite to analyze feedback patterns and evolve the Style DNA.
This is the "self-improving" component — the agent literally gets better over time.
"""

import boto3
import json
import os
from datetime import datetime, timezone

# AWS Clients
bedrock = boto3.client("bedrock-runtime", region_name=os.environ.get("AWS_REGION", "us-east-1"))
s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")

# Environment
STYLE_BUCKET = os.environ.get("STYLE_BUCKET", "moodcanvas-style-dna")
CREATIONS_TABLE = os.environ.get("CREATIONS_TABLE", "MoodCanvas-Creations")
MODEL_ID = "us.amazon.nova-lite-v1:0"


def lambda_handler(event, context):
    """Evolve the Style DNA based on accumulated feedback."""
    print("🧬 Style Evolution triggered!")
    
    # Load current style DNA
    current_style = event.get("style_dna") or load_style_dna()
    
    # Fetch recent creations with feedback
    recent_creations = get_recent_creations_with_feedback()
    
    if not recent_creations:
        print("No recent feedback to evolve from. Skipping.")
        return {"statusCode": 200, "body": "No evolution needed"}
    
    # Analyze feedback patterns using Nova Lite
    evolved_style = evolve_with_nova(current_style, recent_creations)
    
    # Save evolved style DNA
    save_style_dna(evolved_style)
    
    # Archive the evolution history
    archive_evolution(current_style, evolved_style)
    
    print(f"✅ Style evolved to version {evolved_style['evolution_version']}")
    
    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Style DNA evolved successfully",
            "version": evolved_style["evolution_version"],
            "changes_summary": evolved_style.get("last_evolution_note", "")
        })
    }


def load_style_dna() -> dict:
    """Load current style DNA from S3."""
    try:
        response = s3.get_object(Bucket=STYLE_BUCKET, Key="style_dna.json")
        return json.loads(response["Body"].read().decode())
    except Exception:
        return get_default_style()


def get_default_style() -> dict:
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


def get_recent_creations_with_feedback() -> list:
    """Get the last 10 creations that received feedback."""
    table = dynamodb.Table(CREATIONS_TABLE)
    
    try:
        response = table.scan(Limit=30)
        items = response.get("Items", [])
        
        # Filter to items with feedback
        items_with_feedback = [
            item for item in items
            if item.get("feedback", {}).get("likes", 0) > 0 or
               item.get("feedback", {}).get("dislikes", 0) > 0
        ]
        
        # Sort by date descending, take last 10
        items_with_feedback.sort(key=lambda x: x.get("date", ""), reverse=True)
        return items_with_feedback[:10]
        
    except Exception as e:
        print(f"Error fetching creations: {e}")
        return []


def evolve_with_nova(current_style: dict, recent_creations: list) -> dict:
    """Use Nova Lite to intelligently evolve the style based on feedback."""
    
    # Prepare feedback summary
    liked_creations = []
    disliked_creations = []
    
    for creation in recent_creations:
        feedback = creation.get("feedback", {})
        summary = {
            "title": creation.get("title"),
            "mood_tags": creation.get("mood_tags", []),
            "color_palette": creation.get("color_palette", []),
            "art_concept_snippet": creation.get("art_concept", "")[:100],
            "poem_snippet": creation.get("poem", "")[:100]
        }
        
        likes = int(feedback.get("likes", 0))
        dislikes = int(feedback.get("dislikes", 0))
        
        if likes > dislikes:
            liked_creations.append(summary)
        elif dislikes > likes:
            disliked_creations.append(summary)
    
    system_prompt = """You are the Style Evolution Engine for MoodCanvas, a creative AI. 
Your job is to analyze feedback patterns and suggest how the artistic style should evolve.
You must output ONLY valid JSON — no explanations before or after."""

    user_prompt = f"""Analyze the following feedback data and evolve the style DNA.

CURRENT STYLE DNA:
{json.dumps(current_style, indent=2)}

LIKED CREATIONS (user enjoyed these):
{json.dumps(liked_creations, indent=2)}

DISLIKED CREATIONS (user didn't enjoy these):
{json.dumps(disliked_creations, indent=2)}

Based on this feedback, output an EVOLVED style DNA. Rules:
1. Reinforce patterns from liked creations (tones, colors, themes)
2. Reduce patterns from disliked creations
3. Make small, gradual changes (don't completely overhaul)
4. Increment evolution_version by 1
5. Add a "last_evolution_note" explaining what changed and why

Output the complete evolved style DNA as JSON:
{{
    "preferred_tones": [...],
    "color_tendencies": [...],
    "poetry_style": "...",
    "art_style": "...",
    "complexity_level": 0.0-1.0,
    "abstraction_level": 0.0-1.0,
    "feedback_history": {{"positive": N, "negative": N}},
    "evolution_version": N,
    "avoided_themes": [...],
    "favorite_subjects": [...],
    "last_evolution_note": "..."
}}"""

    try:
        response = bedrock.converse(
            modelId=MODEL_ID,
            messages=[
                {"role": "user", "content": [{"text": user_prompt}]}
            ],
            system=[{"text": system_prompt}],
            inferenceConfig={
                "maxTokens": 1000,
                "temperature": 0.4,
                "topP": 0.9
            }
        )
        
        raw_response = response["output"]["message"]["content"][0]["text"]
        
        # Parse JSON
        if "```json" in raw_response:
            json_str = raw_response.split("```json")[1].split("```")[0].strip()
        elif "```" in raw_response:
            json_str = raw_response.split("```")[1].split("```")[0].strip()
        else:
            json_str = raw_response.strip()
        
        evolved_style = json.loads(json_str)
        
        # Ensure we keep the feedback history accurate
        evolved_style["feedback_history"] = current_style.get("feedback_history", {"positive": 0, "negative": 0})
        evolved_style["evolution_version"] = current_style.get("evolution_version", 0) + 1
        evolved_style["last_evolved_at"] = datetime.now(timezone.utc).isoformat()
        
        return evolved_style
        
    except Exception as e:
        print(f"Nova Lite evolution error: {e}")
        # Fallback: simple rule-based evolution
        return simple_evolution(current_style, liked_creations, disliked_creations)


def simple_evolution(current_style: dict, liked: list, disliked: list) -> dict:
    """Fallback rule-based evolution if Nova Lite fails."""
    evolved = current_style.copy()
    evolved["evolution_version"] = current_style.get("evolution_version", 0) + 1
    evolved["last_evolved_at"] = datetime.now(timezone.utc).isoformat()
    evolved["last_evolution_note"] = "Minor adjustment based on feedback patterns (rule-based fallback)"
    
    # Extract mood tags from liked/disliked
    liked_tags = []
    for item in liked:
        liked_tags.extend(item.get("mood_tags", []))
    
    disliked_tags = []
    for item in disliked:
        disliked_tags.extend(item.get("mood_tags", []))
    
    # Add liked tags to preferred tones (if not already there)
    for tag in liked_tags[:3]:
        if tag not in evolved["preferred_tones"]:
            evolved["preferred_tones"].append(tag)
    
    # Add disliked tags to avoided themes
    for tag in disliked_tags[:2]:
        if tag not in evolved.get("avoided_themes", []):
            evolved.setdefault("avoided_themes", []).append(tag)
    
    # Keep lists manageable
    evolved["preferred_tones"] = evolved["preferred_tones"][-6:]
    evolved["avoided_themes"] = evolved.get("avoided_themes", [])[-5:]
    
    return evolved


def save_style_dna(style_dna: dict):
    """Save evolved style DNA to S3."""
    s3.put_object(
        Bucket=STYLE_BUCKET,
        Key="style_dna.json",
        Body=json.dumps(style_dna, indent=2),
        ContentType="application/json"
    )


def archive_evolution(old_style: dict, new_style: dict):
    """Archive the evolution for historical tracking."""
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    version = new_style.get("evolution_version", 0)
    
    archive = {
        "timestamp": timestamp,
        "from_version": old_style.get("evolution_version", 0),
        "to_version": version,
        "old_style": old_style,
        "new_style": new_style,
        "evolution_note": new_style.get("last_evolution_note", "")
    }
    
    try:
        s3.put_object(
            Bucket=STYLE_BUCKET,
            Key=f"evolution_history/v{version}_{timestamp}.json",
            Body=json.dumps(archive, indent=2),
            ContentType="application/json"
        )
    except Exception as e:
        print(f"Failed to archive evolution: {e}")
