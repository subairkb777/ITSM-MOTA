#!/usr/bin/env python3
"""
Quick start script for MotaData API Client.
This script helps you test your connection and create your first request.
"""

import os
import sys
from getpass import getpass


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def get_input(prompt, default=None, required=True):
    """Get user input with optional default."""
    if default:
        prompt = f"{prompt} [{default}]: "
    else:
        prompt = f"{prompt}: "
    
    while True:
        value = input(prompt).strip()
        if value:
            return value
        elif default:
            return default
        elif not required:
            return None
        else:
            print("This field is required. Please try again.")


def main():
    """Main quick start function."""
    print_header("MotaData API Client - Quick Start")
    
    print("This script will help you:")
    print("  1. Configure your credentials")
    print("  2. Test your connection")
    print("  3. Create your first request")
    print("\nLet's get started!\n")
    
    # Get configuration
    print_header("Step 1: Configuration")
    
    print("Choose authentication method:")
    print("  1. API Key (recommended)")
    print("  2. OAuth 2.0")
    auth_choice = get_input("Enter choice (1 or 2)", "1")
    
    base_url = get_input("MotaData Server URL", "https://your-server.motadata.com")
    
    if auth_choice == "1":
        api_key = getpass("API Key: ")
        client_config = {
            "base_url": base_url,
            "api_key": api_key
        }
    else:
        client_id = get_input("Client ID")
        client_secret = getpass("Client Secret: ")
        username = get_input("Username")
        password = getpass("Password: ")
        client_config = {
            "base_url": base_url,
            "client_id": client_id,
            "client_secret": client_secret,
            "username": username,
            "password": password
        }
    
    # Test connection
    print_header("Step 2: Testing Connection")
    
    try:
        from motadata import MotaDataClient
        
        print("Initializing client...")
        client = MotaDataClient(**client_config)
        
        print("Testing authentication...")
        if client.authenticate():
            print("✅ Authentication successful!")
        else:
            print("❌ Authentication failed!")
            return
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nPlease check your credentials and try again.")
        return
    
    # Create first request
    print_header("Step 3: Create Your First Request")
    
    create_request = get_input("Would you like to create a test request? (y/n)", "y")
    
    if create_request.lower() != "y":
        print("\nGreat! You're all set up.")
        print("\nNext steps:")
        print("  - Check out examples/ folder for more usage examples")
        print("  - Read docs/API.md for complete API reference")
        print("  - Update .env file with your credentials for future use")
        return
    
    print("\nEnter request details:")
    subject = get_input("Subject", "Test Request from Quick Start")
    requester_email = get_input("Requester Email")
    description = get_input("Description", "This is a test request", required=False)
    priority = get_input("Priority (Low/Medium/High/Urgent)", "Medium")
    
    try:
        print("\nCreating request...")
        request = client.create_request(
            subject=subject,
            requester_email=requester_email,
            description=description,
            priority_name=priority
        )
        
        print("\n✅ Request created successfully!")
        print(f"\n  Request ID: {request.get('id')}")
        print(f"  Request Name: {request.get('name')}")
        print(f"  Subject: {request.get('subject')}")
        print(f"  Status: {request.get('statusName')}")
        print(f"  Priority: {request.get('priorityName')}")
        
        # Save credentials to .env
        save_env = get_input("\nWould you like to save these credentials to .env? (y/n)", "y")
        if save_env.lower() == "y":
            with open(".env", "w") as f:
                f.write(f"MOTADATA_BASE_URL={base_url}\n")
                if "api_key" in client_config:
                    f.write(f"MOTADATA_API_KEY={client_config['api_key']}\n")
                else:
                    f.write(f"MOTADATA_CLIENT_ID={client_config['client_id']}\n")
                    f.write(f"MOTADATA_CLIENT_SECRET={client_config['client_secret']}\n")
                    f.write(f"MOTADATA_USERNAME={client_config['username']}\n")
                    f.write(f"MOTADATA_PASSWORD={client_config['password']}\n")
            print("\n✅ Credentials saved to .env file")
        
    except Exception as e:
        print(f"\n❌ Error creating request: {e}")
        return
    
    # Success!
    print_header("Setup Complete! 🎉")
    
    print("Your MotaData API client is ready to use!")
    print("\nNext steps:")
    print("  1. Explore examples in examples/ folder")
    print("  2. Read the full API documentation in docs/API.md")
    print("  3. Try searching for requests:")
    print("     python -c \"from motadata import MotaDataClient; c = MotaDataClient.from_env(); print(c.search_requests())\"")
    print("\nHappy coding! 🚀\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)
