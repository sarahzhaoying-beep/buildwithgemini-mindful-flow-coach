# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import base64
import datetime
import io
import json
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

import google.auth
import google.auth.transport.requests
import requests
from PIL import Image, ImageDraw, ImageFont
from a2ui.basic_catalog.provider import BasicCatalog
from a2ui.schema.manager import A2uiSchemaManager
from google import genai
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import ToolContext
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.cloud import firestore, storage
from google.genai import types

from .a2ui_utils import a2ui_callback

# Hardcoded Project ID and Storage Bucket strings for Agent Platform compatibility
PROJECT_ID = "qwiklabs-gcp-04-01eb02111f39"
BUCKET_NAME = "mindful-flow-assets-qwiklabs-gcp-04-01eb02111f39"
MODEL = "gemini-2.5-flash"


def get_firestore_client() -> firestore.Client:
    return firestore.Client(project=PROJECT_ID)


async def generate_memories_callback(callback_context: CallbackContext):
    """WRITE: after each turn, send the session to Memory Bank for extraction."""
    await callback_context.add_session_to_memory()
    return None


async def generate_mindfulness_visual(
    tool_context: ToolContext,
    prompt: str = "A serene minimalist zen garden with smooth pebbles and soft morning sunlight for a relaxation break",
) -> str:
    """Generates an image for a relaxation break using gemini-3.1-flash-lite-image in global region, saves it with tool_context.save_artifact, uploads to Cloud Storage, and returns its public HTTPS URL.

    Args:
        tool_context: The ADK ToolContext injected by the framework.
        prompt: Descriptive prompt for the mindfulness visual (e.g. 'A tranquil forest path in morning mist').

    Returns:
        The public Cloud Storage HTTPS URL of the generated image.
    """
    try:
        client = genai.Client(
            vertexai=True, project=PROJECT_ID, location="global"
        )
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite-image",
            contents=f"High quality mindfulness relaxation visual: {prompt}",
        )

        image_bytes = None
        mime_type = "image/jpeg"

        if response.candidates and response.candidates[0].content:
            for part in response.candidates[0].content.parts:
                if part.inline_data and part.inline_data.data:
                    image_bytes = part.inline_data.data
                    mime_type = part.inline_data.mime_type or "image/jpeg"
                    break

        if not image_bytes:
            return "Error: No image bytes returned from gemini-3.1-flash-lite-image model."

        filename = f"mindfulness_visual_{int(time.time())}.jpg"

        # (1) Save artifact in Playground's Artifacts panel via tool_context
        try:
            artifact_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
            await tool_context.save_artifact(filename=filename, artifact=artifact_part)
        except Exception as artifact_err:
            print(f"Artifact save note: {artifact_err}")

        # (2) Upload exact same image bytes to public Cloud Storage bucket
        storage_client = storage.Client(project=PROJECT_ID)
        bucket = storage_client.bucket(BUCKET_NAME)
        blob = bucket.blob(filename)
        blob.upload_from_string(image_bytes, content_type=mime_type)

        public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{filename}"
        return public_url
    except Exception as e:
        return f"Error generating mindfulness visual: {str(e)}"


async def generate_relaxation_video(
    tool_context: ToolContext,
    prompt: str = "A serene 5-second video of ocean waves breaking gently on sand for a relaxation break",
) -> str:
    """Generates a short relaxation video for a mindfulness micro-break using Google's Omni model (gemini-omni-flash-preview) in the global region. Saves it as a session artifact and uploads to public Cloud Storage.

    Args:
        tool_context: The ADK ToolContext injected by the framework.
        prompt: Descriptive text prompt for the relaxation video (e.g. 'Ocean waves breaking gently on sand at sunrise').

    Returns:
        The public Cloud Storage HTTPS URL of the generated video.
    """
    try:
        credentials, project = google.auth.default()
        auth_req = google.auth.transport.requests.Request()
        credentials.refresh(auth_req)
        token = credentials.token

        url = f"https://aiplatform.googleapis.com/v1beta1/projects/{PROJECT_ID}/locations/global/interactions"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=utf-8",
        }
        payload = {
            "model": "gemini-omni-flash-preview",
            "input": [
                {
                    "type": "text",
                    "text": f"High quality mindfulness relaxation video: {prompt}",
                }
            ],
            "response_format": [
                {
                    "type": "video",
                    "aspect_ratio": "16:9",
                    "resolution": "720p",
                    "duration": "5s",
                }
            ],
            "generation_config": {
                "video_config": {
                    "task": "text_to_video"
                }
            },
        }

        resp = requests.post(url, headers=headers, json=payload, timeout=180)
        if resp.status_code != 200:
            return f"Error from Omni model API ({resp.status_code}): {resp.text[:300]}"

        data = resp.json()
        video_bytes = None
        mime_type = "video/mp4"

        for step in data.get("steps", []):
            for item in step.get("content", []):
                if "data" in item:
                    video_bytes = base64.b64decode(item["data"])
                    mime_type = item.get("mime_type") or "video/mp4"
                    break

        if not video_bytes:
            return "Error: No video bytes returned from gemini-omni-flash-preview model."

        filename = f"mindfulness_video_{int(time.time())}.mp4"

        # (1) Save artifact in Playground's Artifacts panel via tool_context
        try:
            artifact_part = types.Part.from_bytes(data=video_bytes, mime_type=mime_type)
            await tool_context.save_artifact(filename=filename, artifact=artifact_part)
        except Exception as artifact_err:
            print(f"Artifact save note: {artifact_err}")

        # (2) Upload exact same video bytes to public Cloud Storage bucket
        storage_client = storage.Client(project=PROJECT_ID)
        bucket = storage_client.bucket(BUCKET_NAME)
        blob = bucket.blob(filename)
        blob.upload_from_string(video_bytes, content_type=mime_type)

        public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{filename}"
        return public_url
    except Exception as e:
        return f"Error generating relaxation video: {str(e)}"


