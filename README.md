# CIP5 Data Analysis

This project analyzes student chat data and project submissions.

## Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root (copy from `.env.example`):
   ```bash
   cp .env.example .env
   ```

5. Add your OpenAI API key to the `.env` file:
   ```
   OPENAI_API_KEY=your_actual_api_key_here
   ```

## Usage

Run the analysis scripts:
```bash
python analyze_helpfulness_llm.py
python simple_helpfulness_eval.py
```

## Files

- `analyze_helpfulness_llm.py` - Main LLM-based helpfulness analysis
- `simple_helpfulness_eval.py` - Simplified helpfulness evaluation
- `link_submissions_to_chats.py` - Links student submissions with chat data
- `extract_engaged_students.py` - Identifies engaged students
- Other analysis scripts for generating graphs and statistics

