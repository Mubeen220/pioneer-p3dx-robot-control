"""Send one tiny request to confirm the API key and model work."""

from pioneer.gemini import Gemini


def main():
    gemini = Gemini()
    print(f"Model: {gemini.model}")
    print(f"Reply: {gemini.ask('Reply with the single word READY.').strip()}")


if __name__ == "__main__":
    main()
