import json
from pathlib import Path


def main():
    base_dir = Path(__file__).parent
    submissions_path = base_dir / 'project-submissions.json'
    chats_path = base_dir / 'final-project.json'
    output_path = base_dir / 'submissions_with_chats.json'

    with open(submissions_path, 'r') as f:
        submissions = json.load(f)

    with open(chats_path, 'r') as f:
        chats = json.load(f)

    result = {}
    missing_chat_users = []
    with_chat_and_submission = 0

    for user_id, submission in submissions.items():
        user_chats = chats.get(user_id)
        if user_chats is None:
            missing_chat_users.append(user_id)
            user_chats = {}
        else:
            with_chat_and_submission += 1

        result[user_id] = {
            'submission': submission,
            'chats': user_chats,
        }

    only_in_chats = [uid for uid in chats.keys() if uid not in submissions]

    summary = {
        'num_submissions': len(submissions),
        'num_users_with_both': with_chat_and_submission,
        'num_users_missing_chats': len(missing_chat_users),
        'num_users_only_in_chats': len(only_in_chats),
    }

    payload = {
        'summary': summary,
        'data': result,
        'missing_chat_users': missing_chat_users[:100],  # preview
        'only_in_chats_preview': only_in_chats[:100],    # preview
    }

    with open(output_path, 'w') as f:
        json.dump(payload, f, indent=2)

    print(json.dumps(summary, indent=2))
    print(f"Wrote '{output_path.name}'")


if __name__ == '__main__':
    main()



