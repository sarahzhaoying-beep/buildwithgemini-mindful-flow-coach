import asyncio
import os
import shutil
import time
from playwright.async_api import async_playwright

async def record_demo():
    video_dir = "/tmp/demo_video_raw"
    os.makedirs(video_dir, exist_ok=True)
    
    print("Launching Playwright Chromium...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox"]
        )
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            record_video_dir=video_dir,
            record_video_size={"width": 1280, "height": 800}
        )
        
        page = await context.new_page()
        print("Navigating to http://localhost:8080...")
        await page.goto("http://localhost:8080", wait_until="networkidle")
        await asyncio.sleep(2)
        
        # --- Prompt 1 ---
        prompt1 = "Hi! My stress level is elevated (78/100) after 90 mins of focus. Check my telemetry & recommend a 5-min micro-break."
        print(f"Typing Prompt 1: {prompt1}")
        await page.fill("#input", "")
        for char in prompt1:
            await page.type("#input", char, delay=35)
            await asyncio.sleep(0.02)
        await asyncio.sleep(0.5)
        
        print("Submitting Prompt 1...")
        await page.click("button[type='submit']")
        
        # Wait for agent response bubble (excluding 'Thinking...')
        print("Waiting for response to Prompt 1...")
        start_time = time.time()
        while time.time() - start_time < 45:
            bubbles = await page.query_selector_all(".msg-wrapper.agent .bubble")
            if len(bubbles) >= 1:
                text = await bubbles[0].inner_text()
                if "Thinking..." not in text and len(text.strip()) > 10:
                    print("Received Prompt 1 response!")
                    break
            await asyncio.sleep(1)
            
        await asyncio.sleep(4) # Let viewer read response
        
        # --- Prompt 2 ---
        prompt2 = "Based on my logged session history, which exercises have been most effective for dropping my stress from 75 to 45 in under 10 minutes? Summarize the pattern and generate a visual recovery card for me."
        print(f"Typing Prompt 2: {prompt2}")
        await page.fill("#input", "")
        for char in prompt2:
            await page.type("#input", char, delay=35)
            await asyncio.sleep(0.02)
        await asyncio.sleep(0.5)
        
        print("Submitting Prompt 2...")
        await page.click("button[type='submit']")
        
        # Wait for second agent response bubble
        print("Waiting for response to Prompt 2 (video generation + weather lookup)...")
        start_time = time.time()
        while time.time() - start_time < 90:
            bubbles = await page.query_selector_all(".msg-wrapper.agent .bubble")
            if len(bubbles) >= 2:
                text = await bubbles[1].inner_text()
                if "Thinking..." not in text and len(text.strip()) > 10:
                    print("Received Prompt 2 response!")
                    break
            await asyncio.sleep(2)
            
        await asyncio.sleep(6) # Let viewer see generated response & links
        
        await context.close()
        await browser.close()
        print("Browser context closed, video file flushed.")

    # Find the recorded video file
    video_files = [os.path.join(video_dir, f) for f in os.listdir(video_dir) if f.endswith(".webm")]
    if video_files:
        raw_video = video_files[0]
        print(f"Recorded raw video: {raw_video}")
        
        output_mp4 = "/config/.gemini/antigravity/brain/3503b42b-c21b-48ea-beb4-263bf5b06f7c/demo_video.mp4"
        output_webm = "/config/.gemini/antigravity/brain/3503b42b-c21b-48ea-beb4-263bf5b06f7c/demo_video.webm"
        
        shutil.copy(raw_video, output_webm)
        print(f"Copied webm video to artifact directory: {output_webm}")
        
        # Convert webm to mp4 using ffmpeg for maximum compatibility
        cmd = f"ffmpeg -y -i {raw_video} -c:v libx264 -pix_fmt yuv420p -crf 23 {output_mp4}"
        os.system(cmd)
        print(f"Converted mp4 video saved to artifact directory: {output_mp4}")
    else:
        print("No video file found in video_dir!")

if __name__ == "__main__":
    asyncio.run(record_demo())
