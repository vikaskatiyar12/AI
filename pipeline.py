from agents import search_agent, reader_agent, writer_chain , critic_chain #imported all of these from the file named agents


def run_research_pipeline(topic : str) -> dict:
    state = {}

    #search agent working
    work_search_agent = search_agent()
    search_result = work_search_agent.invoke({    #create agent expects input of user, tool, ai, system in the form of list but we only passing user input
        "messages" : [("user" , f"Finf recent, reliable and detailed information about: {topic}")]
    })
    
    state ["search_result"] = search_result["messages"][-1].content  #we had a empty dictionary called state inside it we are saving everything and in search result we are saving the last response that is of ai
    print("\n search result" ,state["search_result"])

#reader agent working

    work_reader_agent = reader_agent()
    reader_result = work_reader_agent.invoke({
        "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_result'][:800]}"  #we send all the links that search agent saved in state and scrape aagent will scrape those url and get the info
        )]
    })

    state["scraped_content"] = reader_result["messages"][-1].content
    print("\n scraped_content" ,state["scraped_content"])

    research_combined = (
        f"SEARCH RESULTS : \n {state["search_result"]} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state["scraped_content"]}"
    )

    state["report"] = writer_chain.invoke({   #saved thisbecause we want to pass this report in critic chain to get feedback and score
        "topic" : topic,
        "research" : research_combined
    })

    #critic report
    
    state["feedback"] = critic_chain.invoke({
        "report" : state["report"]
    })

    return state



if __name__ == "__main__":   #__name__ is a pre built variable this file is the first file that starts the program thats why python automatically names it __main__
    topic = input("Enter a research topic: ") #If this file is imported into another file, Python only loads the functions and skips this block.
    run_research_pipeline(topic)

# This file contains the complete research pipeline.
# The function 'run_research_pipeline()' can also be reused by another Python file.
# If another file imports this file, Python loads the function but does not start the program automatically.
# The code below is the starting point of the program and runs only when this file is executed directly.
# If this file is imported into another file called research:
# Python sets __name__ = "research" (the module name).
# So this condition becomes:
# if "research" == "__main__"
# This is False, so Python skips the code below.
# It will NOT ask for input or start the research pipeline automatically.
# Only start the program when this file is run directly. If another file is just borrowing my functions, don't start the program automatically 