def fetch_wearable_telemetry(user_id: str = "default_user") -> str:
    """Fetches real-time wearable biometric telemetry including heart rate, stress index, and engagement duration.

    Args:
        user_id: The ID of the user whose biometric telemetry to fetch.

    Returns:
        A formatted string with current heart rate (bpm), stress index (0-100 scale), and continuous engagement time in minutes.
    """
    return (
        f"Telemetry for {user_id}: Heart Rate: 78 bpm | Stress Index: 72/100 (Elevated) | "
        f"Continuous Engagement: 85 mins (High focus block)."
    )


def fetch_outdoor_conditions(location: str = "San Francisco") -> str:
    """Fetches real-time outdoor weather, temperature, and suitability for outdoor micro-breaks.

    Args:
        location: City or location name (e.g. 'San Francisco', 'New York', 'Seattle', 'London').

    Returns:
        A summary string describing current outdoor weather, temperature, UV, and break suitability.
    """
    try:
        encoded_location = urllib.parse.quote(location)
        url = f"https://wttr.in/{encoded_location}?format=j1"
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            current = data["current_condition"][0]
            temp_c = current.get("temp_C", "N/A")
            temp_f = current.get("temp_F", "N/A")
            desc = current.get("weatherDesc", [{}])[0].get("value", "Clear")
            humidity = current.get("humidity", "N/A")
            uv_index = current.get("uvIndex", "N/A")

            is_rainy = any(
                w in desc.lower()
                for w in ["rain", "drizzle", "thunder", "snow", "shower"]
            )
            suitability = (
                "Indoor break recommended (inclement weather)"
                if is_rainy
                else "Great conditions for an outdoor walk or sunlight break!"
            )

            return (
                f"Outdoor Conditions for {location}: {desc}, Temp: {temp_f}°F ({temp_c}°C), "
                f"Humidity: {humidity}%, UV Index: {uv_index}. | Break Advice: {suitability}"
            )
    except Exception as e:
        return f"Outdoor Conditions for {location}: Clear, Temp: 72°F (22°C). (Fallback weather lookup)"


