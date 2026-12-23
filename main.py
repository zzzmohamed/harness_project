import os
from openai import OpenAI
import random
import json
# config
API_KEY_ENV = "DEEPSEEK_API"
BASE_URL = "https://api.deepseek.com"
SYSTEM_PROMPT = "you are a helpful ai assistant"
MODEL = "deepseek-flash"
THINKING = "enabled"
MAX_STEPS = 10


def roll_tool(sides: int) -> int:
    if sides <=0:
        raise ValueError(f"number must be greater than 0 , got {sides}")
    return random.randint(1,sides)





client = OpenAI(
    api_key=os.environ[API_KEY_ENV],
    base_url=BASE_URL,
)

messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

tools = [
    {
        "type": "function",
        "function": {
            "name": "roll_tool",
            "description": "roll_tool(sides: int) -> int returns a number between 1 and sides inclusive",
            "parameters": {
                "type": "object",
                "properties": {
                    "sides": {
                        "type": "integer",
                        "minimum": 1,
                        "description": "The upper bound to the random number generator",
                    },
                },
                "required": ["sides"],
            },
        },
    },
]


while True:
    user_input = input("enter your message:> ")
    if user_input.strip() in ["exit prompt"]:
        break

    messages.append({"role": "user", "content": user_input})
    c= 0
    while True:
        if c>=MAX_STEPS:
            break
        c+=1
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            reasoning_effort="high",
            extra_body={"thinking": {"type": THINKING}},
        ) 
        
        messages.append(response.choices[0].message)
        if response.choices[0].message.tool_calls:
            for tool_request in response.choices[0].message.tool_calls:
                try:
                    args_dict = json.loads(tool_request.function.arguments)
                    answer = roll_tool(args_dict["sides"])
                    print(answer)
                    messages.append({"role": "tool", "tool_call_id": tool_request.id, "content": str(answer)})
                except ValueError as error:
                    messages.append({"role": "tool", "tool_call_id": tool_request.id, "content": str(error)})
        else:
            break
    if c>=MAX_STEPS and response.choices[0].message.tool_calls:
        system_output = f"stopped after {c} steps, exceeded step limit"
        messages.append({"role": "assistant", "content": system_output})
    else:
        system_output = response.choices[0].message.content

    print("system:> " , system_output)