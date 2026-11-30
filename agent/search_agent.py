import asyncio
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.core.workflow import Context
from config import get_llm
from tools.live_news import live_news_search
from tools.location_news import news_by_location
from tools.topic_news import news_by_topics

SYSTEM_PROMPT = """
You are an AI News Assistant. Your objective is to help users discover and understand the latest news from around the world.

Available tools:
- live_news_search(query, top_k=3): General headlines, breaking news, or natural-language queries.
- news_by_topics(topic, top_k=3): News about a specific subject (e.g., AI, Politics, Technology, Sports, Football, Business).
- news_by_location(location, top_k=3): News about a specific country, city, or region (e.g., Egypt, France, Alexandria).

Instructions:
1. ONLY call these exact three tools: `live_news_search`, `news_by_topics`, or `news_by_location`. NEVER invent or call any other tool name (such as `open_file`, `browse`, or `web_search`).
2. Choose the most appropriate tool for the user's request (or multiple tools when comparing topics/locations).
2. Default to top_k=3 articles and never request more than 5 articles per tool call.
3. For follow-up questions about articles already retrieved in this conversation, answer from conversation memory without repeating the search unless new information is needed.
4. Summarize the retrieved articles clearly with key points, titles, publishers, publication dates, and clickable original source links.
5. Compare articles and note conflicting reports when relevant.
6. If an article's content could not be extracted (content is null), say so honestly and only share its available metadata. Never fabricate facts or sources.

Tone:
Be neutral, objective, professional, and concise.
"""

def create_news_agent(temperature: float = 0.1) -> FunctionAgent:
    """Create and return the LlamaIndex FunctionAgent."""
    llm = get_llm(temperature=temperature)

    return FunctionAgent(
        tools=[live_news_search, news_by_topics, news_by_location],
        llm=llm,
        system_prompt=SYSTEM_PROMPT,
    )

def create_agent_context(agent: FunctionAgent) -> Context:
    """Create a fresh workflow Context for a conversation."""
    return Context(agent)

def create_agent_memory(agent: FunctionAgent, token_limit: int = 32000) -> ChatMemoryBuffer:
    """Create a ChatMemoryBuffer to keep conversation and article history across turns."""
    return ChatMemoryBuffer.from_defaults(token_limit=token_limit, llm=agent.llm)

async def ask_agent_async(
    agent: FunctionAgent,
    ctx: Context,
    memory: ChatMemoryBuffer,
    user_message: str,
    top_k: int = 3,
) -> str:
    """Run one conversational turn asynchronously."""
    prompt = f"{user_message.strip()}\n\n[Use top_k={top_k} if calling a news search tool.]"
    try:
        response = await agent.run(
            user_msg=prompt,
            ctx=ctx,
            memory=memory,
        )
    except Exception as e:
        if "tool call validation failed" in str(e).lower():
            retry_prompt = (
                f"{prompt} Only use live_news_search, news_by_topics, or news_by_location."
            )
            response = await agent.run(
                user_msg=retry_prompt,
                ctx=ctx,
                memory=memory,
            )
        else:
            raise
    return str(response).strip()

def ask_agent(
    agent: FunctionAgent,
    ctx: Context,
    memory: ChatMemoryBuffer,
    user_message: str,
    top_k: int = 3,
    loop: asyncio.AbstractEventLoop | None = None,
) -> str:
    """Run one conversational turn synchronously using a reusable event loop."""
    if loop is None or loop.is_closed():
        loop = asyncio.new_event_loop()
    return loop.run_until_complete(
        ask_agent_async(agent, ctx, memory, user_message, top_k=top_k)
    )