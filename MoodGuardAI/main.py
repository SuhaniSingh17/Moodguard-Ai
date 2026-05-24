import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from datetime import datetime
import webbrowser
import matplotlib.pyplot as plt
from database import *
import random

last_index = {"Happy": -1, "Normal": -1, "Sad": -1}
quiz_active = False
current_user = None

youtube_links = {
    "Happy": "https://www.youtube.com/watch?v=ZbZSe6N_BXs",
    "Normal": "https://www.youtube.com/watch?v=YQHsXMglC9A",
    "Sad": "https://www.youtube.com/watch?v=KQ6zr6kCPj8"
}

happy_quotes = [
    "Keep smiling, it looks good on you 🌸",
    "Your happiness is contagious ✨",
    "Small joys make the biggest days 💛",
    "You’re doing great, keep shining 🌈",
    "Today suits your smile 😊"
]

motivational_quotes = [
    "Every day is a fresh start 💪",
    "Progress matters more than perfection 🚀",
    "You are capable of amazing things 🌟",
    "One step at a time, you’ve got this 👍",
    "Believe in yourself a little more 💙"
]

sad_jokes = [
    "Why don’t programmers like nature? Too many bugs 😄",
    "Why did the computer get cold? It forgot to close Windows 😂",
    "I tried to be productive… then Wi-Fi said no 😅",
    "Why was the math book sad? Too many problems 😆",
    "I told my computer a joke… it froze 🤭"
]

class ScrollableFrame(tk.Frame):
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)

        self.canvas = tk.Canvas(self, bg="#d6eaf8", highlightthickness=0)

        scrollbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview
        )

        self.scrollable_window = tk.Frame(
            self.canvas,
            bg="#ebf5fb",
            padx=40,
            pady=40,
            highlightbackground="#2e86c1",
            highlightthickness=2
        )

        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.window_id = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_window,
            anchor="center"
        )

        self.scrollable_window.bind(
            "<Configure>",
            self._on_frame_configure
        )

        self.canvas.bind(
            "<Configure>",
            self._on_canvas_configure
        )

        def _on_mousewheel(event):
            self.canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def _on_frame_configure(self, event):
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

        self._center_window()

    def _on_canvas_configure(self, event):
        self.draw_emoji_background()
        self._center_window()

    def _center_window(self):
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        content_height = self.scrollable_window.winfo_reqheight()

        y_pos = max(
            canvas_height / 2,
            content_height / 2 + 20
        )

        self.canvas.coords(
            self.window_id,
            canvas_width / 2,
            y_pos
        )

    def draw_emoji_background(self):
        self.canvas.delete("bg_emoji")

        w = self.canvas.winfo_width()

        h = max(
            self.canvas.winfo_height(),
            self.scrollable_window.winfo_reqheight() + 200
        )

        emojis = [
            "😊", "😢", "😐", "🙂", "😄",
            "😭", "😇", "🥳", "😔", "😴"
        ]

        spacing_x = 160
        spacing_y = 160

        for y in range(0, h, spacing_y):
            for x in range(0, w, spacing_x):
                rx = x + random.randint(-30, 30)
                ry = y + random.randint(-30, 30)

                emoji = emojis[
                    (x + y) // spacing_x % len(emojis)
                ]

                self.canvas.create_text(
                    rx,
                    ry,
                    text=emoji,
                    font=("Arial", 42, "bold"),
                    fill="#aed6f1",
                    tags="bg_emoji"
                )

        self.canvas.tag_lower("bg_emoji")


def next_message(mood):
    data = {
        "Happy": happy_quotes,
        "Normal": motivational_quotes,
        "Sad": sad_jokes
    }

    last_index[mood] = (
        last_index[mood] + 1
    ) % len(data[mood])

    return data[mood][last_index[mood]]


def load_moods_gui(user):
    mood_list.delete(0, tk.END)

    records = load_moods(user)

    for row in records:
        date, mood, text = row

        mood_list.insert(
            tk.END,
            f"{date} | {mood} | {text}"
        )


