from bot import reply, rules

def main():
    memory = {"used_responses": {rules["opening"]},
              "history": [{"speaker": "bot", "message": rules["opening"]}]}
    print("Type /quit to exit.")
    print(f'{rules["name"]}: {rules["opening"]}')
    try:
        while True:
            message = input("You: ")
            if message.strip().lower() == "/quit":
                break
            response = reply(message, memory)
            print(f'{rules["name"]}: {response}' if response else "[No response — do not relay anything]")
    except (EOFError, KeyboardInterrupt):
        print()

if __name__ == "__main__":
    main()
