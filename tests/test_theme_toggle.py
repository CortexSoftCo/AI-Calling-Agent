#!/usr/bin/env python3
"""
Test script to verify theme toggle functionality
"""

import webbrowser
import time
import os

def test_theme_toggle():
    """Test the theme toggle functionality"""
    print("🧪 Testing theme toggle functionality...")
    
    # Get the current directory
    current_dir = os.getcwd()
    landing_file = os.path.join(current_dir, 'templates', 'landing.html')
    
    if not os.path.exists(landing_file):
        print("❌ Landing page not found!")
        return False
    
    print("✅ Landing page found")
    print("🌐 Opening landing page in browser...")
    
    # Open the landing page in browser
    file_url = f"file://{landing_file}"
    webbrowser.open(file_url)
    
    print("\n📋 Manual Testing Instructions:")
    print("1. Look for the theme toggle button in the top-right corner")
    print("2. Click the button to toggle between dark and light themes")
    print("3. Check the browser console (F12) for any error messages")
    print("4. Verify that:")
    print("   - The button changes icon (moon ↔ sun)")
    print("   - The page background changes color")
    print("   - The theme persists after page refresh")
    print("   - The button responds to keyboard (Tab + Enter/Space)")
    
    print("\n🔍 Expected Behavior:")
    print("- Dark theme: Moon icon, dark background")
    print("- Light theme: Sun icon, light background")
    print("- Smooth transitions between themes")
    print("- Theme preference saved in localStorage")
    
    return True

if __name__ == "__main__":
    success = test_theme_toggle()
    
    if success:
        print("\n✅ Test setup completed!")
        print("Please manually test the theme toggle functionality in your browser.")
    else:
        print("\n❌ Test setup failed!")