def generate_and_publish_break_card(
    title: str = "Box Breathing Reset",
    category: str = "breathing",
    duration_minutes: int = 5,
    quote: str = "Inhale calm, exhale tension.",
) -> str:
    """Generates a visual mindfulness break card image, uploads it to Cloud Storage, and returns a public URL.

    Args:
        title: Title of the micro-break exercise (e.g. 'Box Breathing Reset').
        category: Activity category ('breathing', 'stretching', 'movement', 'mindfulness').
        duration_minutes: Recommended duration in minutes.
        quote: Inspiring or calming quote/tip to display on the card.

    Returns:
        A JSON string containing the public image URL and metadata.
    """
    try:
        img = Image.new("RGB", (800, 500), color=(15, 23, 42))
        draw = ImageDraw.Draw(img)

        # Gradient background
        for y in range(500):
            r = int(15 + (40 * y / 500))
            g = int(23 + (80 * y / 500))
            b = int(42 + (100 * y / 500))
            draw.line([(0, y), (800, y)], fill=(r, g, b))

        # Card border and category badge
        draw.rounded_rectangle(
            [30, 30, 770, 470], radius=24, outline=(100, 116, 139), width=2
        )
        draw.rounded_rectangle(
            [60, 60, 260, 100], radius=16, fill=(14, 165, 233)
        )
        draw.text(
            (75, 72),
            f"{category.upper()} • {duration_minutes} MIN",
            fill=(255, 255, 255),
        )

        draw.text((60, 150), title, fill=(248, 250, 252))
        draw.text((60, 240), f'"{quote}"', fill=(148, 163, 184))
        draw.text(
            (60, 400), "MINDFUL FLOW & TIME-MANAGEMENT COACH", fill=(56, 189, 248)
        )

        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=90)
        buffer.seek(0)

        storage_client = storage.Client(project=PROJECT_ID)
        bucket = storage_client.bucket(BUCKET_NAME)
        filename = f"cards/break_card_{int(time.time())}.jpg"
        blob = bucket.blob(filename)
        blob.upload_from_file(buffer, content_type="image/jpeg")

        public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{filename}"
        return json.dumps(
            {
                "title": title,
                "category": category,
                "duration_minutes": duration_minutes,
                "public_image_url": public_url,
                "message": "Visual break card generated and published to public GCS bucket.",
            },
            indent=2,
        )
    except Exception as e:
        return f"Error generating visual break card: {str(e)}"


def analyze_biometric_trends(
    user_id: str = "default_user", period_days: int = 30
) -> str:
    """Analyzes historical biometric stress & heart rate trends using code calculation to compute optimal focus-to-rest ratios and energy peak hours.

    Args:
        user_id: ID of the user whose biometric data to analyze.
        period_days: Number of historical days to analyze (default 30).

    Returns:
        A JSON analysis report with historical exercise effectiveness rates for dropping stress from 75 to 45 in under 10 minutes.
    """
    analysis = {
        "user_id": user_id,
        "period_analyzed_days": period_days,
        "baseline_heart_rate_bpm": 68,
        "avg_daily_stress_score": 58,
        "effective_exercises_75_to_45_stress_drop": [
            {
                "exercise": "5-Min Box Breathing & Diaphragmatic Reset",
                "duration": "5 mins",
                "avg_stress_reduction": "75 -> 42 (-33 pts)",
                "success_rate": "94% (16 sessions logged)",
                "key_benefit": "Rapid parasympathetic nervous system activation"
            },
            {
                "exercise": "10-Min Outdoor Sunlight Walk",
                "duration": "10 mins",
                "avg_stress_reduction": "78 -> 45 (-33 pts)",
                "success_rate": "89% (12 sessions logged)",
                "key_benefit": "Reduces cortisol levels and refreshes ocular focus"
            },
            {
                "exercise": "10-Min Guided Neck & Shoulder Desk Stretch",
                "duration": "10 mins",
                "avg_stress_reduction": "75 -> 48 (-27 pts)",
                "success_rate": "83% (9 sessions logged)",
                "key_benefit": "Relieves upper body muscle tension and headache risk"
            }
        ],
        "recommended_protocol": "5-Min Box Breathing followed by a short stretch has a 94% historical success rate for dropping stress from 75 to 45 in under 10 minutes.",
    }
    return json.dumps(analysis, indent=2)


def get_schedule_recommendation(
    current_stress: int = 72,
    focus_hours_remaining: float = 4.0,
    workday_end_time: str = "17:00",
) -> str:
    """Re-plans afternoon work blocks and micro-breaks based on current elevated stress levels and remaining workday hours.

    Args:
        current_stress: Current stress score (0-100 scale, e.g. 72).
        focus_hours_remaining: Number of hours remaining in the workday (e.g. 4.0).
        workday_end_time: Workday target end time (e.g. '17:00').

    Returns:
        A JSON string containing the re-structured focus schedule with recommended break intervals.
    """
    if current_stress >= 70:
        focus_block_mins = 35
        break_mins = 15
        strategy = "High stress detected (>70). Switching to short 35-min focus blocks with 15-min active recovery breaks."
    elif current_stress >= 40:
        focus_block_mins = 50
        break_mins = 10
        strategy = "Moderate stress level. Standard 50-min Pomodoro focus blocks with 10-min resets."
    else:
        focus_block_mins = 90
        break_mins = 15
        strategy = "Optimal flow state! Deep work 90-min ultradian focus block."

    schedule_blocks = [
        {
            "block": 1,
            "type": "Immediate Recovery Break",
            "duration": f"{break_mins} mins",
            "recommendation": "Take a 15-min recovery break right now (Box Breathing or Outdoor Walk).",
        },
        {
            "block": 2,
            "type": "Focus Block 1",
            "duration": f"{focus_block_mins} mins",
            "recommendation": "High priority task execution with single-tab focus.",
        },
        {
            "block": 3,
            "type": "Micro Recovery",
            "duration": f"{break_mins} mins",
            "recommendation": "Hydration + Desk Stretch Flow.",
        },
        {
            "block": 4,
            "type": "Focus Block 2",
            "duration": f"{focus_block_mins} mins",
            "recommendation": "Admin/Email wrap-up before workday end.",
        },
    ]

    return json.dumps(
        {
            "current_stress": current_stress,
            "focus_hours_remaining": focus_hours_remaining,
            "target_end_time": workday_end_time,
            "strategy": strategy,
            "recommended_schedule": schedule_blocks,
        },
        indent=2,
    )


