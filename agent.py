import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def get_openai_client():
    api_key = (
        os.getenv("")
        or os.getenv("")
        or os.getenv("")
    )
    if not api_key:
        raise EnvironmentError(
            "Missing OpenAI API key. Set GROQ_API_KEY or OPENAI_API_KEY in .env or environment."
        )

    return OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")


def get_weather(city: str):
    url = f"https://wttr.in/{city}?format=%C+%t"
    response = requests.get(url)
    if response.status_code == 200:
        return f"The weather in {city} is {response.text}."
    return "Something went wrong"

def run_command(cmd: str):
    result = os.system(cmd)
    return result

def get_stock_price(ticker: str):
    try:
        api_key = os.getenv("")
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": ticker.upper(),
            "apikey": api_key
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        quote = data.get("Global Quote", {})

        if not quote:
            return f"Could not fetch price for {ticker.upper()}. Check the ticker symbol."

        price = float(quote["05. price"])
        change = quote["09. change"]
        change_pct = quote["10. change percent"]

        return (
            f"The current price of {ticker.upper()} is ${price:.2f} | "
            f"Change: {change} ({change_pct})"
        )

    except requests.exceptions.ConnectTimeout:
        return "Stock service timed out. Check your internet connection."
    except Exception as e:
        return f"Error fetching stock data: {str(e)}"

available_tools = {
    "get_weather": get_weather,
    "run_command": run_command,
    "get_stock_price": get_stock_price,
}

SYSTEM_PROMPT = f"""
    You are a helpful AI Assistant who is specialized in resolving user queries.
    You work on start, plan, action, observe mode.

    For the given user query and available tools, plan the step by step execution, based on the planning,
    select the relevant tool from the available tools. Based on the tool selection you perform an action to call the tool.

    Wait for the observation and based on the observation from the tool call resolve the user query.

    Rules:
    - Follow the Output JSON Format.
    - Always perform one step at a time and wait for next input
    - Carefully analyse the user query
    - Don't do all steps at once, go one by one, step by step

    Output JSON Format:
    {{
        "step": "string",
        "content": "string",
        "function": "The name of function if the step is action",
        "input": "The input parameter for the function"
    }}

    Available Tools:
    - "get_weather": Takes a city name as input and returns the current weather for the city
    - "run_command": Takes a Linux command as a string, executes it, and returns the output
    - "get_stock_price": Takes a stock ticker symbol (e.g. AAPL, TSLA, INFY.NS) and returns the current price

    Example:
    User Query: What is the stock price of Apple?
    Output: {{ "step": "plan", "content": "The user wants the current stock price of Apple" }}
    Output: {{ "step": "plan", "content": "I should call get_stock_price with ticker AAPL" }}
    Output: {{ "step": "action", "function": "get_stock_price", "input": "AAPL" }}
    Output: {{ "step": "observe", "output": "The current price of AAPL is 189.34 USD" }}
    Output: {{ "step": "output", "content": "Apple (AAPL) is currently trading at $189.34." }}
"""

def process_query(query: str) -> str:
    """Process a user query through the AI agent with tool integration."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.append({"role": "user", "content": query})
    
    final_output = ""
    
    try:
        client = get_openai_client()
    except EnvironmentError as e:
        return str(e)

    while True:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            messages=messages
        )

        messages.append({"role": "assistant", "content": response.choices[0].message.content})
        parsed_response = json.loads(response.choices[0].message.content)

        if parsed_response.get("step") == "plan":
            continue

        if parsed_response.get("step") == "action":
            tool_name = parsed_response.get("function")
            tool_input = parsed_response.get("input")

            if tool_name in available_tools:
                output = available_tools[tool_name](tool_input)
                messages.append({"role": "user", "content": json.dumps({"step": "observe", "output": output})})
                continue

        if parsed_response.get("step") == "output":
            final_output = parsed_response.get('content')
            break
    
    return final_output


if __name__ == "__main__":
    # CLI mode - only runs when executed directly
    if not (
        os.getenv("GROQ_API_KEY")
        or os.getenv("OPENAI_API_KEY")
        or os.getenv("OPENAI_ADMIN_KEY")
    ):
        print(
            "Missing OpenAI API key. Set GROQ_API_KEY or OPENAI_API_KEY in .env or environment."
        )
        print("Example: set GROQ_API_KEY=your_key")
        raise SystemExit(1)

    while True:
        query = input("> ")
        response = process_query(query)
        print(f"🤖: {response}")