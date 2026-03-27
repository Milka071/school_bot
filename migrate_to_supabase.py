from supabase import create_client, Client
import json

url = "https://mtueozqqadxokuqveaaa.supabase.co"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im10dWVvenFxYWR4b2t1cXZlYWFhIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDY2OTI0ODMsImV4cCI6MjA2Mi4yNjg4M30.H7LhCPKCJRXqV1FJnXSH0I3t2u6K2L1z0F4b8m9dQ"

supabase = create_client(url, key)

# Load data
with open('db_export.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Insert class_groups
for row in data['class_groups']['rows']:
    supabase.table('class_groups').upsert({
        'id': row[0],
        'name': row[1],
        'schedule_calls': row[2]
    }).execute()

# Insert users
for row in data['users']['rows']:
    supabase.table('users').upsert({
        'id': row[0],
        'telegram_id': row[1],
        'full_name': row[2],
        'role': row[3],
        'class_group_id': row[4]
    }).execute()

# Verify
result = supabase.table('class_groups').select('*').execute()
print(f"class_groups: {result.data}")

result = supabase.table('users').select('*').execute()
print(f"users: {result.data}")

print("Migration completed!")