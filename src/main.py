from dotenv import load_dotenv
from agents.tour_guide_agent import invoke_agent
import uuid
import sys
import signal

load_dotenv()

style = {
    'reset': '\033[0m',
    'bold': '\033[1m',
    'cyan': '\033[96m',
    'yellow': '\033[93m',
    'green': '\033[92m'
}

def signal_handler(sig, frame):
    print(f" {style['bold']}{style['green']}Goodbye!{style['reset']}")
    return sys.exit(0)

def ask_and_answer(thread_id):
    question = input(f"{style['bold']}{style['cyan']}You:{style['reset']} ")
    end_keyword = ["exit", "quit", "end", "bye", "goodbye"]

    if question.lower() in end_keyword:
        print(f"{style['bold']}{style['green']}Goodbye!{style['reset']}")
        return sys.exit()

    response = invoke_agent(thread_id, question)
    print(f"{style['bold']}{style['yellow']}Nomad:{style['reset']} {response}\n")
    return ask_and_answer(thread_id)


def main():
    print(
        f"{style['bold']}{style['green']}Welcome to the Nomad Travel Assistant!{style['reset']}"
    )
    print("Ask me anything about places, attractions, or travel tips.\n")
    thread_id = uuid.uuid4()
    ask_and_answer(thread_id)


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    main()
