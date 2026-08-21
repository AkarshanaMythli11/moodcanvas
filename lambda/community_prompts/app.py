"""
MoodCanvas Community Prompts Lambda
=====================================
CRUD operations for community-submitted creative prompts.
"""

import boto3
import json
import os
import uuid
from datetime import datetime, timezone

# AWS Clients
dynamodb = boto3.resource("dynamodb")

# Environment
PROMPTS_TABLE = os.environ.get("PROMPTS_TABLE", "MoodCanvas-CommunityPrompts")


def lambda_handler(event, context):
    """Handle community prompt operations."""
    
    http_method = event.get("httpMethod", event.get("requestContext", {}).get("http", {}).get("method", "GET"))
    
    if http_method == "GET":
        return get_prompts(event)
    elif http_method == "POST":
        return submit_prompt(event)
    elif http_method == "DELETE":
        return delete_prompt(event)
    else:
        return {
            "statusCode": 405,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Method not allowed"})
        }


def get_prompts(event):
    """Get all community prompts (most recent first)."""
    table = dynamodb.Table(PROMPTS_TABLE)
    
    try:
        response = table.scan(Limit=50)
        items = response.get("Items", [])
        
        # Sort by timestamp descending
        items.sort(key=lambda x: x.get("submitted_at", ""), reverse=True)
        
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({
                "prompts": [{
                    "id": item.get("prompt_id"),
                    "text": item.get("prompt_text"),
                    "author": item.get("author", "Anonymous"),
                    "submitted_at": item.get("submitted_at"),
                    "times_used": int(item.get("times_used", 0)),
                    "votes": int(item.get("votes", 0))
                } for item in items]
            }, default=str)
        }
    except Exception as e:
        print(f"Error fetching prompts: {e}")
        return {
            "statusCode": 500,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Failed to fetch prompts"})
        }


def submit_prompt(event):
    """Submit a new community prompt."""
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
    
    prompt_text = body.get("prompt_text", "").strip()
    author = body.get("author", "Anonymous").strip()
    
    if not prompt_text or len(prompt_text) < 5:
        return {
            "statusCode": 400,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Prompt must be at least 5 characters"})
        }
    
    if len(prompt_text) > 200:
        return {
            "statusCode": 400,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Prompt must be under 200 characters"})
        }
    
    table = dynamodb.Table(PROMPTS_TABLE)
    prompt_id = str(uuid.uuid4())[:8]
    
    item = {
        "prompt_id": prompt_id,
        "prompt_text": prompt_text,
        "author": author[:50],
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        "times_used": 0,
        "votes": 0
    }
    
    try:
        table.put_item(Item=item)
        return {
            "statusCode": 201,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({
                "message": "Prompt submitted successfully!",
                "prompt": item
            })
        }
    except Exception as e:
        print(f"Error saving prompt: {e}")
        return {
            "statusCode": 500,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Failed to save prompt"})
        }


def delete_prompt(event):
    """Delete a community prompt by ID."""
    params = event.get("queryStringParameters", {}) or {}
    prompt_id = params.get("id")
    
    if not prompt_id:
        return {
            "statusCode": 400,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Missing prompt 'id' parameter"})
        }
    
    table = dynamodb.Table(PROMPTS_TABLE)
    
    try:
        table.delete_item(Key={"prompt_id": prompt_id})
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({"message": f"Prompt {prompt_id} deleted"})
        }
    except Exception as e:
        print(f"Error deleting prompt: {e}")
        return {
            "statusCode": 500,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": "Failed to delete prompt"})
        }
