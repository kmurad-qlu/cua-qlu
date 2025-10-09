#!/usr/bin/env python3
"""
Quick script to update the LinkedIn post URL
"""

import json
from pathlib import Path

def update_post_url():
    print("\n" + "="*70)
    print("📝 UPDATE LINKEDIN POST URL")
    print("="*70)
    
    config_file = Path("hiring_data/current_job_post.json")
    
    if not config_file.exists():
        print("❌ Error: hiring_data/current_job_post.json not found!")
        return
    
    # Read current data
    with open(config_file) as f:
        data = json.load(f)
    
    print(f"\nCurrent URL:")
    print(f"  {data['url']}")
    
    print("\n" + "-"*70)
    print("How to get the correct URL:")
    print("  1. Go to your LinkedIn post")
    print("  2. Click on the post (or timestamp)")
    print("  3. Copy the URL from the address bar")
    print("\nCorrect URL format:")
    print("  ✅ https://www.linkedin.com/posts/yourname_activity-...")
    print("  ✅ https://www.linkedin.com/feed/update/urn:li:activity:...")
    print("-"*70)
    
    # Get new URL
    new_url = input("\n📋 Paste your correct LinkedIn post URL: ").strip()
    
    if not new_url:
        print("❌ No URL provided. Cancelled.")
        return
    
    # Validate URL
    if "linkedin.com" not in new_url:
        print("❌ Error: This doesn't look like a LinkedIn URL!")
        return
    
    if "/posts/" not in new_url and "/feed/update/" not in new_url:
        print("⚠️  Warning: This might not be a direct post URL!")
        confirm = input("Continue anyway? (yes/no): ").strip().lower()
        if confirm != "yes":
            print("Cancelled.")
            return
    
    # Update URL
    data['url'] = new_url
    
    # Save
    with open(config_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    print("\n" + "="*70)
    print("✅ SUCCESS! URL updated!")
    print("="*70)
    print(f"New URL: {new_url}")
    print("\n💡 The cron job will use this URL on the next check (within 1 minute)")
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        update_post_url()
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
    except Exception as e:
        print(f"\n❌ Error: {e}")