quiz_questions = [
    "Did you feel energetic today?",
    "Did you smile or laugh today?",
    "Did you feel calm today?",
    "Did you enjoy your activities?",
    "Did you feel hopeful?",
    "Did you feel focused today?",
    "Did you feel confident today?",
    "Did you sleep well last night?",
    "Did you feel socially connected?",
    "Did you manage stress well today?"
]

quiz_index = 0
score = 0


def start_quiz():
    global quiz_index, score, quiz_active

    quiz_index = 0
    score = 0
    quiz_active = True

    question_label.config(
        text=quiz_questions[quiz_index]
    )

    custom_mood_entry.delete(0, tk.END)


def answer_quiz(value):
    global quiz_index, score, quiz_active

    if not quiz_active:
        return

    score += value
    quiz_index += 1

    if quiz_index < len(quiz_questions):
        question_label.config(
            text=quiz_questions[quiz_index]
        )

    else:
        quiz_active = False
        handle_completion()


def handle_completion():
    written_text = custom_mood_entry.get().strip()
    determine_mood(written_text)


def determine_mood(written_text):
    max_score = len(quiz_questions)

    if score >= max_score * 0.75:
        mood = "Happy"

    elif score <= max_score * 0.35:
        mood = "Sad"

    else:
        mood = "Normal"

    result.config(
        text=f"{mood}",
        fg="blue"
    )

    quote_label.config(
        text=next_message(mood)
    )

    save_mood(
        current_user,
        mood,
        written_text,
        score
    )

    load_moods_gui(current_user)

    if check_7_day_sad(current_user):
        messagebox.showwarning(
            "Warning",
            "Patient sad for 7 consecutive days"
        )

    question_label.config(
        text="Analysis complete!"
    )

    if mood in youtube_links:
        if messagebox.askyesno(
            "Watch Video",
            "Watch recommended YouTube video?"
        ):
            webbrowser.open(youtube_links[mood])


def show_graph(user):
    records = load_moods(user)

    if not records:
        messagebox.showinfo(
            "Info",
            "No data available"
        )
        return

    days = []
    scores = []

    mapping = {
        "Sad": 1,
        "Normal": 2,
        "Happy": 3
    }

    for row in records:
        d = row[0]
        m = row[1]

        days.append(d.split(" ")[0])
        scores.append(mapping.get(m, 2))

    plt.figure(figsize=(8, 4))

    plt.plot(days, scores, marker="o")

    plt.yticks(
        [1, 2, 3],
        ["Sad", "Normal", "Happy"]
    )

    plt.xticks(rotation=45)

    plt.title("Mood Trend")

    plt.tight_layout()

    plt.show()