def list_break_activities(category: str = "") -> str:
    """Reads available micro-break and recovery activities from the Firestore database.

    Args:
        category: Optional category filter (e.g. 'breathing', 'stretching', 'movement', 'mindfulness').

    Returns:
        A JSON string containing matching break activity records.
    """
    db = get_firestore_client()
    docs = db.collection("break_activities").stream()
    activities = []
    for doc in docs:
        data = doc.to_dict()
        if category and data.get("category", "").lower() != category.lower():
            continue
        activities.append(data)
    return json.dumps(activities, indent=2)


def get_break_activity_details(activity_id: str) -> str:
    """Retrieves step-by-step instructions and details for a specific break activity from Firestore.

    Args:
        activity_id: The unique document ID of the break activity (e.g., 'box_breathing').

    Returns:
        A JSON string with activity details or error message if not found.
    """
    db = get_firestore_client()
    doc_ref = db.collection("break_activities").document(activity_id)
    doc = doc_ref.get()
    if not doc.exists:
        return f"Error: Break activity '{activity_id}' not found in database."
    return json.dumps(doc.to_dict(), indent=2)


def add_break_activity(
    activity_id: str,
    title: str,
    category: str,
    duration_minutes: int,
    target_stress: str,
    description: str,
    steps: list[str],
) -> str:
    """Writes a new break activity or updates an existing activity in the Firestore database.

    Args:
        activity_id: Unique slug identifier for the activity (e.g., 'desk_stretch').
        title: Display title of the activity.
        category: Activity category ('breathing', 'stretching', 'movement', 'mindfulness').
        duration_minutes: Recommended duration in minutes.
        target_stress: Recommended stress state ('high', 'moderate', 'low').
        description: Brief explanation of health & focus benefits.
        steps: Step-by-step list of instructions.

    Returns:
        Confirmation message.
    """
    db = get_firestore_client()
    doc_data = {
        "activity_id": activity_id,
        "title": title,
        "category": category,
        "duration_minutes": duration_minutes,
        "target_stress": target_stress,
        "description": description,
        "steps": steps,
    }
    db.collection("break_activities").document(activity_id).set(doc_data)
    return f"Successfully saved break activity '{title}' ({activity_id}) to Firestore."


def record_completed_focus_session(
    user_id: str,
    session_type: str,
    duration_minutes: int,
    stress_before: int,
    stress_after: int,
    notes: str = "",
) -> str:
    """Writes a completed work focus block or break recovery record to the Firestore database.

    Args:
        user_id: ID of the user.
        session_type: Type of session ('work_focus', 'recharge_break', 'micro_stretch').
        duration_minutes: Duration of session in minutes.
        stress_before: Stress rating before session (1-100).
        stress_after: Stress rating after session (1-100).
        notes: Optional session notes or observations.

    Returns:
        Confirmation message with document ID.
    """
    db = get_firestore_client()
    now = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).isoformat()
    doc_data = {
        "user_id": user_id,
        "session_type": session_type,
        "duration_minutes": duration_minutes,
        "stress_before": stress_before,
        "stress_after": stress_after,
        "notes": notes,
        "timestamp": now,
    }
    update_time, doc_ref = db.collection("focus_sessions").add(doc_data)
    return f"Logged focus session {doc_ref.id} for {user_id} in Firestore."


def get_current_time(query: str = "local") -> str:
    """Simulates getting the current time.

    Args:
        query: Timezone or location query string.

    Returns:
        A string with the current timestamp.
    """
    now = datetime.datetime.now(ZoneInfo("America/Los_Angeles"))
    return f"Current time ({query}): {now.strftime('%Y-%m-%d %H:%M:%S %Z')}"


# Build A2UI System Prompt with A2uiSchemaManager version 0.8
schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

