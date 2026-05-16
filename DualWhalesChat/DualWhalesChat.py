import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
import requests
import json


# =========================
# 可根据 DeepSeek API 修改
# =========================
DEFAULT_BASE_URL = "https://api.deepseek.com/v1/chat/completions"
DEFAULT_MODEL = "deepseek-chat"  # 如果你有 deepseek-v4-flash 的实际模型名，在 GUI 里改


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
        # Left controls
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

        ttk.Label(left, text="角色 1 身份描述").pack(anchor="w", pady=(10, 0))
        self.role1_text = scrolledtext.ScrolledText(left, height=6)
        self.role1_text.insert(
            tk.END,
            "你是 Agent 1。你冷静、理性，擅长提出计划和分析问题。"
        )
        self.role1_text.pack(fill=tk.X, pady=3)

        ttk.Label(left, text="角色 2 身份描述").pack(anchor="w", pady=(10, 0))
        self.role2_text = scrolledtext.ScrolledText(left, height=6)
        self.role2_text.insert(
            tk.END,
            "你是 Agent 2。你批判性强，擅长指出问题和提出反例。"
        )
        self.role2_text.pack(fill=tk.X, pady=3)

        ttk.Label(left, text="初始话题 / 初始消息").pack(anchor="w", pady=(10, 0))
        self.initial_text = scrolledtext.ScrolledText(left, height=5)
        self.initial_text.insert(
            tk.END,
            "请围绕“如何设计一个无人荒岛上的多智能体生存模拟系统”展开讨论。"
        )
        self.initial_text.pack(fill=tk.X, pady=3)

        param_frame = ttk.LabelFrame(left, text="停止条件")
        param_frame.pack(fill=tk.X, pady=10)

        ttk.Label(param_frame, text="运行轮数").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.rounds_entry = ttk.Entry(param_frame, width=12)
        self.rounds_entry.insert(0, "10")
        self.rounds_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(param_frame, text="运行时间上限 / 分钟").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.time_entry = ttk.Entry(param_frame, width=12)
        self.time_entry.insert(0, "10")
        self.time_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(param_frame, text="总 token 上限 / k").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.token_entry = ttk.Entry(param_frame, width=12)
        self.token_entry.insert(0, "50")
        self.token_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(param_frame, text="单次最大输出 token").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.max_output_entry = ttk.Entry(param_frame, width=12)
        self.max_output_entry.insert(0, "800")
        self.max_output_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(param_frame, text="Temperature").grid(row=4, column=0, sticky="w", padx=5, pady=5)
        self.temp_entry = ttk.Entry(param_frame, width=12)
        self.temp_entry.insert(0, "0.8")
        self.temp_entry.grid(row=4, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill=tk.X, pady=10)

        self.start_btn = ttk.Button(btn_frame, text="开始运行", command=self.start_chat)
        self.start_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        self.stop_btn = ttk.Button(btn_frame, text="停止", command=self.stop_chat)
        self.stop_btn.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(5, 0))

        self.status_label = ttk.Label(left, text="状态：未运行")
        self.status_label.pack(anchor="w", pady=5)

        # -----------------
        # Right logs
        # -----------------
        log_pane = ttk.PanedWindow(right, orient=tk.VERTICAL)
        log_pane.pack(fill=tk.BOTH, expand=True)

        conv_frame = ttk.LabelFrame(log_pane, text="对话 Log")
        self.conversation_log = scrolledtext.ScrolledText(conv_frame, wrap=tk.WORD)
        self.conversation_log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        log_pane.add(conv_frame, weight=3)

        think_frame = ttk.LabelFrame(log_pane, text="思考 / 状态 Log")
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
        self.status_label.config(text=f"状态：{text}")

    def start_chat(self):
        if self.running:
            messagebox.showinfo("提示", "程序已经在运行中。")
            return

        api1 = self.api1_entry.get().strip()
        api2 = self.api2_entry.get().strip()

        if not api1 or not api2:
            messagebox.showerror("错误", "请填写 API 1 和 API 2。")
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
        self.log_thinking("收到停止指令，将在当前 API 调用结束后停止。")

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

            self.root.after(0, self.set_status, "运行中")
            self.root.after(0, self.log_thinking, "初始化完成。")
            self.root.after(0, self.log_thinking, f"模型：{model}")
            self.root.after(0, self.log_thinking, f"最大轮数：{max_rounds}")
            self.root.after(0, self.log_thinking, f"时间上限：{max_minutes} 分钟")
            self.root.after(0, self.log_thinking, f"Token 上限：{max_total_tokens}")

            current_message = initial_msg

            self.history.append({
                "speaker": "User",
                "content": initial_msg
            })

            self.root.after(
                0,
                self.log_conversation,
                f"【Initial Topic】\n{initial_msg}\n"
            )

            for i in range(max_rounds):
                if self.stop_flag:
                    break

                if time.time() >= end_time:
                    self.root.after(0, self.log_thinking, "达到运行时间上限，停止。")
                    break

                if self.total_tokens >= max_total_tokens:
                    self.root.after(0, self.log_thinking, "达到总 token 上限，停止。")
                    break

                # Agent 1 回答
                self.root.after(0, self.log_thinking, f"Round {i + 1}: Agent 1 正在生成回复。")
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
                    self.root.after(0, self.log_thinking, "Agent 1 调用失败，停止。")
                    break

                self.total_tokens += usage1
                self.history.append({
                    "speaker": "Agent 1",
                    "content": reply1
                })

                self.root.after(
                    0,
                    self.log_conversation,
                    f"【Agent 1 / Round {i + 1}】\n{reply1}\n"
                )
                self.root.after(
                    0,
                    self.log_thinking,
                    f"Agent 1 完成。本次 token: {usage1}，累计 token: {self.total_tokens}"
                )

                if self.stop_flag:
                    break

                if self.total_tokens >= max_total_tokens:
                    self.root.after(0, self.log_thinking, "达到总 token 上限，停止。")
                    break

                # Agent 2 回答
                self.root.after(0, self.log_thinking, f"Round {i + 1}: Agent 2 正在生成回复。")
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
                    self.root.after(0, self.log_thinking, "Agent 2 调用失败，停止。")
                    break

                self.total_tokens += usage2
                self.history.append({
                    "speaker": "Agent 2",
                    "content": reply2
                })

                self.root.after(
                    0,
                    self.log_conversation,
                    f"【Agent 2 / Round {i + 1}】\n{reply2}\n"
                )
                self.root.after(
                    0,
                    self.log_thinking,
                    f"Agent 2 完成。本次 token: {usage2}，累计 token: {self.total_tokens}"
                )

                current_message = reply2

            self.root.after(0, self.log_thinking, "运行结束。")
            self.root.after(0, self.set_status, f"已结束，累计 token: {self.total_tokens}")

        except Exception as e:
            self.root.after(0, self.log_thinking, f"程序错误：{str(e)}")
            self.root.after(0, self.set_status, "错误")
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
        OpenAI-compatible Chat Completions API 调用。
        如果 DeepSeek v4 flash 的 endpoint 或 model 名不同，只需要改 GUI 里的 Base URL / Model Name。
        """

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        # 控制上下文长度：只保留最近 12 条，避免爆 token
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
                "请基于以上对话继续回应。"
                "不要重复前文，直接推进讨论。\n\n"
                f"上一条内容：\n{current_input}"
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

            # 如果 API 没返回 usage，则用字符数粗略估算
            if total_tokens is None:
                total_chars = sum(len(m.get("content", "")) for m in messages) + len(content)
                total_tokens = max(1, total_chars // 2)

            return content.strip(), int(total_tokens)

        except Exception as e:
            self.root.after(0, self.log_thinking, f"API 调用异常：{str(e)}")
            return None, 0


if __name__ == "__main__":
    root = tk.Tk()
    app = DualAgentChatApp(root)
    root.mainloop()
