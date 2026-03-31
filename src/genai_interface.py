# Example using OpenAI
#import openai

#def generate_advice(summary, api_key):
    #openai.api_key = api_key
    #prompt = f"Given this financial summary: {summary}, provide personalized advice."
    #response = openai.Completion.create(
        #engine="gpt-4",
        #prompt=prompt,
        #max_tokens=150
    #)
    #return response.choices[0].text.strip()



import openai

def generate_advice(summary, api_key, api_base, deployment_name, api_version="2023-05-15"):
    openai.api_type = "azure"
    openai.api_base = "https://ai-proxy.lab.epam.com"  # e.g., "https://<your-resource-name>.openai.azure.com/"
    openai.api_key = "dial-nconbmeh0rjh9ur6wnbmnrq5z20"
    openai.api_version = "2024-02-01"

    prompt = f"Given this financial summary: {summary}, provide personalized advice."
    try:
        response = openai.Completion.create(
            engine=deployment_name,  # This is your Azure deployment name
            prompt=prompt,
            max_tokens=150
        )
        return response.choices[0].text.strip()
    except Exception as e:
        return f"Error: {e}"
    


# Example usage:
# advice = generate_advice(
#     "Net income increased by 10%, expenses decreased by 5%.",
#     "<your-azure-openai-key>",
#     "https://<your-resource-name>.openai.azure.com/",
#     "<your-deployment-name>"
# )
# print(advice)