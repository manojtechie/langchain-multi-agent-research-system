from src.agents.agents import build_search_agent, build_reader_agent, writer_chain, critic_chain
from src.pipeline.content import message_content_to_text


def run_reasearch_pipeline(topic: str) -> dict[str, str]:

    state = {}

    # search agent working
    print("\n"+"="*20+" Running Search Agent "+"="*20+"\n")

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": f"Find recent, reliable and detailed information about: {topic}"
            }
        ]
    })
    state["search_result"] = message_content_to_text(
        search_result["messages"][-1].content
    )

    print("\n search result ", state["search_result"])

    # step 2- reader agent working
    print("\n"+"="*20+" Running Reader Agent "+"="*20+"\n")

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": f"Based on the following search results about the '{topic}', "
                           f"pick the most relevant URL and scrape it for deeper content.\n\n"
                           f"Search Results:\n{state['search_result'][:800]}"
            }
        ]
    })

    state["scrapped_content"] = message_content_to_text(
        reader_result["messages"][-1].content
    )

    print("\nscraped content: \n", state['scrapped_content'])

    # step 3- writer chain working
    print("\n"+"="*20+" Running Writer Chain "+"="*20+"\n")

    research_combined = (
        f"Search Results:\n{state['search_result']}\n\n"
        f"Detailed Scraped Content:\n{state['scrapped_content']}"
    )

    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })

    print("\n Final Report: \n", state['report'])

    # critic report working
    print("\n"+"="*20+" Running Critic Chain "+"="*20+"\n")

    state['feedback'] = critic_chain.invoke({
        "report": state['report']
    })

    print("\n critic report \n", state['feedback'])

    return state