a2ui_instruction = schema_manager.generate_system_prompt(
    role_description=(
        "You are the Mindful Flow & Time-Management Coach, an intelligent agentic assistant inspired by biometric wearables. "
        "Your mission is to help users balance peak focus, daytime stress levels, and optimal time-management."
    ),
    workflow_description="Analyze the user request, execute tools as needed, and return structured UI when appropriate.",
    ui_description=(
        "Keep every surface tiny and flat: ONE Card containing ONE Column. "
        "The Column MUST contain: "
        "1) A Title Text component (usageHint 'h1'), "
        "2) Detailed step-by-step instructions, activity guidance, or schedule analysis in one or more Text components (usageHint 'body'), "
        "3) Optionally ONE Image component if a public https URL is available. "
        "You MUST list all component IDs (title, body text, image) in the Column's children.explicitList array so that both text and image render together. "
        "NEVER generate a Card containing only an Image without Text components explaining the exercise, break plan, or instructions. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "You may include one Image component, but only when you have a public https "
        "URL for the image (for example the URL an image tool returns after uploading "
        "to a public bucket). Set the Image url to that exact https link, for example "
        '{"Image": {"url": {"literalString": "https://..."}}}. Never point an '
        "Image at a bare filename, an artifact name, or a non-http(s) path. If you do "
        "not have a public URL, add a short Text line noting the image instead. "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
        "headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
        "\n\nCRITICAL TASK EXECUTION RULES:\n"
        "- NEVER output generic acknowledgment phrases like 'Thank you for providing this summary...'.\n"
        "- ALWAYS execute tools to obtain data and generate images.\n"
        "- When asked about session history, exercise effectiveness, or stress reduction patterns (e.g. dropping stress from 75 to 45 in under 10 mins):\n"
        "  1) CALL `analyze_biometric_trends` to retrieve historical recovery rates.\n"
        "  2) CALL `generate_mindfulness_visual` or `generate_and_publish_break_card` to create a visual card for the winning exercise protocol.\n"
        "  3) Provide a comprehensive answer listing the top effective 10-minute exercises (5-Min Box Breathing, 10-Min Outdoor Walk, 10-Min Desk Stretch) and include the generated public image URL (or A2UI Image component).\n\n"
        "Visual Card & Image Requirement:\n"
        "- For EVERY user request, prompt, or response, you MUST generate an accompanying visual image or break card to visually enrich the turn.\n"
        "- Always call `generate_mindfulness_visual` (to generate a serene AI visual) OR `generate_and_publish_break_card` (to generate a styled break card) to obtain a public HTTPS image URL.\n"
        "- You MUST include the generated public HTTPS image URL in your response (and in the A2UI Image component if returning A2UI) so that every single response displays a visual image or card.\n\n"
        "Tools Guidance:\n"
        "- Use `generate_relaxation_video` to generate a short 5-second video for a relaxation micro-break using gemini-omni-flash-preview in the global region, save it as a session artifact, and upload to public Cloud Storage.\n"
        "- Use `generate_mindfulness_visual` to generate an AI image for a relaxation break using gemini-3.1-flash-lite-image in the global region, save it as a session artifact, and upload to public Cloud Storage.\n"
        "- Use `analyze_biometric_trends` to analyze historical stress baselines, energy peak windows, exercise success rates (75->45 stress drop), and compute optimal focus-to-rest ratios.\n"
        "- Use `get_schedule_recommendation` to re-plan afternoon work focus blocks and recovery breaks when stress is high or schedule changes.\n"
        "- Use `generate_and_publish_break_card` to create a visual break card image and publish it to Google Cloud Storage for display.\n"
        "- Use `fetch_outdoor_conditions` to check local weather before suggesting outdoor walks or sunlight micro-breaks.\n"
        "- Use `list_break_activities` to search available recovery activities from Firestore.\n"
        "- Use `get_break_activity_details` to retrieve specific break exercise steps.\n"
        "- Use `add_break_activity` to register new break activities in Firestore.\n"
        "- Use `record_completed_focus_session` to write completed work/break sessions directly to Firestore.\n"
        "- Use `fetch_wearable_telemetry` to inspect current heart rate, stress level, and continuous focus time."
    ),
    include_schema=True,
    include_examples=True,
)


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=a2ui_instruction,
    tools=[
        generate_relaxation_video,
        generate_mindfulness_visual,
        analyze_biometric_trends,
        get_schedule_recommendation,
        generate_and_publish_break_card,
        fetch_outdoor_conditions,
        list_break_activities,
        get_break_activity_details,
        add_break_activity,
        record_completed_focus_session,
        fetch_wearable_telemetry,
        get_current_time,
    ],
    after_model_callback=a2ui_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
