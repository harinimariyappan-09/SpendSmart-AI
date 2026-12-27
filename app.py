
import os
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

api_key = os.getenv("SARVAM_API_KEY")

if not api_key:
    print("API KEY NOT FOUND")
else:
    try:
        client = SarvamAI(
            api_subscription_key=api_key
        )

        response = client.chat.completions_v2(
            model="sarvam-105b-conversations",
            messages=[
                {
                    "role": "user",
                    "content": "Hello! Introduce yourself as SpendSmart AI."
                }
            ]
        )

        print("SUCCESS!")
        print(response.choices[0].message.content)

    except Exception as e:
        print("ERROR TYPE:", type(e).__name__)
        print("ERROR DETAILS:", str(e))
        print("FULL ERROR:", repr(e))
