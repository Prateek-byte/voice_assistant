import google.generativeai as genai
genai.configure(api_key="AIzaSyBJ2t5hEXHrSlKXRL9e3-ILDdMdnMNqnTo")

models = genai.list_models()
for m in models:
    print(m.name, m.supported_generation_methods)
