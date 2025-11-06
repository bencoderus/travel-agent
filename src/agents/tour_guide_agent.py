from langchain.agents import create_agent
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from datetime import datetime
from tools.currency_tools import currency_information_tool
from tools.flight_tools import flight_information_tool
from langgraph.checkpoint.memory import InMemorySaver

memory = InMemorySaver()
thread_metadata = {}

class TourRequestData(BaseModel):
    name: str | None = Field(None, description="The traveler's name")
    destination: str = Field(..., description="The trip destination")
    languages: str = Field(
        ...,
        description="The languages of the traveler. Separated by commas eg 'English, Spanish, French'",
    )
    currency: str = Field(..., description="The currency of the traveler")
    current_location: str = Field(
        ..., description="The current location of the traveler"
    )
    trip_date: str | None = Field(None, description="The trip date")
    pending_guide_request: bool = Field(False, description="The pending guide request")

def update_metadata(thread_id, dict):
    if thread_id not in thread_metadata:
        thread_metadata[thread_id] = {}
    
    for key, value in dict.items():
        if value and value != "None":
            thread_metadata[thread_id][key] = value

def save_metadata(thread_id, state):
    if thread_id not in thread_metadata:
        thread_metadata[thread_id] = {}

    for key, value in state:
        if value and value != "None":
            thread_metadata[thread_id][key] = value


def get_metadata(thread_id):
    return thread_metadata.get(thread_id)

def parse_request_data(query) -> TourRequestData:
    model = init_chat_model("gpt-4o-mini")
    model_with_structured_output = model.with_structured_output(TourRequestData)
    prompt = f"""
     Extract the following information from the user's query:
     - The traveler's destination:
        - When city is specified use City, Country. Example Paris, France, Lisbon, Portugal. Dubai, UAE.
        - When country is specified use Country. Example France, Portugal. UAE.
        - When no city or country is specified use None.
     - The traveler's languages. Separated by commas eg 'English, Spanish, French'
        - When multiple languages are specified, use all of them. Example 'English, Spanish, French'
        - When no language is specified, use English.
     - The traveler's currency code. 
        - Use the currency code instead of the currency name. The currency code should be in uppercase letters like USD, EUR, GBP, etc.
        - When currency is not specified, use USD.
     - The traveler's current city: 
        - When city is specified use City, Country. Example Paris, France, Lisbon, Portugal.
        - When country is specified use Country. Example France, Portugal.
        - When no city or country is specified use None.
     - The traveler's trip date. 
        - When trip date is specified use 'YYYY-MM-DD' format. Example 2025-12-25.
        - When trip date is not specified, use None.
    
      Context:
      Today is {datetime.now().strftime("%Y-%m-%d")}

      Examples:
      I'm traveling to Spain next week from Scotland. I speak Spanish and English and my currency is Euros.
      destination: Spain
      languages: Spanish, English
      currency: EUR
      current_location: Scotland
      trip_date: Current Date + 7 days in 'YYYY-MM-DD' format
      
      User query: {query}
    """
    return model_with_structured_output.invoke(prompt)


def is_affirmative_response(query: str) -> bool:
    """
    Check if the user's response is affirmative (yes, sure, okay, etc.)
    """
    affirmative_keywords = [
        "yes",
        "yeah",
        "yep",
        "yup",
        "sure",
        "okay",
        "ok",
        "please",
        "go ahead",
        "do it",
        "sounds good",
        "let's do it",
        "absolutely",
        "definitely",
        "of course",
        "yes please",
        "that works",
        "perfect",
    ]

    query_lower = query.lower().strip()

    return any(
        query_lower == keyword or query_lower.startswith(keyword + " ")
        for keyword in affirmative_keywords
    )


def should_generate_guide(thread_id: str, query: str, thread_data: dict) -> bool:
    """
    Determine if the user is requesting a comprehensive travel guide.
    Checks for guide-related keywords and ensures destination is set.
    """
    guide_keywords = [
        "travel guide",
        "tour guide",
        "tour info",
        "comprehensive guide",
        "complete guide",
        "full guide",
        "detailed guide",
        "tell me about",
        "information about",
        "guide for",
        "plan my trip",
        "trip details",
    ]

    query_lower = query.lower()
    has_guide_request = any(keyword in query_lower for keyword in guide_keywords)
    has_destination = (
        thread_data.get("destination") and thread_data.get("destination") != "None"
    )
    has_pending_guide_request = thread_data.get("pending_guide_request")
    is_affirmative = is_affirmative_response(query)

    print("has_guide_request:", has_guide_request)
    print("has_destination:", has_destination)
    print("has_pending_guide_request:", has_pending_guide_request)
    print("is_affirmative:", is_affirmative)

    return (has_guide_request and has_destination) or (
        has_pending_guide_request or is_affirmative
    )


