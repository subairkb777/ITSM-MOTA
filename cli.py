#!/usr/bin/env python3
"""
Command-line interface for MotaData API.
"""

import argparse
import json
import sys
from motadata import MotaDataClient
from motadata.exceptions import MotaDataError


def create_client():
    """Create MotaData client from environment."""
    try:
        return MotaDataClient.from_env()
    except Exception as e:
        print(f"Error: Failed to initialize client: {e}", file=sys.stderr)
        print("Make sure your .env file is configured correctly.", file=sys.stderr)
        sys.exit(1)


def cmd_create(args):
    """Create a new request."""
    client = create_client()
    
    try:
        request = client.create_request(
            subject=args.subject,
            requester_email=args.requester,
            description=args.description,
            priority_name=args.priority,
            urgency_name=args.urgency,
            category_name=args.category,
            tags=args.tags.split(",") if args.tags else None
        )
        
        print(f"✅ Request created successfully!")
        print(f"ID: {request['id']}")
        print(f"Name: {request['name']}")
        print(f"Subject: {request['subject']}")
        print(f"Status: {request['statusName']}")
        
        if args.json:
            print("\nFull response:")
            print(json.dumps(request, indent=2))
            
    except MotaDataError as e:
        print(f"❌ Error: {e.message}", file=sys.stderr)
        sys.exit(1)


def cmd_get(args):
    """Get request details."""
    client = create_client()
    
    try:
        request = client.get_request(args.id)
        
        if args.json:
            print(json.dumps(request, indent=2))
        else:
            print(f"Request: {request['name']}")
            print(f"Subject: {request['subject']}")
            print(f"Status: {request['statusName']}")
            print(f"Priority: {request['priorityName']}")
            print(f"Requester: {request['requesterEmail']}")
            if request.get('assigneeEmail'):
                print(f"Assignee: {request['assigneeEmail']}")
            if request.get('description'):
                print(f"\nDescription:\n{request['description']}")
                
    except MotaDataError as e:
        print(f"❌ Error: {e.message}", file=sys.stderr)
        sys.exit(1)


def cmd_update(args):
    """Update a request."""
    client = create_client()
    
    update_data = {}
    if args.status:
        update_data['status_name'] = args.status
    if args.priority:
        update_data['priority_name'] = args.priority
    if args.assignee:
        update_data['assignee_email'] = args.assignee
    if args.subject:
        update_data['subject'] = args.subject
    
    if not update_data:
        print("Error: No fields to update specified", file=sys.stderr)
        sys.exit(1)
    
    try:
        request = client.update_request(args.id, **update_data)
        print(f"✅ Request {request['name']} updated successfully!")
        
        if args.json:
            print(json.dumps(request, indent=2))
            
    except MotaDataError as e:
        print(f"❌ Error: {e.message}", file=sys.stderr)
        sys.exit(1)


def cmd_search(args):
    """Search for requests."""
    client = create_client()
    
    filters = {}
    if args.status:
        filters['status_name'] = args.status
    if args.priority:
        filters['priority_name'] = args.priority
    if args.requester:
        filters['requester_email'] = args.requester
    if args.assignee:
        filters['assignee_email'] = args.assignee
    
    try:
        results = client.search_requests(**filters)
        
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            print(f"Found {len(results)} request(s):\n")
            for req in results:
                print(f"  {req['name']}: {req['subject']}")
                print(f"    Status: {req['statusName']}, Priority: {req['priorityName']}")
                print()
                
    except MotaDataError as e:
        print(f"❌ Error: {e.message}", file=sys.stderr)
        sys.exit(1)


def cmd_upload(args):
    """Upload a file."""
    client = create_client()
    
    try:
        attachment = client.upload_file(args.file)
        print(f"✅ File uploaded successfully!")
        print(f"Reference: {attachment['refFileName']}")
        print(f"Name: {attachment['realName']}")
        
        if args.attach_to:
            print(f"\nAttaching to request {args.attach_to}...")
            client.attach_file_to_request(args.attach_to, args.file)
            print("✅ File attached to request!")
            
    except FileNotFoundError:
        print(f"❌ Error: File not found: {args.file}", file=sys.stderr)
        sys.exit(1)
    except MotaDataError as e:
        print(f"❌ Error: {e.message}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="MotaData API Command Line Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Create command
    create_parser = subparsers.add_parser('create', help='Create a new request')
    create_parser.add_argument('subject', help='Request subject')
    create_parser.add_argument('requester', help='Requester email')
    create_parser.add_argument('-d', '--description', help='Request description')
    create_parser.add_argument('-p', '--priority', default='Medium',
                              choices=['Low', 'Medium', 'High', 'Urgent'],
                              help='Priority level')
    create_parser.add_argument('-u', '--urgency', 
                              choices=['Low', 'Medium', 'High', 'Urgent'],
                              help='Urgency level')
    create_parser.add_argument('-c', '--category', help='Category name')
    create_parser.add_argument('-t', '--tags', help='Comma-separated tags')
    create_parser.add_argument('--json', action='store_true',
                              help='Output full JSON response')
    
    # Get command
    get_parser = subparsers.add_parser('get', help='Get request details')
    get_parser.add_argument('id', type=int, help='Request ID')
    get_parser.add_argument('--json', action='store_true',
                           help='Output as JSON')
    
    # Update command
    update_parser = subparsers.add_parser('update', help='Update a request')
    update_parser.add_argument('id', type=int, help='Request ID')
    update_parser.add_argument('-s', '--status',
                              choices=['Open', 'In Progress', 'Pending', 'Resolved', 'Closed'],
                              help='New status')
    update_parser.add_argument('-p', '--priority',
                              choices=['Low', 'Medium', 'High', 'Urgent'],
                              help='New priority')
    update_parser.add_argument('-a', '--assignee', help='Assignee email')
    update_parser.add_argument('--subject', help='New subject')
    update_parser.add_argument('--json', action='store_true',
                              help='Output full JSON response')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search for requests')
    search_parser.add_argument('-s', '--status', help='Filter by status')
    search_parser.add_argument('-p', '--priority', help='Filter by priority')
    search_parser.add_argument('-r', '--requester', help='Filter by requester email')
    search_parser.add_argument('-a', '--assignee', help='Filter by assignee email')
    search_parser.add_argument('--json', action='store_true',
                              help='Output as JSON')
    
    # Upload command
    upload_parser = subparsers.add_parser('upload', help='Upload a file')
    upload_parser.add_argument('file', help='File path to upload')
    upload_parser.add_argument('-a', '--attach-to', type=int,
                              help='Request ID to attach file to')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    commands = {
        'create': cmd_create,
        'get': cmd_get,
        'update': cmd_update,
        'search': cmd_search,
        'upload': cmd_upload
    }
    
    commands[args.command](args)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
