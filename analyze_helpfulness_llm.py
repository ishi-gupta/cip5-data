from openai import OpenAI
import json
import random
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get API key from environment variable
API_KEY = os.getenv("OPENAI_API_KEY")
if not API_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables. Please check your .env file.")


def _truncate(text, max_chars):
    if not isinstance(text, str):
        text = str(text)
    return text if len(text) <= max_chars else text[: max_chars // 2] + "\n... [truncated] ...\n" + text[-max_chars // 2 :]


def _build_prompt(submission, chats):
    title = submission.get("projectTitle") or submission.get("title") or ""
    desc = submission.get("projectDescription") or ""

    # choose longest chat by message count
    items = list(chats.items())
    items.sort(key=lambda kv: len(kv[1].get("messages", [])), reverse=True)
    messages = items[0][1].get("messages", []) if items else []

    lines = []
    for i, m in enumerate(messages[:40]):  # cap turns
        role = m.get("role", "user")
        content = _truncate(m.get("content", ""), 600)
        lines.append(f"[{i}] {role}: {content}")
    chat_text = _truncate("\n".join(lines), 6000)

    return (
        "You are evaluating how an AI assistant supported a student learning to code.\n"
        "Write a minimal analysis (<120 words) with succinct, high-level insights on:\n"
        "- How the assistant helped (planning/debugging/code/concepts).\n"
        "- How the student used AI to learn.\n"
        "Keep it crisp; avoid repetition and details not essential to judging helpfulness.\n\n"
        "Then return ONLY valid JSON with:\n"
        "{\n"
        "  \"analysis\": \"<under 120 words; succinct insights>\",\n"
        "  \"helpfulness_score\": 0,\n"
        "  \"alignment\": \"yes\" | \"partial\" | \"no\" | \"unknown\",\n"
        "  \"rationale\": \"concise justification: why this score; what would raise/lower it\"\n"
        "}\n\n"
        f"Submission title: {title}\n"
        f"Submission description:\n{_truncate(desc, 1500)}\n\n"
        f"Chat (longest session, first 40 turns):\n{chat_text}\n\n"
        "Rules:\n"
        "- Score 0–10 for helpfulness to the submitted project and the student's learning.\n"
        "- Give higher scores when the chat shows concrete contributions to the submitted project (planning, code, debugging, decisions); lower when unrelated or only vaguely helpful.\n"
        "- If unclear/off-topic, lower the score and use alignment=unknown/no.\n"
        "- Ground rationale in concrete details; be brief.\n"
    )


def main():
    base = Path(__file__).parent
    joined_path = base / "submissions_with_chats.json"
    engaged_path = base / "engaged_students_30plus.json"
    out_path = base / "helpfulness_by_chat.jsonl"

    with open(joined_path, "r") as f:
        joined = json.load(f)
    data = joined.get("data", {})

    engaged_ids = None
    if engaged_path.exists():
        with open(engaged_path, "r") as f:
            engaged = json.load(f)
        engaged_ids = set(engaged.keys())

    # candidates: engaged + submission + at least one chat
    candidates = []
    for uid, entry in data.items():
        if engaged_ids is not None and uid not in engaged_ids:
            continue
        if not isinstance(entry.get("submission"), dict):
            continue
        if not isinstance(entry.get("chats"), dict) or not entry["chats"]:
            continue
        candidates.append((uid, entry))

    random.seed(42)
    random.shuffle(candidates)
    selected = candidates[:30]

    client = OpenAI(api_key=API_KEY)

    with out_path.open("w") as out_f:
        for uid, entry in selected:
            # iterate each chat (project_id)
            for project_id, proj in entry["chats"].items():
                prompt = _build_prompt(entry["submission"], {project_id: proj})
                try:
                    resp = client.responses.create(model="gpt-5", input=prompt, reasoning={"effort": "minimal"})
                    text = getattr(resp, "output_text", None) or str(resp)
                    # Try to parse JSON; if fails, store raw
                    parsed = None
                    try:
                        parsed = json.loads(text)
                    except Exception:
                        parsed = {"analysis": text}

                    out_f.write(json.dumps({
                        "user_id": uid,
                        "project_id": project_id,
                        "submission_title": entry["submission"].get("projectTitle"),
                        "analysis": parsed.get("analysis"),
                        "helpfulness_score": parsed.get("helpfulness_score"),
                        "alignment": parsed.get("alignment"),
                        "rationale": parsed.get("rationale"),
                    }) + "\n")
                except Exception as e:
                    out_f.write(json.dumps({
                        "user_id": uid,
                        "project_id": project_id,
                        "error": str(e),
                    }) + "\n")

    print(f"Wrote results to {out_path}")


if __name__ == "__main__":
    main()