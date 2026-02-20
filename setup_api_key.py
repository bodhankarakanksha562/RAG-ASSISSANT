#!/usr/bin/env python3
"""
API Key Setup Script
This script helps you add your OpenAI API key to the .env file securely.
"""

import os
import sys
from pathlib import Path

def setup_api_key():
    """Interactive script to set up OpenAI API key"""
    
    # Get project root directory
    project_root = Path(__file__).parent
    env_file = project_root / '.env'
    
    print("=" * 60)
    print("  OpenAI API Key Setup")
    print("=" * 60)
    print()
    
    # Check if .env exists
    if not env_file.exists():
        print("❌ Error: .env file not found!")
        print(f"   Expected location: {env_file}")
        return False
    
    # Read current .env content
    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        print(f"❌ Error reading .env file: {e}")
        return False
    
    # Check current API key
    current_key = None
    for i, line in enumerate(lines):
        if line.startswith('OPENAI_API_KEY='):
            current_key = line.split('=', 1)[1].strip()
            break
    
    if current_key and current_key != 'your_openai_api_key_here':
        print(f"⚠️  Current API key found: {current_key[:10]}...{current_key[-4:]}")
        response = input("   Do you want to replace it? (y/n): ").strip().lower()
        if response != 'y':
            print("   Keeping existing key.")
            return True
    
    print()
    print("📝 Instructions:")
    print("   1. Go to: https://platform.openai.com/account/api-keys")
    print("   2. Click 'Create new secret key'")
    print("   3. Copy the key (starts with 'sk-')")
    print()
    
    # Get API key from user
    api_key = input("🔑 Enter your OpenAI API key: ").strip()
    
    if not api_key:
        print("❌ No API key provided. Exiting.")
        return False
    
    # Validate key format
    if not api_key.startswith('sk-'):
        print("⚠️  Warning: API key should start with 'sk-'")
        response = input("   Continue anyway? (y/n): ").strip().lower()
        if response != 'y':
            return False
    
    # Update .env file
    updated = False
    new_lines = []
    for line in lines:
        if line.startswith('OPENAI_API_KEY='):
            new_lines.append(f'OPENAI_API_KEY={api_key}\n')
            updated = True
        else:
            new_lines.append(line)
    
    # If key wasn't found, add it
    if not updated:
        # Remove empty line at end if exists
        if lines and lines[-1].strip() == '':
            lines.pop()
        lines.append(f'\nOPENAI_API_KEY={api_key}\n')
        new_lines = lines
    
    # Write updated content
    try:
        with open(env_file, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        print()
        print("✅ API key successfully added to .env file!")
        print()
        print("📋 Next steps:")
        print("   1. Restart your Flask server:")
        print("      python app.py")
        print("   2. Test it at: http://localhost:5000/")
        print()
        return True
    except Exception as e:
        print(f"❌ Error writing to .env file: {e}")
        return False

def verify_setup():
    """Verify that API key is set correctly"""
    project_root = Path(__file__).parent
    env_file = project_root / '.env'
    
    if not env_file.exists():
        return False
    
    try:
        from dotenv import load_dotenv
        load_dotenv(env_file)
        api_key = os.getenv('OPENAI_API_KEY', '')
        
        if api_key and api_key != 'your_openai_api_key_here':
            return True
    except:
        pass
    
    return False

if __name__ == '__main__':
    print()
    if verify_setup():
        print("✅ API key is already configured!")
        print()
        response = input("Do you want to update it? (y/n): ").strip().lower()
        if response != 'y':
            sys.exit(0)
        print()
    
    success = setup_api_key()
    sys.exit(0 if success else 1)
