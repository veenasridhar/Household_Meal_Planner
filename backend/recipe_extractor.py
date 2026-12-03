from __future__ import annotations
from unstructured.partition.html import partition_html
import requests
from mistralai.client import Mistral
from google import genai
from google.genai import types,_interactions_errors
from openai import OpenAI
from dotenv import load_dotenv      # Python does not read .env files.
import os
from backend.models import *
from utils import log_setup


load_dotenv()                       #Loads the environmental varaiables

def llm_call(model:str, text:str) -> Recipe:

    system_instruction = f"""
                            You are a recipe extraction assistant.
        
                            Extract the recipe name, ingredients and cooking instructions
                            from the following content.
        
                            Rules:
                            1. Do not invent ingredients.
                            2. Only extract information supported by the provided content.
                            3. If information is missing, indicate that it is not provided.
                            4. For ingredients, Mention unit only if there is a specific quantity. If quanity is not mentioned, do not add unit.
                            5. Add non numerical quantites in description only if quantity is missing.
                            6. Do not include introductory text.
                            7. Ingredient name should not have small or big add that to description only
        
                """
    prompt =  f"Content:{text}"
    
    if model == 'Gemini':
        gemini_model = genai.Client(
            http_options=types.HttpOptions(
                retry_options = types.HttpRetryOptions(initial_delay = 1.0,     # in seconds
                                                        attempts=3,             #2 attempts is  1 original attempt and 1 retry.
                                                        exp_base=2,
                                                        jitter = 2,
                                                        http_status_codes=[408, 429, 500, 502, 503, 504],),
                                                        timeout = 60 * 1000      #timeout in milliseconds (120*1000 = 120 seconds)
            )
        )
        llm_response = gemini_model.interactions.create(
                model = 'gemini-3.5-flash-lite',
                system_instruction=system_instruction,
                input = prompt,
                response_format= {"type":'text',
                                "mime_type":'application/json',
                                "schema": Recipe.model_json_schema()
                                    })
        result = llm_response.output_text
        gemini_model.close()
    
    elif model == 'Mistral':
        mistral_model = Mistral(api_key = os.getenv('Mistral_API_KEY'))
        llm_response = mistral_model.chat.complete(
                model = 'mistral-small-latest',
                messages=[
                    {'role':'system',
                    'content': f'''{system_instruction}'''},
                    {'role':'user',
                    'content': f'''{prompt}'''}],
                temperature=0.2)
        result = llm_response.choices[0].message.content

    elif model == 'OpenAI':
        openai_model = OpenAI()
        llm_response = openai_model.responses.create(
            model = 'gpt-6.2-astra',
            input = [
                {'role':'system',
                'content': f'''{system_instruction}'''},
                {'role':'user',
                'content':f'''{prompt}'''}],
        )
        result = llm_response.output_text
    return result


def get_recipe_data(raw_chunks:list):

    text = ' '
    for raw_elements in raw_chunks:
        text += raw_elements.text
    return text

def generate_recipe(url):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )
    }
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()

    logger.info('HTTP Text Response {}',response.text)
    logger.info('HTTP Bytes Response {}',response.content)

    partition_elements = partition_html(text=response.text)
    #To see the partition elements
    for element in partition_elements:
        logger.info('Partition Results {} {}',type(element).__name__, element.text)

    summary = get_recipe_data(partition_elements)

    try:
        recipe = llm_call(model = 'Gemini', text = summary)
        logger.info('LLM Response Recipe {}',recipe)
        recipe = Recipe.model_validate_json(recipe)
        return recipe
    except Exception as e:
        # TODO: Add a common wrapper for all platforms and use retry after for 429 or move to another model.
        # Check retries and then call the fallback model. Might try a self hosted model with maybe degraded quality.
        logger.info('The exception is {}',e)
        return None



# url = "https://hebbarskitchen.com/punjabi-dal-makhani-recipe/"
# generate_recipe(url)

