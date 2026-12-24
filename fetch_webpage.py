import time, json, os, re, requests, pandas as pd
from bs4 import BeautifulSoup
from collections import defaultdict

def fetch_json(url) -> str:
    """
    currently only supports recipetineats.com via wordpress API
    """  
    resource = "/wp-json/wp/v2/posts"
    pattern = r'(^https?://[^/]+)/([^/]+)/' # can be anypart of the webpage
    url_match = re.match(pattern, url)
    if url_match:
        server = url_match.group(1)
        filter = {"slug": url_match.group(2)} #recipe 
    else:
        raise ValueError("Invalid URL format. Could not extract domain and slug")
    # print(f"Full: {url_match.group(0)} ")
    # print(f"Domain: {domain}")
    # print(f"Slug: {recipe}")
    r = requests.get(server+resource, params=filter, timeout=30,)
    r.raise_for_status()
    return r.json()[0] # post

def fetch_recipe(post) -> dict: # returns html at <ul>
    html = post["content"]["rendered"]
    soup = BeautifulSoup(html, "lxml")
    return soup.select_one("div.wprm-recipe-recipe-tin-eats") # '.' argument for class

def fetch_ingredients(recipe_container) -> dict:
    """
    currently only supports recipetineats.com via wordpress v2 API
    filters are hardcoded from inspection
    """  
    ingredients = defaultdict(list)
    for ul in recipe_container.select_one("div.wprm-recipe-ingredients-container"):
        # print(ul.prettify(), '\n'*2,'-'*20,'\n'*2) # debug helper
        if ul.select("ul.wprm-recipe-ingredients"):
            li = ul.select("li.wprm-recipe-ingredient")
            for item in li: # could zip(li, range(len(li))) to get index for group by ingredient instead
                amount_el = item.select_one("span.wprm-recipe-ingredient-amount")
                ingredients["amount"].append(amount_el.get_text(strip=True) if amount_el else None)

                name_el = item.select_one("span.wprm-recipe-ingredient-name")
                ingredients["name"].append(name_el.get_text(strip=False) if name_el else None)

                unit_el =  item.select_one("span.wprm-recipe-ingredient-unit")
                ingredients["unit"].append(unit_el.get_text(strip=True) if unit_el else None)
    return ingredients

# for live testing
live = True 
# # dev case DONT change
url = 'https://www.recipetineats.com/one-pan-mongolian-beef-noodles-with-broccoli/'
# # test case DO change
# url = "https://www.recipetineats.com/christmas-baked-salmon/"

if live == False:
    CACHE = "post_cache.json"
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            post = json.load(f) # instant, no network
    else:
        post = fetch_json(url)
        with open(CACHE, "w") as f:
            json.dump(post, f)
else:
    post = fetch_json(url)
recipe_container = fetch_recipe(post)
ingredients = fetch_ingredients(recipe_container)

# Method: storing raw for possible future usage (agentic applications?)
methods = recipe_container.select_one("div.wprm-recipe-instructions-container")
notes = recipe_container.select_one("div.wprm-recipe-notes-container")

# Nutrition: storing raw for possible future usage; however thinking of calculating downstream based on real ingredients
# print((recipe_container.select_one("div.wprm-nutrition-label-container")).prettify())
nutrition = recipe_container.select_one("div.wprm-nutrition-label-container")

if __name__ == "__main__":
    for amount, name, unit in zip(ingredients["amount"], ingredients["name"], ingredients["unit"]):
        print(f"{amount} {unit if True else ''} {name}")

''' expected output for testcase (24/12)
4 None instant noodle cakes
2 tablespoons dark soy sauce – NOT light soy sauce or all-purpose soy sauce
1/4 cup hoisin sauce
2 tablespoons Mirin
1/4 teaspoon Chinese Five Spice Powder
2 teaspoons sesame oil
2 tablespoons oil
2 None garlic cloves
1 None onion
500g/ 1 lb  beef mince (ground beef)
5 cups broccoli florets, cut small
2 1/4 cups water
'''