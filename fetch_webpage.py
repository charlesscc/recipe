import json, os, requests
from bs4 import BeautifulSoup
from collections import defaultdict

# dev case dont change
recipe = {"slug": "one-pan-mongolian-beef-noodles-with-broccoli"} # TO ADD text normaliser

# test case do change
# recipe = {"slug": "potato-salad"}

# for live testing
dev = True
if dev == True:
    CACHE = "post_cache.json"
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            post = json.load(f) # instant, no network
    else:
        r = requests.get("https://www.recipetineats.com/wp-json/wp/v2/posts", params=recipe, timeout=30,)
        r.raise_for_status()
        post = r.json()[0]
        with open(CACHE, "w") as f:
            json.dump(post, f)
else:
    r = requests.get("https://www.recipetineats.com/wp-json/wp/v2/posts", params=recipe, timeout=30,)
    r.raise_for_status()
    post = r.json()[0]

# parsing
html = post["content"]["rendered"]
soup = BeautifulSoup(html, "lxml")
recipe_container = soup.select_one("div.wprm-recipe-recipe-tin-eats") # '.' argument for class
# print(recipe_container.prettify())

# default servings
servings_el = recipe_container.select_one("span.wprm-recipe-servings")
servings = servings_el.get_text(strip=True) if servings_el else None
# ingredients_el = recipe_container.select_one("div.wprm-recipe-ingredients-container") 
# print(ingredients_el.prettify())

# extrracting TO DO: clean up processing (possibly need to assert metric on webpage (class="wprm-entry-buttons"))
ingredients = defaultdict(list)
for ul in recipe_container.select_one("div.wprm-recipe-ingredients-container"):
    if ul.select("ul.wprm-recipe-ingredients"):
        li = ul.select("li.wprm-recipe-ingredient")
        for item in li: # could zip(li, range(len(li))) to get index for group by ingredient instead
            # print('\n')
            amount_el = item.select_one("span.wprm-recipe-ingredient-amount")
            ingredients["amount"].append(amount_el.get_text(strip=True) if amount_el else None)
            # print(amount)

            name_el = item.select_one("span.wprm-recipe-ingredient-name")
            ingredients["name"].append(name_el.get_text(strip=False) if name_el else None)

            unit_el =  item.select_one("span.wprm-recipe-ingredient-unit")
            ingredients["unit"].append(unit_el.get_text(strip=True) if unit_el else None)

# for item in ingredients:
#     print(f"{item}: {ingredients[item]}") # currently grouped by category, perhaps more useful to group by ingredient 

for amount, name, unit in zip(ingredients["amount"], ingredients["name"], ingredients["unit"]):
    print(f"{amount} {unit if True else ''} {name}")

# Method: storing raw for possible future usage (agentic applications?)
methods = recipe_container.select_one("div.wprm-recipe-instructions-container")
notes = recipe_container.select_one("div.wprm-recipe-notes-container")

# Nutrition: storing raw for possible future usage; however thinking of calculating downstream based on real ingredients
# print((recipe_container.select_one("div.wprm-nutrition-label-container")).prettify())
nutrition = recipe_container.select_one("div.wprm-nutrition-label-container")