def open_main_app(user):
    global question_label
    global result
    global mood_list
    global quote_label
    global date_var
    global custom_mood_entry
    global current_user

    current_user = user

    app = tk.Tk()

    app.state("zoomed")

    app.title("Mood Tracker")

    main_scroll = ScrollableFrame(app)

    main_scroll.pack(fill="both", expand=True)

    card = main_scroll.scrollable_window

    tk.Label(
        card,
        text=f"Welcome {user}",
        font=("Arial", 22, "bold"),
        bg="#ebf5fb"
    ).pack()

    tk.Label(
        card,
        text=f"Age: {get_user_age(user)}",
        font=("Arial", 18),
        bg="#ebf5fb"
    ).pack(pady=5)

    date_var = tk.StringVar(
        value=datetime.now().strftime("%Y-%m-%d %H:%M")
    )

    tk.Entry(
        card,
        textvariable=date_var,
        font=("Arial", 16),
        width=40
    ).pack(pady=10)

    question_label = tk.Label(
        card,
        font=("Arial", 18),
        bg="#ebf5fb",
        wraplength=720
    )

    question_label.pack()

    tk.Button(
        card,
        text="Start Analysis",
        font=("Arial", 16),
        bg="#aed6f1",
        command=start_quiz
    ).pack(pady=10)

    tk.Label(
        card,
        text="How do you feel (your own words):",
        font=("Arial", 14),
        bg="#ebf5fb"
    ).pack()

    custom_mood_entry = tk.Entry(
        card,
        font=("Arial", 14),
        width=60
    )

    custom_mood_entry.pack(pady=5)

    btn_frame = tk.Frame(card, bg="#ebf5fb")

    btn_frame.pack(pady=5)

    tk.Button(
        btn_frame,
        text="YES",
        width=10,
        font=("Arial", 14),
        command=lambda: answer_quiz(1)
    ).pack(side="left", padx=5)

    tk.Button(
        btn_frame,
        text="MAYBE",
        width=10,
        font=("Arial", 14),
        command=lambda: answer_quiz(0.5)
    ).pack(side="left", padx=5)

    tk.Button(
        btn_frame,
        text="NO",
        width=10,
        font=("Arial", 14),
        command=lambda: answer_quiz(0)
    ).pack(side="left", padx=5)

    result = tk.Label(
        card,
        font=("Arial", 20, "bold"),
        bg="#ebf5fb"
    )

    result.pack(pady=5)

    quote_label = tk.Label(
        card,
        font=("Arial", 16, "italic"),
        bg="#ebf5fb",
        wraplength=720
    )

    quote_label.pack(pady=5)

    tk.Label(
        card,
        text="Mood History",
        font=("Arial", 18, "bold"),
        bg="#ebf5fb"
    ).pack(pady=10)

    mood_list = tk.Listbox(
        card,
        width=80,
        height=12,
        font=("Arial", 14)
    )

    mood_list.pack()

    load_moods_gui(user)

    def show_consultations():
        consult_win = tk.Toplevel()

        consult_win.title("Consultations")

        consult_list = tk.Listbox(
            consult_win,
            width=80,
            height=15,
            font=("Arial", 14)
        )

        consult_list.pack(padx=10, pady=10)

        consultations = get_consultations(user)

        for c in consultations:
            consult_list.insert(
                tk.END,
                f"{c[2]} | {c[0]} | {c[1]}"
            )

    tk.Button(
        card,
        text="View Consultations",
        font=("Arial", 14),
        command=show_consultations
    ).pack(pady=5)

    tk.Button(
        card,
        text="Show Graph",
        font=("Arial", 14),
        command=lambda: show_graph(user)
    ).pack(pady=5)

    tk.Button(
        card,
        text="Logout",
        font=("Arial", 14),
        command=lambda: (
            app.destroy(),
            open_login_window()
        )
    ).pack(pady=10)

    app.mainloop()


def open_doctor_view(user):
    win = tk.Tk()

    win.state("zoomed")

    win.title("Doctor View")

    doc_scroll = ScrollableFrame(win)

    doc_scroll.pack(fill="both", expand=True)

    card = doc_scroll.scrollable_window

    tk.Label(
        card,
        text=f"Doctor Panel for {user}",
        font=("Arial", 22, "bold"),
        bg="#ebf5fb"
    ).pack()

    tk.Label(
        card,
        text=f"Age: {get_user_age(user)}",
        font=("Arial", 18),
        bg="#ebf5fb"
    ).pack(pady=5)

    lb = tk.Listbox(
        card,
        width=80,
        height=15,
        font=("Arial", 14)
    )

    lb.pack(pady=10)

    records = load_moods(user)

    for row in records:
        lb.insert(
            tk.END,
            f"{row[0]} | {row[1]} | {row[2]}"
        )

    def doctor_consultation():
        consult_text = simpledialog.askstring(
            "Consultation",
            "Enter consultation/prescription:"
        )

        if consult_text:
            add_consultation(
                user,
                "Doctor",
                consult_text
            )

            lb.insert(
                tk.END,
                f"{datetime.now()} | Consultation | {consult_text}"
            )

    tk.Button(
        card,
        text="Add Consultation",
        font=("Arial", 14),
        command=doctor_consultation
    ).pack(pady=5)

    tk.Button(
        card,
        text="Logout",
        font=("Arial", 14),
        command=lambda: (
            win.destroy(),
            open_login_window()
        )
    ).pack(pady=10)

    win.mainloop()


