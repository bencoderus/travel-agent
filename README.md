# Nomad Travel Assistant

An AI-powered travel assistant that provides comprehensive travel guides, currency information, and flight details using LangChain and OpenAI.

## Features

- 🤖 **Conversational AI Agent**: Natural language interaction for travel planning
- 🌍 **Comprehensive Travel Guides**: Detailed information about destinations including geography, culture, attractions, and cuisine
- 💱 **Currency Conversion**: Real-time currency exchange rates and information
- ✈️ **Flight Information**: Flight search and pricing from your current location
- 💬 **Memory-Aware**: Remembers conversation context throughout your session
- 🎨 **Interactive CLI**: Beautiful terminal interface with colored output

## Requirements

- **Python**: >= 3.13
- **API Keys**:
  - OpenAI API key (for GPT-4o-mini)
  - Serper API key (for web search capabilities)

## Dependencies

The project uses the following main dependencies:

- `langchain` >= 1.0.3 - Framework for building LLM applications
- `langchain-openai` >= 1.0.2 - OpenAI integration for LangChain
- `openai` >= 2.6.1 - OpenAI Python client
- `pydantic` >= 2.12.3 - Data validation using Python type annotations
- `requests` >= 2.32.5 - HTTP library for API calls
- `rich` >= 14.2.0 - Terminal formatting and styling
- `dotenv` >= 0.9.9 - Environment variable management

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/bencoderus/travel-agent
   cd travel-agent
   ```

2. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```
   OPENAI_API_KEY='your-openai-api-key'
   SERPER_API_KEY='your-serper-api-key'
   ```

4. **Install dependencies**:
   ```bash
   uv sync
   ```

## Usage

### Running the Application

Start the travel assistant using the makefile:

```bash
make start
```

Or run directly with uv:

```bash
uv run src/main.py
```

### Interacting with Nomad

Once started, you can interact with the travel assistant naturally:

```
Welcome to the Nomad Travel Assistant!
Ask me anything about places, attractions, or travel tips.

You: I'm planning a trip to Paris, France. I speak English and my currency is USD.
Nomad: Great choice! Paris is a wonderful destination...

You: Can you give me a comprehensive travel guide?
Nomad: [Provides detailed guide with geography, language, currency, attractions, cuisine, etc.]
```

### Available Commands

During the conversation, you can use these commands:
- `exit`, `quit`, `end`, `bye`, `goodbye` - Exit the application
- `Ctrl+C` - Graceful shutdown

## Project Structure

```
travel-agent/
├── src/
│   ├── agents/
│   │   └── tour_guide_agent.py    # Main agent logic and conversation flow
│   ├── tools/
│   │   ├── currency_tools.py      # Currency conversion tools
│   │   └── flight_tools.py        # Flight search tools
│   └── main.py                    # Entry point and CLI interface
├── .env.example                   # Environment variables template
├── pyproject.toml                 # Project metadata and dependencies
├── makefile                       # Build and run commands
└── README.md                      # This file
```

## How It Works

1. **Information Gathering**: The agent conversationally collects required information (destination, languages, currency) and optional details (current location, trip date, traveler name).

2. **Context Memory**: Uses LangGraph's InMemorySaver to maintain conversation context and remember user preferences throughout the session.

3. **Tool Integration**: Leverages specialized tools for:
   - Currency information and exchange rates
   - Flight search and pricing
   - Web search for up-to-date travel information

4. **Structured Guide Generation**: When requested, generates comprehensive travel guides covering:
   - Geography and city information
   - Language and communication tips
   - Currency conversion
   - Tourist attractions and activities
   - Local cuisine recommendations
   - Accommodation budget estimates
   - Flight information (when applicable)

## Version

**Current Version**: 0.5.0


## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues, questions, or suggestions, please open an issue in the repository.
