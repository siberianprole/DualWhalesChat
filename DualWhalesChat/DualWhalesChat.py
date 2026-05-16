import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
import requests
import json


# =========================
# DeepSeek API Configuration
# =========================
DEFAULT_BASE_URL = "https://api.deepseek.com/v1/chat/completions"
DEFAULT_MODEL = "deepseek-chat"  # Change this if you have a specific DeepSeek v4 Flash model name.


class DualAgentChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dual DeepSeek Agent Chat")
        self.root.geometry("1200x760")

        self.stop_flag = False
        self.running = False

        self.total_tokens = 0
        self.history = []

        self.build_ui()

    def build_ui(self):
        main = ttk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left = ttk.Frame(main, width=380)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        right = ttk.Frame(main)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # -----------------
        # Left Control Panel
        # -----------------
        ttk.Label(left, text="API 1 Key").pack(anchor="w")
        self.api1_entry = ttk.Entry(left, show="*", width=50)
        self.api1_entry.pack(fill=tk.X, pady=3)

        ttk.Label(left, text="API 2 Key").pack(anchor="w")
        self.api2_entry = ttk.Entry(left, show="*", width=50)
        self.api2_entry.pack(fill=tk.X, pady=3)

        ttk.Label(left, text="Base URL").pack(anchor="w")
        self.base_url_entry = ttk.Entry(left, width=50)
        self.base_url_entry.insert(0, DEFAULT_BASE_URL)
        self.base_url_entry.pack(fill=tk.X, pady=3)

        ttk.Label(left, text="Model Name").pack(anchor="w")
        self.model_entry = ttk.Entry(left, width=50)
        self.model_entry.insert(0, DEFAULT_MODEL)
        self.model_entry.pack(fill=tk.X, pady=3)

        ttk.Label(left, text="Agent 1 Persona Description").pack(anchor="w", pady=(10, 0))
        self.role1_text = scrolledtext.ScrolledText(left, height=6)
        self.role1_text.insert(
            tk.END,
            "You are Agent 1. You are calm, rational, and good at proposing plans and analyzing problems."
        )
        self.role1_text.pack(fill=tk.X, pady=3)

        ttk.Label(left, text="Agent 2 Persona Description").pack(anchor="w", pady=(10, 0))
        self.role2_text = scrolledtext.ScrolledText(left, height=6)
        self.role2_text.insert(
            tk.END,
            "You are Agent 2. You are critical, skeptical, and good at identifying problems and counterexamples."
        )
        self.role2_text.pack(fill=tk.X, pady=3)

        ttk.Label(left, text="Initial Topic / Initial Message").pack(anchor="w", pady=(10, 0))
        self.initial_text = scrolledtext.ScrolledText(left, height=5)
        self.initial_text.insert(
            tk.END,
            "Please discuss how to design a multi-agent survival simulation system on an uninhabited island."
        )
        self.initial_text.pack(fill=tk.X, pady=3)

        param_frame = ttk.LabelFrame(left, text="Stop Conditions")
        param_frame.pack(fill=tk.X, pady=10)

        ttk.Label(param_frame, text="Number of Rounds").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.rounds_entry = ttk.Entry(param_frame, width=12)
        self.rounds_entry.insert(0, "10")
        self.rounds_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(param_frame, text="Runtime Limit / Minutes").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.time_entry = ttk.Entry(param_frame, width=12)
        self.time_entry.insert(0, "10")
        self.time_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(param_frame, text="Total Token Limit / k").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.token_entry = ttk.Entry(param_frame, width=12)
        self.token_entry.insert(0, "50")
        self.token_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(param_frame, text="Max Output Tokens per Call").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.max_output_entry = ttk.Entry(param_frame, width=12)
        self.max_output_entry.insert(0, "800")
        self.max_output_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(param_frame, text="Temperature").grid(row=4, column=0, sticky="w", padx=5, pady=5)
        self.temp_entry = ttk.Entry(param_frame, width=12)
        self.temp_entry.insert(0, "0.8")
        self.temp_entry.grid(row=4, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill=tk.X, pady=10)

        self.start_btn = ttk.Button(btn_frame, text="Start", command=self.start_chat)
        self.start_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        self.stop_btn = ttk.Button(btn_frame, text="Stop", command=self.stop_chat)
        self.stop_btn.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(5, 0))

        self.status_label = ttk.Label(left, text="Status: Idle")
        self.status_label.pack(anchor="w", pady=5)

        # -----------------
        # Right Log Panel
        # -----------------
        log_pane = ttk.PanedWindow(right, orient=tk.VERTICAL)
        log_pane.pack(fill=tk.BOTH, expand=True)

        conv_frame = ttk.LabelFrame(log_pane, text="Conversation Log")
        self.conversation_log = scrolledtext.ScrolledText(conv_frame, wrap=tk.WORD)
        self.conversation_log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        log_pane.add(conv_frame, weight=3)

        think_frame = ttk.LabelFrame(log_pane, text="Thinking / Status Log")
        self.thinking_log = scrolledtext.ScrolledText(think_frame, wrap=tk.WORD)
        self.thinking_log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        log_pane.add(think_frame, weight=1)

    def log_conversation(self, text):
        self.conversation_log.insert(tk.END, text + "\n")
        self.conversation_log.see(tk.END)

    def log_thinking(self, text):
        timestamp = time.strftime("%H:%M:%S")
        self.thinking_log.insert(tk.END, f"[{timestamp}] {text}\n")
        self.thinking_log.see(tk.END)

    def set_status(self, text):
        self.status_label.config(text=f"Status: {text}")

    def start_chat(self):
        if self.running:
            messagebox.showinfo("Notice", "The program is already running.")
            return

        api1 = self.api1_entry.get().strip()
        api2 = self.api2_entry.get().strip()

        if not api1 or not api2:
            messagebox.showerror("Error", "Please enter both API 1 Key and API 2 Key.")
            return

        self.stop_flag = False
        self.running = True
        self.total_tokens = 0
        self.history = []

        self.conversation_log.delete("1.0", tk.END)
        self.thinking_log.delete("1.0", tk.END)

        thread = threading.Thread(target=self.chat_loop, daemon=True)
        thread.start()

    def stop_chat(self):
        self.stop_flag = True
        self.log_thinking("Stop request received. The program will stop after the current API call finishes.")

    def chat_loop(self):
        try:
            api1 = self.api1_entry.get().strip()
            api2 = self.api2_entry.get().strip()
            base_url = self.base_url_entry.get().strip()
            model = self.model_entry.get().strip()

            role1 = self.role1_text.get("1.0", tk.END).strip()
            role2 = self.role2_text.get("1.0", tk.END).strip()
            initial_msg = self.initial_text.get("1.0", tk.END).strip()

            max_rounds = int(self.rounds_entry.get().strip())
            max_minutes = float(self.time_entry.get().strip())
            max_total_tokens = int(float(self.token_entry.get().strip()) * 1000)
            max_output_tokens = int(self.max_output_entry.get().strip())
            temperature = float(self.temp_entry.get().strip())

            start_time = time.time()
            end_time = start_time + max_minutes * 60

            self.root.after(0, self.set_status, "Running")
            self.root.after(0, self.log_thinking, "Initialization completed.")
            self.root.after(0, self.log_thinking, f"Model: {model}")
            self.root.after(0, self.log_thinking, f"Maximum rounds: {max_rounds}")
            self.root.after(0, self.log_thinking, f"Runtime limit: {max_minutes} minutes")
            self.root.after(0, self.log_thinking, f"Token limit: {max_total_tokens}")

            current_message = initial_msg

            self.history.append({
                "speaker": "User",
                "content": initial_msg
            })

            self.root.after(
                0,
                self.log_conversation,
                f"[Initial Topic]\n{initial_msg}\n"
            )

            for i in range(max_rounds):
                if self.stop_flag:
                    break

                if time.time() >= end_time:
                    self.root.after(0, self.log_thinking, "Runtime limit reached. Stopping.")
                    break

                if self.total_tokens >= max_total_tokens:
                    self.root.after(0, self.log_thinking, "Total token limit reached. Stopping.")
                    break

                # Agent 1 response
                self.root.after(0, self.log_thinking, f"Round {i + 1}: Agent 1 is generating a response.")
                reply1, usage1 = self.call_deepseek(
                    api_key=api1,
                    base_url=base_url,
                    model=model,
                    system_prompt=role1,
                    history=self.history,
                    current_input=current_message,
                    max_tokens=max_output_tokens,
                    temperature=temperature
                )

                if reply1 is None:
                    self.root.after(0, self.log_thinking, "Agent 1 API call failed. Stopping.")
                    break

                self.total_tokens += usage1
                self.history.append({
                    "speaker": "Agent 1",
                    "content": reply1
                })

                self.root.after(
                    0,
                    self.log_conversation,
                    f"[Agent 1 / Round {i + 1}]\n{reply1}\n"
                )
                self.root.after(
                    0,
                    self.log_thinking,
                    f"Agent 1 completed. Tokens used this call: {usage1}. Total tokens: {self.total_tokens}"
                )

                if self.stop_flag:
                    break

                if self.total_tokens >= max_total_tokens:
                    self.root.after(0, self.log_thinking, "Total token limit reached. Stopping.")
                    break

                # Agent 2 response
                self.root.after(0, self.log_thinking, f"Round {i + 1}: Agent 2 is generating a response.")
                reply2, usage2 = self.call_deepseek(
                    api_key=api2,
                    base_url=base_url,
                    model=model,
                    system_prompt=role2,
                    history=self.history,
                    current_input=reply1,
                    max_tokens=max_output_tokens,
                    temperature=temperature
                )

                if reply2 is None:
                    self.root.after(0, self.log_thinking, "Agent 2 API call failed. Stopping.")
                    break

                self.total_tokens += usage2
                self.history.append({
                    "speaker": "Agent 2",
                    "content": reply2
                })

                self.root.after(
                    0,
                    self.log_conversation,
                    f"[Agent 2 / Round {i + 1}]\n{reply2}\n"
                )
                self.root.after(
                    0,
                    self.log_thinking,
                    f"Agent 2 completed. Tokens used this call: {usage2}. Total tokens: {self.total_tokens}"
                )

                current_message = reply2

            self.root.after(0, self.log_thinking, "Run finished.")
            self.root.after(0, self.set_status, f"Finished. Total tokens: {self.total_tokens}")

        except Exception as e:
            self.root.after(0, self.log_thinking, f"Program error: {str(e)}")
            self.root.after(0, self.set_status, "Error")
        finally:
            self.running = False

    def call_deepseek(
        self,
        api_key,
        base_url,
        model,
        system_prompt,
        history,
        current_input,
        max_tokens=800,
        temperature=0.8
    ):
        """
        OpenAI-compatible Chat Completions API call.

        If the endpoint or model name of DeepSeek v4 Flash is different,
        you only need to change the Base URL or Model Name in the GUI.
        """

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        # Keep only the most recent 12 entries to control context length and token usage.
        recent_history = history[-12:]

        for item in recent_history:
            speaker = item["speaker"]
            content = item["content"]

            if speaker == "Agent 1":
                messages.append({
                    "role": "assistant",
                    "content": f"Agent 1: {content}"
                })
            elif speaker == "Agent 2":
                messages.append({
                    "role": "assistant",
                    "content": f"Agent 2: {content}"
                })
            else:
                messages.append({
                    "role": "user",
                    "content": content
                })

        messages.append({
            "role": "user",
            "content": (
                "Please continue the conversation based on the dialogue above. "
                "Do not repeat previous content. Move the discussion forward directly.\n\n"
                f"Previous message:\n{current_input}"
            )
        })

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False
        }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(
                base_url,
                headers=headers,
                data=json.dumps(payload),
                timeout=120
            )

            if response.status_code != 200:
                self.root.after(
                    0,
                    self.log_thinking,
                    f"API Error {response.status_code}: {response.text[:800]}"
                )
                return None, 0

            data = response.json()

            content = data["choices"][0]["message"].get("content", "")

            usage = data.get("usage", {})
            total_tokens = usage.get("total_tokens")

            # If the API does not return usage data, estimate token usage roughly from character count.
            if total_tokens is None:
                total_chars = sum(len(m.get("content", "")) for m in messages) + len(content)
                total_tokens = max(1, total_chars // 2)

            return content.strip(), int(total_tokens)

        except Exception as e:
            self.root.after(0, self.log_thinking, f"API call exception: {str(e)}")
            return None, 0


if __name__ == "__main__":
    root = tk.Tk()
    app = DualAgentChatApp(root)
    root.mainloop()