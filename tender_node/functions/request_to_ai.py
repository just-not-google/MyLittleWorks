from openai import OpenAI
from typing import Optional
from .error_decorators import possibility_multiple_attempts


@possibility_multiple_attempts()
def request_to_ai(
        auth: OpenAI,
        main_prompt: str,
        user_prompt: str,
) -> Optional[str]:
    chat_completion = auth.chat.completions.create(
        model="deepseek/deepseek-v4.1-flash-1017",
        messages=[
            {"role": "system", "content": main_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    return chat_completion.choices[0].message.content
