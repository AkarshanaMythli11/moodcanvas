"""
MoodCanvas Feedback Handler Lambda
====================================
Handles user feedback (👍/👎) and triggers style evolution.
"""

import boto3
import json
import os
from datetime import datetime, timezone
from decimal import Decimal

# AWS Clients
dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")
lambda_client = boto3.client("lambda")

# Environment variables
CREATIONS_TABLE = os.environ.get("CREATIONS_TABLE", "MoodCanvas-Creations")
STYLE_BUCKET = os.environ.get("STYLE_BUCKET", "moodcanvas-style-dna")
STYLE_EVOLVER_FUNCTION = os.environ.get("STYLE_EVOLVER_FUNCTION", "MoodCanvas-StyleEvolver")

# Feedback threshold to trigger style evolution
EVOLUTION_THRESHOLD = 5  # Every 5 feedbacks, evolve style


def lambda_handler(event, context):
    """Handle feedback submission."""
    
    # Parse request
    try:
        if isinstance(event.get("body"), str):
            body = json.loads(event["body"])
        else:
            body = event.get("body", event)
    except (json.JSONDecodeError, TypeError):
        return {
            "statusCode": 400,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Invalid request body"})
        }
    
    date = body.get("date")
    feedback_type = body.get("feedback")  # "like" or "dislike"
    feedback_reason = body.get("reason", "")  # Optional reason
    
    if not date or feedback_type not in ["like", "dislike"]:
        return {
            "statusCode": 400,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Missing 'date' or invalid 'feedback' (must be 'like' or 'dislike')"})
        }
    
    # Update creation feedback in DynamoDB
    table = dynamodb.Table(CREATIONS_TABLE)
    
    try:
        feedback_field = "likes" if feedback_type == "like" else "dislikes"
        
        response = table.update_item(
            Key={"date": date},
            UpdateExpression=f"SET feedback.{feedback_field} = feedback.{feedback_field} + :inc, feedback.last_feedback_at = :ts, feedback.last_reason = :reason",
            ExpressionAttributeValues={
                ":inc": 1,
                ":ts": datetime.now(timezone.utc).isoformat(),
                ":reason": feedback_reason
            },
            ReturnValues="ALL_NEW"
        )
        
        updated_item = response.get("Attributes", {})
        
    except Exception as e:
        print(f"DynamoDB error: {e}")
        return {
            "statusCode": 500,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Failed to save feedback"})
        }
    
    # Update style DNA feedback counters
    try:
        style_dna = load_style_dna()
        
        if feedback_type == "like":
            style_dna["feedback_history"]["positive"] += 1
        else:
            style_dna["feedback_history"]["negative"] += 1
        
        total_feedback = (
            style_dna["feedback_history"]["positive"] + 
            style_dna["feedback_history"]["negative"]
        )
        
        save_style_dna(style_dna)
        
        # Check if we should trigger style evolution
        if total_feedback % EVOLUTION_THRESHOLD == 0:
            trigger_style_evolution(style_dna, updated_item)
            
    except Exception as e:
        print(f"Style DNA update error: {e}")
    
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps({
            "message": f"Feedback '{feedback_type}' recorded for {date}",
            "total_likes": int(updated_item.get("feedback", {}).get("likes", 0)),
            "total_dislikes": int(updated_item.get("feedback", {}).get("dislikes", 0))
        }, default=str)
    }


def load_style_dna() -> dict:
    """Load style DNA from S3."""
    try:
        response = s3.get_object(Bucket=STYLE_BUCKET, Key="style_dna.json")
        return json.loads(response["Body"].read().decode())
    except Exception:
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


def save_style_dna(style_dna: dict):
    """Save style DNA to S3."""
    s3.put_object(
        Bucket=STYLE_BUCKET,
        Key="style_dna.json",
        Body=json.dumps(style_dna, indent=2),
        ContentType="application/json"
    )


def trigger_style_evolution(style_dna: dict, recent_creation: dict):
    """Trigger the style evolver Lambda."""
    try:
        lambda_client.invoke(
            FunctionName=STYLE_EVOLVER_FUNCTION,
            InvocationType="Event",  # Async
            Payload=json.dumps({
                "style_dna": style_dna,
                "recent_creation": json.loads(json.dumps(recent_creation, default=str))
            })
        )
        print("🧬 Style evolution triggered!")
    except Exception as e:
        print(f"Failed to trigger style evolution: {e}")
