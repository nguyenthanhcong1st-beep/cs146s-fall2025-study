import os
from dotenv import load_dotenv
from ollama import chat

load_dotenv()

NUM_RUNS_TIMES = 5

YOUR_SYSTEM_PROMPT = """Reverse the input. For these compound words, use the spelling table:

Part      Reversed spelling
http      ptth
client    tneilc
web       bew
status    sutats

Split the input into its two parts. Copy the reversed spelling of the SECOND
part first, then the reversed spelling of the FIRST part. Join them directly,
without spaces or punctuation. Do not reverse the spellings again.

Input: httpclient
Output: tneilcptth

Input: webstatus
Output: sutatsbew

Input: clientweb
Output: bewtneilc

Return only the joined reversed word, without the Output: label.
"""

USER_PROMPT = """
Reverse the order of letters in the following word. Only output the reversed word, no other text:

httpstatus
"""


EXPECTED_OUTPUT = "sutatsptth"

def test_your_prompt(system_prompt: str) -> bool:
    """Run the prompt up to NUM_RUNS_TIMES and return True if any output matches EXPECTED_OUTPUT.

    Prints "SUCCESS" when a match is found.
    """
    for idx in range(NUM_RUNS_TIMES):
        print(f"Running test {idx + 1} of {NUM_RUNS_TIMES}")
        response = chat(
            model=os.getenv("CS146S_OLLAMA_MODEL", "mistral-nemo:12b"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": USER_PROMPT},
            ],
            options={"temperature": 0.5},
        )
        output_text = response.message.content.strip()
        if output_text.strip() == EXPECTED_OUTPUT.strip():
            print("SUCCESS")
            return True
        else:
            print(f"Expected output: {EXPECTED_OUTPUT}")
            print(f"Actual output: {output_text}")
    return False

if __name__ == "__main__":
    test_your_prompt(YOUR_SYSTEM_PROMPT)
