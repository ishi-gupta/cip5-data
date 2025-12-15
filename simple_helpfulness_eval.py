import json
import random
from pathlib import Path

from openai import OpenAI
from analyze_helpfulness_llm import API_KEY  # reuse the same key


def truncate(text: str, max_chars: int) -> str:
    if not isinstance(text, str):
        text = str(text)
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[:half] + "\n... [truncated] ...\n" + text[-half:]


def build_prompt(submission: dict, chats: dict) -> str:
    title = submission.get('projectTitle') or submission.get('title') or ''
    desc = submission.get('projectDescription') or ''

    # pick longest chat
    items = list(chats.items())
    items.sort(key=lambda kv: len(kv[1].get('messages', [])), reverse=True)
    messages = items[0][1].get('messages', []) if items else []

    lines = []
    for i, m in enumerate(messages[:40]):  # keep it tiny
        role = m.get('role', 'user')
        content = truncate(m.get('content', ''), 600)
        lines.append(f"[{i}] {role}: {content}")

    chat_text = truncate("\n".join(lines), 6000)

    return (
        "You are a strict evaluator. Compare the chat against the submitted project and return ONLY JSON.\n\n"
        "JSON schema:\n"
        "{\n"
        "  \"helpfulness_score\": 0.0,\n"
        "  \"alignment\": \"yes\" | \"partial\" | \"no\" | \"unknown\",\n"
        "  \"evidence\": [{\"message_index\": 0, \"quote\": \"string\"}],\n"
        "  \"confidence\": 0.0\n"
        "}\n\n"
        f"Submission title: {title}\n"
        f"Submission description:\n{truncate(desc, 1500)}\n\n"
        f"Chat (longest, first 40 turns):\n{chat_text}\n\n"
        "Rules: base scores only on the info provided; be concise; include 2-3 quotes in evidence."
    )


def main():
    base = Path(__file__).parent
    joined_path = base / 'submissions_with_chats.json'
    engaged_path = base / 'engaged_students_30plus.json'
    out_path = base / 'simple_helpfulness_labels.jsonl'

    with open(joined_path, 'r') as f:
        joined = json.load(f)
    data = joined.get('data', {})

    engaged_ids = None
    if engaged_path.exists():
        with open(engaged_path, 'r') as f:
            engaged = json.load(f)
        engaged_ids = set(engaged.keys())

    # candidates: have submission and at least one chat
    candidates = []
    for uid, entry in data.items():
        if engaged_ids is not None and uid not in engaged_ids:
            continue
        if not isinstance(entry.get('submission'), dict):
            continue
        if not isinstance(entry.get('chats'), dict) or not entry['chats']:
            continue
        candidates.append((uid, entry))

    random.seed(42)
    random.shuffle(candidates)
    selected = candidates[:30]

    client = OpenAI(api_key=API_KEY)

    with out_path.open('w') as out_f:
        for uid, entry in selected:
            prompt = build_prompt(entry['submission'], entry['chats'])
            try:
                resp = client.responses.create(
                    model='gpt-5',
                    input=prompt,
                    reasoning={"effort": "minimal"},
                )
                text = getattr(resp, 'output_text', None)
                if text is None:
                    text = str(resp)
                out_f.write(json.dumps({
                    'user_id': uid,
                    'submission_title': entry['submission'].get('projectTitle'),
                    'raw': text,
                }) + "\n")
            except Exception as e:
                out_f.write(json.dumps({'user_id': uid, 'error': str(e)}) + "\n")

    print(f"Wrote {len(selected)} records to {out_path}")


if __name__ == '__main__':
    main()



