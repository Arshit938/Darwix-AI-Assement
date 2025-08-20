from langchain_openai import ChatOpenAI
from blog.prompts import *
from django.conf import settings
from json_repair import repair_json
import json

def json_fixer(json_string: str) -> dict:
    # fixes any issues with json string and convert it to a correct json
    start_index = json_string.find("{")
    end_index = json_string.rfind("}") + 1
    cleaned_response = json_string[start_index:end_index]
    print("cleaned " + cleaned_response)
    # cleaned_response = cleaned_response.replace("'", '"')  # replace single quotes with double quotes if any
    good_json_string = repair_json(cleaned_response)
    print("good_json_string", good_json_string)
    response_json = json.loads(good_json_string)
    return response_json

def chunk_blog(blog, chunk_size=1000, overlap=100):
    """
    Splits the blog text into overlapping chunks.

    Args:
        blog (str): The input text.
        chunk_size (int): Size of each chunk.
        overlap (int): Number of characters overlapping between consecutive chunks.

    Returns:
        list[str]: A list of text chunks.
    """
    chunks = []
    start = 0

    while start < len(blog):
        end = start + chunk_size
        chunks.append(blog[start:end])

        # Move start for next chunk with overlap
        start = end - overlap

        if start < 0:
            start = 0

        # If end exceeds length, break
        if end >= len(blog):
            break

    return chunks


def agent_1(blog,tone):
    '''
    speed : fast
    accuracy : high
    token cost : moderate
    api hits: 1 per call
    '''
    model = ChatOpenAI(
        model="gpt-4.1-mini",
        api_key = settings.OPENAI_API_KEY
    )
    prompt = GENERATE_TITLE_BASED_ON_CONTENT.format(blog_chunk=blog[500:],tone=tone)
    resp = model.invoke(prompt)
    fixed_resp = json_fixer(resp.content)
    return fixed_resp

def agent_2(blog,tone):
    '''
    speed : slow
    accurracy : very high
    token cost : high
    api hits : 2 per call
    '''
    chunks = chunk_blog(blog=blog)
    summaries = []
    for chunk in chunks:
        model = ChatOpenAI(
            model="gpt-4.1-mini",
            api_key = settings.OPENAI_API_KEY
        )
        prompt = GENERATE_SUMMARY_FOR_CHUNK.format(blog_chunk=blog[500:],tone=tone)
        resp = model.invoke(prompt)
        fixed_resp = json_fixer(resp.content)
        summaries.append(fixed_resp.get("summary"))
    model = ChatOpenAI(
        model="gpt-4.1-mini",
        api_key = settings.OPENAI_API_KEY
    )
    prompt = GENERATE_TITLE_BASED_ON_SUMMARY_CHUNKS.format(summaries=summaries,tone=tone)
    resp = model.invoke(prompt)
    fixed_resp = json_fixer(resp.content)
    return fixed_resp