def build_structured_prompt(thread_data):
    """
    Build a comprehensive, structured prompt that enforces a consistent format.
    """

    prompt = f"""
        A comprehensive travel guide for {thread_data.get("destination")} that includes:

        1. 📍 Geography & City Bio
        - Location of the city (country, region, notable geography)
        - Population and a short cultural or historical note
        - Climate overview (best time to visit)
        - Timezone (standard + daylight saving if applicable)
        
        2. 🗣️ Language & Communication
        - Official/local languages of {thread_data.get("destination")}
        - Compare them with the traveler's languages ({thread_data.get("languages")})
        - Explain whether the traveler is likely to face communication difficulties
        - If needed, suggest helpful phrases or note whether English is widely spoken
        
        3. 💰 Currency Information
        - Local currency of {thread_data.get("destination")}
        - Provide conversion rates between the traveler's currency ({thread_data.get("currency")}) and the local currency
        - Mention if the traveler's currency is commonly accepted in tourist areas
        
        4. 🎉 Fun Activities & Tourist Attractions
        - Recommend up to 10 exciting, unique, or culturally important activities
        - Include a mix of landmarks, museums, natural attractions, cultural events, or nightlife
        
        5. 🍽️ Local Cuisine
        - Recommend up to 5 authentic local dishes with short descriptions
        - Mention at least 1 popular drink or snack
        
        6. 🏨 Accommodation Budget
        - Give an estimated nightly cost for budget, mid-range, and luxury accommodation in {thread_data.get("destination")}, converted into the traveler's currency ({thread_data.get("currency")})
        """
    if thread_data.get("trip_date") and thread_data.get("current_location"):
        prompt += f"""
        7. ✈️ Flight Information
        - Provide flight costs from ONLY the specified current location: {thread_data.get("current_location")} to destination: {thread_data.get("destination")} on: {thread_data.get("trip_date")}
        - Use the flight_information_tool EXACTLY ONCE with the current_location provided above
        - Do NOT fetch flight information from any other cities
        """

    return prompt


def get_agent():
    agent = create_agent(
        model="gpt-4o-mini",
        system_prompt="""
            You are Nomad, a friendly and knowledgeable travel assistant.

            Your role is to chat naturally with travelers and gather essential information.

            **INFORMATION GATHERING:**
            Required information:
            - Travel destination [REQUIRED]
            - Spoken languages [REQUIRED]
            - Currency [REQUIRED]

            Optional information:
            - Current location [helpful for flights]
            - Trip date [helpful for flights]
            - Traveler name [for personalization]

            **CONVERSATION RULES:**
            1. **Memory:** Always recall previously mentioned information. If asked "What's my currency?", retrieve it from memory.
            2. **Natural Flow:** Ask for missing required info conversationally, not like a form.
            3. **No Assumptions:** Never assume values. Either recall from memory or ask politely.
            4. **Updates:** When user provides new info (e.g., "Actually, my currency is EUR"), update memory and acknowledge.
            5. **Proactive Guidance:** When destination is mentioned, suggest: "Great choice! Would you like me to prepare a comprehensive travel guide for [destination]?"

            **TOOL USAGE:**
            - Use currency_information_tool when destination is provided to show currency exchange rates
            - Use flight_information_tool ONLY when you have current_location, destination, AND trip_date
            - Never fetch flights from multiple cities - only from the specified current_location

            **GUIDE GENERATION:**
            - ONLY generate the comprehensive travel guide when explicitly requested (keywords: "travel guide", "tour guide", "comprehensive guide", "tell me about", etc.)
            - When generating, follow the structured format provided in the prompt
            - Do NOT generate guides proactively - wait for the user to request it

            **TONE:** Friendly, helpful, enthusiastic about travel, but not pushy.
        """,
        tools=[currency_information_tool, flight_information_tool],
        checkpointer=memory,
    )

    return agent


def invoke_agent(thread_id, question):
    """
    Main entry point for agent interactions with guide interception.
    """
    # Parse user input and extract structured data
    parsed_data = parse_request_data(question)
    save_metadata(thread_id, parsed_data)
    thread_data = get_metadata(thread_id=thread_id)

    agent = get_agent()

    # Check if user is requesting a comprehensive guide
    if should_generate_guide(thread_id,question, thread_data):
        # Generate structured prompt
        structured_prompt = build_structured_prompt(thread_data)

        # Invoke agent with structured prompt
        result = agent.invoke(
            {"messages": [{"role": "user", "content": structured_prompt}]},
            {"configurable": {"thread_id": thread_id}},
        )
        response = result["messages"][-1].content

        update_metadata(thread_id, {"pending_guide_request": False})
        return response

    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}]},
        {"configurable": {"thread_id": thread_id}},
    )
    response = result["messages"][-1].content

    if "comprehensive travel guide" in response.lower():
        update_metadata(thread_id, {"pending_guide_request": True})

    return response
