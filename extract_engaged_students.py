import json

# Load the data
with open('final-project.json', 'r') as f:
    data = json.load(f)

# Find students who had at least one conversation with more than 30 messages
engaged_students = {}

for user_id, chat_data in data.items():
    has_long_conversation = False
    for project_id, project_info in chat_data.items():
        if 'messages' in project_info and len(project_info['messages']) > 30:
            has_long_conversation = True
            break
    
    if has_long_conversation:
        engaged_students[user_id] = chat_data

# Save to new JSON file
with open('engaged_students_30plus.json', 'w') as f:
    json.dump(engaged_students, f, indent=2)

print(f"Extracted {len(engaged_students)} students with 30+ message conversations")
print(f"Saved to 'engaged_students_30plus.json'")

# Also create a summary file with just the key statistics
summary_data = {}
for user_id, chat_data in engaged_students.items():
    total_messages = 0
    total_projects = 0
    max_messages = 0
    
    for project_id, project_info in chat_data.items():
        if 'messages' in project_info:
            msg_count = len(project_info['messages'])
            total_messages += msg_count
            total_projects += 1
            max_messages = max(max_messages, msg_count)
    
    summary_data[user_id] = {
        'total_messages': total_messages,
        'total_projects': total_projects,
        'max_messages_in_single_chat': max_messages,
        'average_messages_per_project': round(total_messages / total_projects, 2) if total_projects > 0 else 0
    }

with open('engaged_students_summary.json', 'w') as f:
    json.dump(summary_data, f, indent=2)

print(f"Also created summary file 'engaged_students_summary.json'")

# Print some statistics
total_messages_all = sum(item['total_messages'] for item in summary_data.values())
avg_messages_per_student = total_messages_all / len(summary_data)

print(f"\nSummary statistics:")
print(f"Total messages across all engaged students: {total_messages_all:,}")
print(f"Average messages per engaged student: {avg_messages_per_student:.1f}")
print(f"Students with 30+ messages: {len(engaged_students)}")
print(f"Percentage of total students: {len(engaged_students)/len(data)*100:.2f}%")

