import tkinter as tk
from tkinter import scrolledtext
from ai_coding_assistant import AICodingAssistant

class CodingAssistantUI:
    def __init__(self, master):
        self.master = master
        master.title("AI Coding Assistant")
        master.geometry("800x600")

        self.assistant = AICodingAssistant()

        self.label = tk.Label(master, text="Enter your coding question:")
        self.label.pack(pady=5)

        self.input_text = tk.Entry(master, width=80)
        self.input_text.pack(pady=5)

        self.ask_button = tk.Button(master, text="Ask", command=self.ask_question)
        self.ask_button.pack(pady=5)

        self.output_area = scrolledtext.ScrolledText(master, wrap=tk.WORD, width=90, height=15)
        self.output_area.pack(pady=10)

        self.execute_button = tk.Button(master, text="Execute Code", command=self.execute_code)
        self.execute_button.pack(pady=5)

        self.result_label = tk.Label(master, text="Code Execution Result:")
        self.result_label.pack(pady=5)

        self.result_area = scrolledtext.ScrolledText(master, wrap=tk.WORD, width=90, height=10, fg="blue")
        self.result_area.pack(pady=10)

    def ask_question(self):
        question = self.input_text.get()
        # Get the existing code from the output area (simulate 'before change')
        before_code = self.output_area.get("1.0", tk.END).strip()
        response = self.assistant.answer(question, before_code)
        self.output_area.insert(tk.END, f"You asked: {question}\n{response}\n\n")
        self.input_text.delete(0, tk.END)

    def execute_code(self):
        # Try to extract code from the last assistant response
        content = self.output_area.get("1.0", tk.END)
        # Find the last code block (between triple backticks)
        import re
        code_blocks = re.findall(r"```(?:python)?\n([\s\S]*?)```", content)
        code_to_run = code_blocks[-1] if code_blocks else None
        if not code_to_run:
            self.result_area.insert(tk.END, "No code block found in the last response.\n")
            return
        # Execute the code and capture output
        import sys
        import io
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        try:
            exec(code_to_run, {})
            output = sys.stdout.getvalue()
            error = sys.stderr.getvalue()
            result = output if output else ""
            if error:
                result += f"Error:\n{error}"
            if not result:
                result = "Code executed with no output."
        except Exception as e:
            result = f"Exception: {str(e)}"
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr
        self.result_area.delete("1.0", tk.END)
        self.result_area.insert(tk.END, result + "\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = CodingAssistantUI(root)
    root.mainloop()
