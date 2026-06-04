"""
gui.py - Graphical User Interface for AdamBot
Navodita Infotech AI Internship Project
Author: [Your Name]

This module provides a beautiful Tkinter-based chat interface
with conversation history, confidence display, and topic categories.
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
from datetime import datetime
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import chatbot logic
try:
    from chatbot import predict_intent, get_response, save_history, export_history, conversation_history, show_stats
except FileNotFoundError:
    print("ERROR: Please run 'python train.py' first!")
    sys.exit(1)


# ─── Color Theme ─────────────────────────────────────────────────────────────
BG_DARK      = "#1a1a2e"
BG_MEDIUM    = "#16213e"
BG_LIGHT     = "#0f3460"
ACCENT       = "#e94560"
ACCENT2      = "#f5a623"
TEXT_WHITE   = "#eaeaea"
TEXT_GRAY    = "#a0a0b0"
BOT_BUBBLE   = "#1e3a5f"
USER_BUBBLE  = "#e94560"
SUCCESS      = "#4CAF50"
FONT_MAIN    = ("Segoe UI", 11)
FONT_BOLD    = ("Segoe UI", 11, "bold")
FONT_TITLE   = ("Segoe UI", 16, "bold")
FONT_SMALL   = ("Segoe UI", 9)


class GKChatbotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AdamBot - AI Internship Project | Navodita Infotech")
        self.root.geometry("900x650")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(True, True)

        self.message_count = 0
        self.build_ui()
        self.show_welcome()

    # ── UI Builder ────────────────────────────────────────────────────────────
    def build_ui(self):
        """Build all UI components."""
        self.build_header()
        self.build_main_area()
        self.build_input_area()
        self.build_status_bar()

    def build_header(self):
        header = tk.Frame(self.root, bg=BG_LIGHT, height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        # Logo / title
        tk.Label(header, text="🤖  AdamBot", font=FONT_TITLE,
                 bg=BG_LIGHT, fg=TEXT_WHITE).pack(side=tk.LEFT, padx=20, pady=15)

        tk.Label(header, text="Your Personal Knowledge Assistant",
                 font=FONT_SMALL, bg=BG_LIGHT, fg=TEXT_GRAY).pack(side=tk.LEFT, padx=5, pady=15)

        # Header buttons
        btn_frame = tk.Frame(header, bg=BG_LIGHT)
        btn_frame.pack(side=tk.RIGHT, padx=15)

        tk.Button(btn_frame, text="📊 Stats", font=FONT_SMALL,
                  bg=ACCENT2, fg="white", relief="flat", cursor="hand2",
                  command=self.show_stats_popup, padx=8).pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="💾 Export", font=FONT_SMALL,
                  bg=SUCCESS, fg="white", relief="flat", cursor="hand2",
                  command=self.export_chat, padx=8).pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="🗑 Clear", font=FONT_SMALL,
                  bg="#555", fg="white", relief="flat", cursor="hand2",
                  command=self.clear_chat, padx=8).pack(side=tk.LEFT, padx=3)

    def build_main_area(self):
        main = tk.Frame(self.root, bg=BG_DARK)
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # ── Left: Chat area ──
        chat_frame = tk.Frame(main, bg=BG_DARK)
        chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(chat_frame, text="Conversation", font=FONT_SMALL,
                 bg=BG_DARK, fg=TEXT_GRAY).pack(anchor="w", padx=5)

        self.chat_display = scrolledtext.ScrolledText(
            chat_frame, wrap=tk.WORD, font=FONT_MAIN,
            bg=BG_MEDIUM, fg=TEXT_WHITE, relief="flat",
            insertbackground=TEXT_WHITE, state=tk.DISABLED,
            padx=10, pady=10, spacing3=5
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)

        # Configure text tags
        self.chat_display.tag_config("user_label", foreground=ACCENT, font=FONT_BOLD)
        self.chat_display.tag_config("bot_label",  foreground=ACCENT2, font=FONT_BOLD)
        self.chat_display.tag_config("user_msg",   foreground=TEXT_WHITE, font=FONT_MAIN)
        self.chat_display.tag_config("bot_msg",    foreground="#d0e8ff", font=FONT_MAIN)
        self.chat_display.tag_config("confidence", foreground=TEXT_GRAY, font=FONT_SMALL)
        self.chat_display.tag_config("timestamp",  foreground="#555577", font=FONT_SMALL)
        self.chat_display.tag_config("divider",    foreground="#333355")
        self.chat_display.tag_config("welcome",    foreground=ACCENT2, font=("Segoe UI", 12, "bold"))
        self.chat_display.tag_config("welcome_sub",foreground=TEXT_GRAY, font=FONT_SMALL)

        # ── Right: Topics sidebar ──
        sidebar = tk.Frame(main, bg=BG_MEDIUM, width=200)
        sidebar.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="📚 Topic Shortcuts", font=FONT_BOLD,
                 bg=BG_MEDIUM, fg=TEXT_WHITE).pack(pady=(10, 5), padx=10)

        tk.Frame(sidebar, bg=ACCENT, height=1).pack(fill=tk.X, padx=10)

        topics = [
            ("🌍 Geography",    "What is the largest ocean?"),
            ("🔬 Science",      "What is photosynthesis?"),
            ("🪐 Space",        "How many planets are there?"),
            ("🏔 Earth",        "What are the layers of Earth?"),
            ("💡 Inventions",   "Who invented the light bulb?"),
            ("🧬 Biology",      "What is DNA?"),
            ("📐 Physics",      "What are Newton's laws of motion?"),
            ("🌐 Countries",    "What is the largest country?"),
            ("🏙 Capitals",     "What is the capital of India?"),
            ("🧮 Numbers",      "How many bones in human body?"),
        ]

        for label, query in topics:
            btn = tk.Button(
                sidebar, text=label, font=FONT_SMALL,
                bg=BG_MEDIUM, fg=TEXT_WHITE, relief="flat",
                activebackground=BG_LIGHT, activeforeground=TEXT_WHITE,
                cursor="hand2", anchor="w", padx=10, pady=4,
                command=lambda q=query: self.quick_ask(q)
            )
            btn.pack(fill=tk.X, padx=5, pady=1)

        # Confidence meter
        tk.Frame(sidebar, bg="#333355", height=1).pack(fill=tk.X, padx=10, pady=8)
        tk.Label(sidebar, text="Last Confidence", font=FONT_SMALL,
                 bg=BG_MEDIUM, fg=TEXT_GRAY).pack()
        self.confidence_var = tk.StringVar(value="—")
        tk.Label(sidebar, textvariable=self.confidence_var,
                 font=("Segoe UI", 20, "bold"), bg=BG_MEDIUM, fg=ACCENT2).pack(pady=2)

        self.conf_bar = ttk.Progressbar(sidebar, length=160, mode='determinate')
        self.conf_bar.pack(padx=15, pady=4)

        tk.Label(sidebar, text="Messages: 0", font=FONT_SMALL,
                 bg=BG_MEDIUM, fg=TEXT_GRAY).pack(pady=2)
        self.msg_count_label = tk.Label(sidebar, text="0",
                 font=("Segoe UI", 18, "bold"), bg=BG_MEDIUM, fg=TEXT_WHITE)
        self.msg_count_label.pack()

    def build_input_area(self):
        input_frame = tk.Frame(self.root, bg=BG_DARK, pady=5)
        input_frame.pack(fill=tk.X, padx=10, pady=(0, 5))

        self.user_entry = tk.Entry(
            input_frame, font=FONT_MAIN, bg=BG_MEDIUM, fg=TEXT_WHITE,
            insertbackground=TEXT_WHITE, relief="flat",
            highlightthickness=2, highlightcolor=ACCENT,
            highlightbackground="#333355"
        )
        self.user_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=10, padx=(0, 8))
        self.user_entry.bind("<Return>", lambda e: self.send_message())
        self.user_entry.focus()

        self.send_btn = tk.Button(
            input_frame, text="Send ➤", font=FONT_BOLD,
            bg=ACCENT, fg="white", relief="flat", cursor="hand2",
            activebackground="#c73652", padx=20, pady=8,
            command=self.send_message
        )
        self.send_btn.pack(side=tk.RIGHT)

    def build_status_bar(self):
        self.status_var = tk.StringVar(value="Ready — Type a question and press Enter or click Send")
        status = tk.Label(self.root, textvariable=self.status_var,
                          font=FONT_SMALL, bg=BG_LIGHT, fg=TEXT_GRAY, anchor="w")
        status.pack(fill=tk.X, side=tk.BOTTOM)

    # ── Chat Logic ────────────────────────────────────────────────────────────
    def show_welcome(self):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "  Welcome to AdamBot 🤖\n", "welcome")
        self.chat_display.insert(tk.END, "  Ask me anything about Science, Geography, History & more.\n", "welcome_sub")
        self.chat_display.insert(tk.END, "  Use the topic buttons on the right to get started quickly.\n\n", "welcome_sub")
        self.chat_display.config(state=tk.DISABLED)

    def send_message(self):
        user_text = self.user_entry.get().strip()
        if not user_text:
            return

        self.user_entry.delete(0, tk.END)
        self.message_count += 1
        self.msg_count_label.config(text=str(self.message_count))

        # Display user message
        time_str = datetime.now().strftime("%H:%M")
        self.append_message("You", user_text, "user_label", "user_msg", time_str)

        # Get bot response
        tag, confidence = predict_intent(user_text)
        response = get_response(tag)
        save_history(user_text, response, tag, confidence)

        # Display bot message
        self.append_message("Bot", response, "bot_label", "bot_msg", time_str,
                            confidence=confidence, intent=tag)

        # Update confidence meter
        self.confidence_var.set(f"{confidence}%")
        self.conf_bar['value'] = confidence

        # Update status
        self.status_var.set(f"Intent: {tag}  |  Confidence: {confidence}%  |  Messages: {self.message_count}")

    def append_message(self, sender, text, label_tag, msg_tag, time_str,
                       confidence=None, intent=None):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"\n{sender}  [{time_str}]\n", label_tag)
        self.chat_display.insert(tk.END, f"  {text}\n", msg_tag)
        if confidence is not None:
            self.chat_display.insert(tk.END,
                f"  ↳ Intent: {intent}  |  Confidence: {confidence}%\n", "confidence")
        self.chat_display.insert(tk.END, "  " + "─" * 50 + "\n", "divider")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)

    def quick_ask(self, query):
        self.user_entry.delete(0, tk.END)
        self.user_entry.insert(0, query)
        self.send_message()

    def clear_chat(self):
        if messagebox.askyesno("Clear Chat", "Clear all conversation history?"):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete(1.0, tk.END)
            self.chat_display.config(state=tk.DISABLED)
            conversation_history.clear()
            self.message_count = 0
            self.msg_count_label.config(text="0")
            self.confidence_var.set("—")
            self.conf_bar['value'] = 0
            self.show_welcome()
            self.status_var.set("Chat cleared — Ready for new conversation")

    def export_chat(self):
        export_history()
        messagebox.showinfo("Exported", "Conversation saved to a .txt file in your project folder!")

    def show_stats_popup(self):
        if not conversation_history:
            messagebox.showinfo("Stats", "No conversation data yet.\nAsk some questions first!")
            return
        total     = len(conversation_history)
        fallbacks = sum(1 for h in conversation_history if h['intent'] == 'fallback')
        avg_conf  = sum(h['confidence'] for h in conversation_history) / total
        answered  = total - fallbacks

        stats_text = (
            f"Session Statistics\n"
            f"{'=' * 30}\n"
            f"Total Questions  : {total}\n"
            f"Answered         : {answered}\n"
            f"Unanswered       : {fallbacks}\n"
            f"Accuracy         : {(answered/total)*100:.1f}%\n"
            f"Avg Confidence   : {avg_conf:.1f}%\n"
        )
        messagebox.showinfo("Session Stats", stats_text)


# ── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = GKChatbotGUI(root)
    root.mainloop()