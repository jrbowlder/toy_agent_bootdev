import os
import sys 
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError ("You aint got no key")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

for _ in range(20):

    response = client.models.generate_content(
        model="gemini-2.5-flash", contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt, temperature=0)
    )
    
    for candidate in response.candidates:
        messages.append(candidate.content)

    if response.usage_metadata is None:
        raise RuntimeError ("You aint got no metadata")

    prompt_tokens = response.usage_metadata.prompt_token_count
    response_tokens = response.usage_metadata.candidates_token_count

    if args.verbose:
        print(f"User prompt: {args.user_prompt}\nPrompt tokens: {prompt_tokens}\nResponse tokens: {response_tokens}")

    results_list = []

    if response.function_calls:
        for function_call in response.function_calls:
            function_call_response = call_function(function_call, args.verbose)
            
            if not function_call_response.parts:
                raise Exception("Error: empty parts")
            if not function_call_response.parts[0].function_response:
                raise Exception("Error: empty parts")
            if not function_call_response.parts[0].function_response.response:
                raise Exception("Error: empty parts")

            if args.verbose:
                print(f"-> {function_call_response.parts[0].function_response.response}")


            results_list.append(function_call_response.parts[0])

            print(f" - Calling function: {function_call.name}")

        messages.append(types.Content(role="user", parts=results_list))
        
    

    else:
        print(response.text)
        break

else:    
    print("Maximum iterations reached!")
    sys.exit(1)

        






