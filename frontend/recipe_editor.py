import streamlit as st
import streamlit_pydantic as sp
from backend.models import *
from backend.recipe_extractor import *
from api_client import *

if 'curr_ingredients_list' not in st.session_state:
    st.session_state.curr_ingredients_list = []
if 'add_ingre_clicked' not in st.session_state:
    st.session_state.add_ingre_clicked = False
if 'save_recipe_clicked' not in st.session_state:
    st.session_state.save_recipe_clicked = False
if 'generate_recipe_clicked' not in st.session_state:
    st.session_state.generate_recipe_clicked = False
if 'ingredient_list' not in st.session_state:
    st.session_state.ingredient_list = get_ingredients_list()
if 'recipe_from_url' not in st.session_state:
    st.session_state.recipe_from_url =False
if 'manual_recipe' not in st.session_state:
    st.session_state.manual_recipe = False
if 'recipe_name' not in st.session_state:
    st.session_state.recipe_name = ''
if 'cooking_instructions' not in st.session_state:
    st.session_state.cooking_instructions = ''
if 'meal_type' not in st.session_state:
    st.session_state.meal_type = 'Breakfast'
if 'cooking_time' not in st.session_state:
    st.session_state.cooking_time = ''
if 'serving_size' not in st.session_state:
    st.session_state.serving_size = ''
if 'ingredients_df' not in st.session_state:
    st.session_state.ingredients_df = None


def add_ingredient(ingredient_name, quantity, unit):
    curr_ingredient = {
        'ingredient_name':ingredient_name,
        'quantity':quantity,
        'unit':unit,
    }
    st.session_state.curr_ingredients_list.append(curr_ingredient)
    st.session_state.add_ingre_clicked = False

def create_recipe():
    recipe_data = {
                    'user_id':1,            # TODO: Add user auth and use automatic user.id
                    'recipe_name' : st.session_state.recipe_name, 
                   'cooking_instructions' : st.session_state.cooking_instructions,
                    'meal_type' : st.session_state.meal_type, 
                    'cooking_time' :st.session_state.cooking_time, 
                    'serving_size' : st.session_state.serve_size,
                    'recipe_ingredients' : st.session_state.ingredients_df 
                    }
    save_recipe(recipe_data)
    st.session_state.save_recipe_clicked = False

col1, col2 = st.columns(2)
with col1:
    st.session_state.recipe_from_url  = st.button('Create a Recipe from URL',use_container_width=True)
    
if st.session_state.recipe_from_url :
    recipe_url = st.text_input('Enter the Recipe URL')
    st.session_state.generate_recipe_clicked = st.button("Generate Recipe")
    if st.session_state.generate_recipe_clicked:
        recipe_response = generate_recipe(recipe_url)
        if recipe_response != None:
            st.session_state.recipe_name = recipe_response.recipe_name
            st.session_state.cooking_instructions = recipe_response.cooking_instructions
            st.session_state.meal_type = recipe_response.meal_type
            st.session_state.cooking_time = recipe_response.cooking_time
            st.session_state.serve_size = recipe_response.serving_size
            st.session_state.ingredients_df = recipe_response.recipe_ingredients
            st.session_state.generate_recipe_clicked = False
            save_recipe(recipe_response)

with col2:
    st.session_state.manual_recipe = st.button('Manually Add a Recipe',use_container_width=True)
    
if st.session_state.manual_recipe:
    col1, col2 = st.columns([1,7])
    with col2:  
        with st.container(border = True):
            st.title('Recipe Editor')
            st.session_state.recipe_name = st.text_input('Enter recipe name', value = st.session_state.recipe_name if st.session_state.recipe_name != '' else st.session_state.recipe_name)
            col3, col4, col5, col6 = st.columns([2,2,1,1])
            # ingredients = sp.pydantic_form(key='curr_ingredient', model = Ingredients)
            with col3:
                ingredient_name = st.selectbox('Select ingredients', options=st.session_state.ingredient_list, accept_new_options=True)
            with col4:
                quantity = st.text_input('Enter quantity')
            with col5:
                unit = st.selectbox('Select unit', ['grams', 'ml', 'cups', 'tablespoons', 'teaspoons', 'pieces'])
            with col6:
                st.write(' ')
                st.write(' ')
                st.session_state.add_ingre_clicked = st.button('Add Ingredient')
            if st.session_state.add_ingre_clicked:
                add_ingredient(ingredient_name.lower(), quantity, unit)
            st.session_state.ingredients_df = st.data_editor(st.session_state.curr_ingredients_list)
            st.session_state.cooking_instructions = st.text_area('Enter cooking instructions')
            st.session_state.meal_type = st.selectbox('Select meal type', ['Breakfast', 'Lunch', 'Dinner', 'Snack', 'Soup', 'Salad', 'Dessert'])
            st.session_state.cooking_time = st.text_input('Enter cooking time (in minutes)')
            st.session_state.serve_size = st.number_input('Enter serving size', min_value=1, max_value=20, step=1)
            st.session_state.save_recipe_clicked = st.button('Save Recipe')
            if st.session_state.save_recipe_clicked:
                create_recipe()






        
