import json

# Load the data
with open('final-project.json', 'r') as f:
    data = json.load(f)

# Get unique user IDs (the top-level keys)
unique_users = set(data.keys())

print(f'Total unique students who engaged with the tool: {len(unique_users)}')
print(f'Total chat sessions: {sum(len(chat_data) for chat_data in data.values())}')

# Calculate average sessions per student
avg_sessions_per_student = sum(len(chat_data) for chat_data in data.values()) / len(unique_users)
print(f'Average chat sessions per student: {avg_sessions_per_student:.2f}')

# Show distribution of sessions per student
session_counts = [len(chat_data) for chat_data in data.values()]
print(f'\nSession distribution per student:')
print(f'Students with 1 session: {session_counts.count(1)}')
print(f'Students with 2-5 sessions: {len([c for c in session_counts if 2 <= c <= 5])}')
print(f'Students with 6-10 sessions: {len([c for c in session_counts if 6 <= c <= 10])}')
print(f'Students with 11+ sessions: {len([c for c in session_counts if c > 10])}')

# Show some sample user IDs (first 5)
print(f'\nSample user IDs: {list(unique_users)[:5]}')

