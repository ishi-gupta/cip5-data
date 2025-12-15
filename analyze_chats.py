import json
from collections import Counter

# Load the data
with open('final-project.json', 'r') as f:
    data = json.load(f)

total_messages = 0
chat_count = 0

# Iterate through all chats
for chat_id, chat_data in data.items():
    for project_id, project_info in chat_data.items():
        if 'messages' in project_info:
            total_messages += len(project_info['messages'])
            chat_count += 1

print(f'Total messages: {total_messages:,}')
print(f'Total chats: {chat_count:,}')
print(f'Average messages per chat: {total_messages/chat_count:.2f}')

# Also calculate some additional stats
message_counts = []
for chat_id, chat_data in data.items():
    for project_id, project_info in chat_data.items():
        if 'messages' in project_info:
            message_counts.append(len(project_info['messages']))

if message_counts:
    print(f'Median messages per chat: {sorted(message_counts)[len(message_counts)//2]}')
    print(f'Min messages per chat: {min(message_counts)}')
    print(f'Max messages per chat: {max(message_counts)}')
    
    # Count chats with more than 20 messages
    long_chats = [count for count in message_counts if count > 20]
    print(f'\nChats with more than 20 messages: {len(long_chats)}')
    print(f'Percentage of chats with >20 messages: {len(long_chats)/len(message_counts)*100:.2f}%')
    
    # Count chats with more than 10 messages
    medium_chats = [count for count in message_counts if count > 10]
    print(f'Chats with more than 10 messages: {len(medium_chats)}')
    print(f'Percentage of chats with >10 messages: {len(medium_chats)/len(message_counts)*100:.2f}%')
    
    # Count chats with more than 5 messages
    short_chats = [count for count in message_counts if count > 5]
    print(f'Chats with more than 5 messages: {len(short_chats)}')
    print(f'Percentage of chats with >5 messages: {len(short_chats)/len(message_counts)*100:.2f}%')
    
    # Show distribution in ranges
    print(f'\nMessage count distribution:')
    ranges = [(1, 5), (6, 10), (11, 20), (21, 50), (51, 100), (101, 300)]
    for start, end in ranges:
        count = len([c for c in message_counts if start <= c <= end])
        percentage = count / len(message_counts) * 100
        print(f'{start}-{end} messages: {count} chats ({percentage:.1f}%)')