def open_login_window():
    global login_win
    global li_user
    global li_pass

    login_win = tk.Tk()

    login_win.state("zoomed")

    login_win.title("Login")

    login_scroll = ScrollableFrame(login_win)

    login_scroll.pack(fill="both", expand=True)

    card = login_scroll.scrollable_window

    tk.Label(
        card,
        text="Patient/Doctor Name",
        font=("Arial", 14),
        bg="#ebf5fb"
    ).pack()

    li_user = tk.Entry(card, font=("Arial", 16))

    li_user.pack(pady=5)

    tk.Label(
        card,
        text="Password",
        font=("Arial", 14),
        bg="#ebf5fb"
    ).pack()

    li_pass = tk.Entry(
        card,
        font=("Arial", 16),
        show="*"
    )

    li_pass.pack(pady=5)

    tk.Button(
        card,
        text="User Login",
        font=("Arial", 16),
        command=login_user
    ).pack(pady=5)

    tk.Button(
        card,
        text="Doctor Login",
        font=("Arial", 16),
        command=login_doctor
    ).pack(pady=5)

    tk.Button(
        card,
        text="Create Account",
        font=("Arial", 16),
        command=open_signup
    ).pack(pady=5)

    login_win.mainloop()


def login_user():
    username = li_user.get().strip()

    password = li_pass.get().strip()

    if check_user(username, password):
        login_win.destroy()
        open_main_app(username)

    else:
        messagebox.showerror(
            "Error",
            "Invalid Login"
        )


def login_doctor():
    username = li_user.get().strip()

    password = li_pass.get().strip()

    if check_user(username, password):
        login_win.destroy()
        open_doctor_view(username)

    else:
        messagebox.showerror(
            "Error",
            "Invalid Credentials"
        )


def open_signup():
    signup_win = tk.Toplevel()

    signup_win.state("zoomed")

    signup_win.title("Sign Up")

    signup_scroll = ScrollableFrame(signup_win)

    signup_scroll.pack(fill="both", expand=True)

    card = signup_scroll.scrollable_window

    tk.Label(
        card,
        text="Create Account",
        font=("Arial", 24, "bold"),
        bg="#ebf5fb"
    ).pack(pady=10)

    tk.Label(
        card,
        text="Patient Name",
        font=("Arial", 14),
        bg="#ebf5fb"
    ).pack()

    su_user = tk.Entry(card, font=("Arial", 16))

    su_user.pack(pady=5)

    tk.Label(
        card,
        text="Password",
        font=("Arial", 14),
        bg="#ebf5fb"
    ).pack()

    su_pass = tk.Entry(
        card,
        font=("Arial", 16),
        show="*"
    )

    su_pass.pack(pady=5)

    tk.Label(
        card,
        text="Age",
        font=("Arial", 14),
        bg="#ebf5fb"
    ).pack()

    su_age = tk.Entry(card, font=("Arial", 16))

    su_age.pack(pady=5)

    def create_account():
        success = save_user(
            su_user.get().strip(),
            su_pass.get().strip(),
            su_age.get().strip()
        )

        if success:
            messagebox.showinfo(
                "Success",
                "Account created successfully"
            )

            signup_win.destroy()

        else:
            messagebox.showerror(
                "Error",
                "Username already exists"
            )

    tk.Button(
        card,
        text="Sign Up",
        font=("Arial", 16),
        command=create_account
    ).pack(pady=10)


if __name__ == "__main__":
    open_login_window()