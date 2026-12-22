import json, os, requests
from bs4 import BeautifulSoup

recipe = {"slug": "one-pan-mongolian-beef-noodles-with-broccoli"} # TO ADD text normaliser

# for dev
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

ID = post["id"]
html = post["content"]["rendered"]
soup = BeautifulSoup(html, "lxml")
recipe_container = soup.select_one("div.wprm-recipe-recipe-tin-eats") # '.' argument for class
# print(recipe_container.prettify())

# default servings
servings_el = recipe_container.select_one("span.wprm-recipe-servings")
servings = servings_el.get_text(strip=True) if servings_el else None
# print(servings)


ingredients_el = recipe_container.select_one("div.wprm-recipe-ingredients-container") 
# print(ingredients_el.prettify())
for tag in ingredients_el:
    sub_el = tag.select("li.wprm-recipe-ingredients") # div > ul > li > span

    amount_el = sub_el.select("span.wprm-recipe-ingredient-amount")
    amount = amount_el.get_text(strip=True) if amount_el else None

    name_el = sub_el.select("span.wprm-recipe-ingredient-name")
    name = name_el.get_text(strip=False) if name_el else None

    unit_el =  sub_el.select("span.wprm-recipe-ingredient-unit")
    unit = unit_el.get_text(strip=True) if unit_el else None


    # notes_el = sub_el.select("span.wprm-recipe-ingredient-notes wprm-recipe-ingredient-notes-faded")

    # if sub_el:
    #     print(sub_el)
    # else :
    #     print(False)
    # print('\n \n \n')


# default_servings = recipe_container.find("a", class_ = f"wprm-recipe-servings-link")

# default_servings = recipe_container.select_one("a.wprm-recipe-servings-link")
# print(default_servings)
# # store serving size?

