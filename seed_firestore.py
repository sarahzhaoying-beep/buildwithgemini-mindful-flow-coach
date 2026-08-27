import os
from google.cloud import firestore

# Hardcoded Project ID string as required for Agent Platform compatibility
PROJECT_ID = "qwiklabs-gcp-04-01eb02111f39"


def seed_database():
    print(f"Connecting to Firestore using project ID: {PROJECT_ID}")
    db = firestore.Client(project=PROJECT_ID)

    activities_ref = db.collection("break_activities")

    seeded_activities = [
        {
            "activity_id": "box_breathing",
            "title": "Box Breathing Reset",
            "category": "breathing",
            "duration_minutes": 5,
            "target_stress": "high",
            "description": "A 4-4-4-4 rhythm breathing exercise that lowers heart rate and suppresses panic/stress spikes.",
            "steps": [
                "Inhale through nose for 4s",
                "Hold breath for 4s",
                "Exhale slowly for 4s",
                "Pause for 4s",
                "Repeat for 5 minutes",
            ],
        },
        {
            "activity_id": "progressive_muscle_relaxation",
            "title": "Progressive Muscle Relaxation",
            "category": "mindfulness",
            "duration_minutes": 10,
            "target_stress": "high",
            "description": "Systematically tense and release muscle groups from shoulders to toes to discharge physical tension.",
            "steps": [
                "Shrug shoulders up for 5s, release",
                "Clench hands into fists for 5s, release",
                "Tighten core for 5s, release",
            ],
        },
        {
            "activity_id": "micro_walk",
            "title": "Hydration & Sunlight Walk",
            "category": "movement",
            "duration_minutes": 7,
            "target_stress": "moderate",
            "description": "Step away from screens, drink a glass of water, and get 5 minutes of natural sunlight to reset circadian focus.",
            "steps": [
                "Stand up from desk",
                "Drink 250ml water",
                "Walk outdoors or by a sunlit window",
                "Refocus eyes on distant horizon",
            ],
        },
        {
            "activity_id": "desk_stretch_flow",
            "title": "5-Min Desk Neck & Shoulder Stretch",
            "category": "stretching",
            "duration_minutes": 5,
            "target_stress": "moderate",
            "description": "Simple physical mobility stretch to relieve upper back and neck tightness caused by prolonged coding/typing.",
            "steps": [
                "Gentle neck rolls (30s)",
                "Seated torso twist (1 min)",
                "Overhead triceps stretch (1 min)",
                "Wrist & forearm rolls (1 min)",
            ],
        },
    ]

    for item in seeded_activities:
        doc_ref = activities_ref.document(item["activity_id"])
        doc_ref.set(item)
        print(f"Seeded activity: {item['title']} ({item['activity_id']})")

    print("Firestore seeding completed successfully!")


if __name__ == "__main__":
    seed_database()
