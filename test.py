import random


def roll_tool(sides: int) -> int:
    return random.randint(1,sides)

print(roll_tool(5))