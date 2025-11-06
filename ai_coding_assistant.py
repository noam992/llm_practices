import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

class AICodingAssistant:
	def __init__(self):
		self.api_key = os.getenv('openai_api_key')
		if not self.api_key:
			raise ValueError("OpenAI API key not found in .env file")
		self.client = OpenAI(api_key=self.api_key)

	def answer(self, question: str, before_code: str = "") -> str:
		try:
			prompt = (
				"You are a code assistant. When you generate code, always use the following format:\n"
				"before change:\n" + before_code + "\n\n"
				"User request:\n" + question + "\n\n"
				"Return only the fix code, without any extra explanation."
			)
			response = self.client.chat.completions.create(
				model="gpt-3.5-turbo",
				messages=[
					{"role": "system", "content": prompt}
				],
				max_tokens=500,
				temperature=0.3
			)
			return response.choices[0].message.content.strip()
		except Exception as e:
			return f"Error: {str(e)}"
