import json
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter

# Load the data
with open('final-project.json', 'r') as f:
    data = json.load(f)

# Set up the plotting style
plt.style.use('default')
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

# 1. Message Count Distribution Histogram
message_counts = []
for user_id, chat_data in data.items():
    for project_id, project_info in chat_data.items():
        if 'messages' in project_info:
            message_counts.append(len(project_info['messages']))

fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

# Plot 1: Message count distribution
bins = list(range(0, 51, 2)) + [100, 150, 200, 300]
ax1.hist(message_counts, bins=bins, edgecolor='black', alpha=0.7, color='skyblue')
ax1.set_xlabel('Number of Messages per Chat')
ax1.set_ylabel('Number of Chats')
ax1.set_title('Distribution of Message Counts per Chat')
ax1.grid(True, alpha=0.3)
ax1.axvline(x=8, color='orange', linestyle='--', label='Median (8)')
ax1.axvline(x=10.76, color='red', linestyle='--', label='Mean (10.76)')
ax1.axvline(x=20, color='green', linestyle='--', label='20 messages threshold')
ax1.legend()

# 2. Student Engagement by Session Count
session_counts = [len(chat_data) for chat_data in data.values()]
session_ranges = ['1 session', '2-5 sessions', '6-10 sessions', '11+ sessions']
session_values = [
    session_counts.count(1),
    len([c for c in session_counts if 2 <= c <= 5]),
    len([c for c in session_counts if 6 <= c <= 10]),
    len([c for c in session_counts if c > 10])
]

colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']
ax2.pie(session_values, labels=session_ranges, autopct='%1.1f%%', colors=colors, startangle=90)
ax2.set_title('Student Engagement by Number of Sessions')

# 3. Students with Long Conversations
thresholds = [10, 15, 20, 30]
students_with_long_chats = []

for threshold in thresholds:
    students = set()
    for user_id, chat_data in data.items():
        for project_id, project_info in chat_data.items():
            if 'messages' in project_info and len(project_info['messages']) > threshold:
                students.add(user_id)
                break
    students_with_long_chats.append(len(students))

ax3.bar(thresholds, students_with_long_chats, color='lightcoral', alpha=0.7)
ax3.set_xlabel('Message Threshold')
ax3.set_ylabel('Number of Students')
ax3.set_title('Students with Conversations Above Threshold')
ax3.grid(True, alpha=0.3)
for i, v in enumerate(students_with_long_chats):
    ax3.text(thresholds[i], v + 10, str(v), ha='center', va='bottom')

# 4. Message Count Ranges
ranges = ['1-5', '6-10', '11-20', '21-50', '51-100', '101-300']
range_counts = [2617, 2699, 1355, 555, 120, 44]

ax4.bar(ranges, range_counts, color='lightgreen', alpha=0.7)
ax4.set_xlabel('Message Count Range')
ax4.set_ylabel('Number of Chats')
ax4.set_title('Chat Distribution by Message Count Ranges')
ax4.grid(True, alpha=0.3)
for i, v in enumerate(range_counts):
    ax4.text(i, v + 20, str(v), ha='center', va='bottom')

plt.tight_layout()
plt.savefig('chat_analysis_overview.png', dpi=300, bbox_inches='tight')
plt.show()

# Create a second figure with additional insights
fig2, ((ax5, ax6), (ax7, ax8)) = plt.subplots(2, 2, figsize=(16, 12))

# 5. Cumulative distribution of message counts
sorted_counts = sorted(message_counts)
cumulative = np.arange(1, len(sorted_counts) + 1) / len(sorted_counts)
ax5.plot(sorted_counts, cumulative, linewidth=2, color='purple')
ax5.set_xlabel('Number of Messages')
ax5.set_ylabel('Cumulative Percentage')
ax5.set_title('Cumulative Distribution of Message Counts')
ax5.grid(True, alpha=0.3)
ax5.axhline(y=0.5, color='red', linestyle='--', alpha=0.7, label='50%')
ax5.axhline(y=0.9, color='orange', linestyle='--', alpha=0.7, label='90%')
ax5.legend()

# 6. Box plot of message counts
ax6.boxplot(message_counts, vert=True, patch_artist=True, 
           boxprops=dict(facecolor='lightblue', alpha=0.7))
ax6.set_ylabel('Number of Messages')
ax6.set_title('Box Plot of Message Counts per Chat')
ax6.grid(True, alpha=0.3)

# 7. Log scale histogram for better visualization of long tail
ax7.hist(message_counts, bins=50, edgecolor='black', alpha=0.7, color='gold')
ax7.set_xscale('log')
ax7.set_xlabel('Number of Messages (log scale)')
ax7.set_ylabel('Number of Chats')
ax7.set_title('Message Count Distribution (Log Scale)')
ax7.grid(True, alpha=0.3)

# 8. Engagement summary statistics
stats_data = {
    'Total Students': len(data),
    'Total Chats': sum(len(chat_data) for chat_data in data.values()),
    'Total Messages': sum(message_counts),
    'Avg Messages/Chat': np.mean(message_counts)
}

stats_values = list(stats_data.values())
stats_keys = list(stats_data.keys())

ax8.barh(stats_keys, stats_values, color='lightsteelblue', alpha=0.7)
ax8.set_xlabel('Count')
ax8.set_title('Overall Statistics')
ax8.grid(True, alpha=0.3)
for i, v in enumerate(stats_values):
    ax8.text(v + max(stats_values)*0.01, i, f'{v:,.0f}', va='center')

plt.tight_layout()
plt.savefig('chat_analysis_detailed.png', dpi=300, bbox_inches='tight')
plt.show()

print("Graphs saved as 'chat_analysis_overview.png' and 'chat_analysis_detailed.png'")
print(f"Generated {len(message_counts)} data points for analysis")

