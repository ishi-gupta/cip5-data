import json

# Load the data
with open('final-project.json', 'r') as f:
    data = json.load(f)

# Find students who had at least one conversation with more than 20 messages
students_with_long_chats = set()

for user_id, chat_data in data.items():
    for project_id, project_info in chat_data.items():
        if 'messages' in project_info and len(project_info['messages']) > 20:
            students_with_long_chats.add(user_id)
            break  # Only need to find one long chat per student

print(f'Total unique students: {len(data)}')
print(f'Students with at least one conversation >20 messages: {len(students_with_long_chats)}')
print(f'Percentage of students with long conversations: {len(students_with_long_chats)/len(data)*100:.2f}%')

# Also count students with different thresholds
students_10_plus = set()
students_15_plus = set()
students_30_plus = set()

for user_id, chat_data in data.items():
    for project_id, project_info in chat_data.items():
        if 'messages' in project_info:
            msg_count = len(project_info['messages'])
            if msg_count > 10:
                students_10_plus.add(user_id)
            if msg_count > 15:
                students_15_plus.add(user_id)
            if msg_count > 30:
                students_30_plus.add(user_id)

print(f'\nStudents with conversations >10 messages: {len(students_10_plus)} ({len(students_10_plus)/len(data)*100:.2f}%)')
print(f'Students with conversations >15 messages: {len(students_15_plus)} ({len(students_15_plus)/len(data)*100:.2f}%)')
print(f'Students with conversations >30 messages: {len(students_30_plus)} ({len(students_30_plus)/len(data)*100:.2f}%)')

