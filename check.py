import google.generativeai as genai
genai.configure(api_key="AIzaSyDbY-snVuxJ0xuXj1IMTdjaCNKpbkiQn6Y")

for model in genai.list_models():
    print(model.name)

