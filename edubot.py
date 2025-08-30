import tkinter as tk
from tkinter import scrolledtext, messagebox, Frame, Label, Button
import google.generativeai as genai
import os
import threading
from dotenv import load_dotenv
from PIL import Image, ImageTk
import time
load_dotenv()

class HealthcareChatbot:
    def __init__(self, root):
        self.root = root
        self.root.title("HealthCare Chatbot")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f8f9fa")
        self.create_welcome_panel()

    def create_welcome_panel(self):
        """Create initial welcome screen"""
        self.welcome_frame = Frame(self.root, bg="#f8f9fa")
        self.welcome_frame.pack(fill=tk.BOTH, expand=True)
        
        # Logo section
        logo_container = Frame(self.welcome_frame, bg="#f8f9fa")
        logo_container.pack(pady=(50, 20))
        
        try:
            img = Image.open("assets/picture.png")
            img = img.resize((180, 180), Image.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(img)
            logo = Label(logo_container, image=self.logo_img, bg="#f8f9fa")
        except:
            logo = Label(logo_container, text="⚕", font=("Arial", 100), 
                       bg="#f8f9fa", fg="#d32f2f")
        logo.pack()
    
        # Title
        title_frame = Frame(self.welcome_frame, bg="#f8f9fa")
        title_frame.pack(pady=(0, 10))
        
        Label(title_frame, 
             text="Welcome to", 
             font=("Segoe UI", 16), 
             bg="#f8f9fa", fg="#666666").pack()
             
        Label(title_frame, 
             text="CuraBot AI", 
             font=("Segoe UI", 28, "bold"), 
             bg="#f8f9fa", fg="#000000").pack()
        
        Label(self.welcome_frame, 
             text="Your 24/7 AI Medical Assistant", 
             font=("Segoe UI", 14), 
             bg="#f8f9fa", fg="#7f8c8d").pack(pady=10)
        
        # Features
        features_container = Frame(self.welcome_frame, bg="#f8f9fa")
        features_container.pack(pady=20)
        
        features = [
            "✓ Symptom analysis",
            "✓ Medication information",
            "✓ Health tips",
            "✓ Appointment guidance"
        ]
        
        for feature in features:
            feature_frame = Frame(features_container, bg="#f8f9fa")
            feature_frame.pack(pady=5)
            Label(feature_frame, 
                 text=feature, 
                 font=("Segoe UI", 12), 
                 bg="#f8f9fa", fg="#444444").pack()
        
        # Continue button
        button_frame = Frame(self.welcome_frame, bg="#f8f9fa")
        button_frame.pack(pady=40)
        
        Button(button_frame, 
              text="Continue to Chat", 
              command=self.initialize_chat_interface,
              bg="#d32f2f", fg="white", 
              font=("Segoe UI", 12, "bold"),
              padx=30, pady=12, bd=0, cursor="hand2",
              activebackground="#b71c1c").pack()
        
        # Disclaimer
        disclaimer_frame = Frame(self.welcome_frame, bg="#f8f9fa")
        disclaimer_frame.pack(side=tk.BOTTOM, pady=20)
        
        Label(disclaimer_frame, 
             text="Note: This is not a substitute for professional medical advice", 
             font=("Segoe UI", 9), 
             bg="#f8f9fa", fg="#e53935").pack()

    def initialize_chat_interface(self):
        """Initialize the main chat interface"""
        self.welcome_frame.destroy()
        
        self.model = self.initialize_gemini()
        self.bg_color = "#f8f9fa"
        self.sidebar_color = "#ffebee"  # Rouge clair
        self.chat_bg = "#ffffff"
        self.user_bg = "#f5f5f5"
        self.ai_bg = "#ffffff"
        self.accent_color = "#000000"  # Noir au lieu de bleu
        self.button_hover = "#424242"
        self.border_color = "#e0e0e0"
        
        self.title_font = ("Segoe UI", 18, "bold")
        self.chat_font = ("Segoe UI", 11)
        self.button_font = ("Segoe UI", 10, "bold")
        
        self.setup_ui()
        self.chat_history = []
        self.typing = False
        self.current_response = ""
        self.stop_typing = False
        if self.model:
            self.type_message("ai", "Hello! I'm Dr. CuraBot. How can I assist you with your medical concerns today?")
        else:
            self.add_message("ai", "I'm currently in offline mode. For urgent medical advice, please contact your healthcare provider directly.", "error")

    def initialize_gemini(self):
        """Initialize Gemini API"""
        try:
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                messagebox.showwarning("API Key Missing", "Please set GEMINI_API_KEY in .env file")
                return None
            
            genai.configure(api_key=api_key)
            
            generation_config = {
                "temperature": 0.7,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 2048,
            }
            
            return genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                generation_config=generation_config,
            )
        except Exception as e:
            messagebox.showerror("API Error", f"Failed to initialize Gemini: {str(e)}")
            return None

    def setup_ui(self):
        """Setup main chat interface"""
        main_frame = Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Left sidebar with light red color
        left_sidebar = Frame(main_frame, bg=self.sidebar_color, width=220)
        left_sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        left_sidebar.pack_propagate(False)
        
        # Logo in sidebar
        logo_frame = Frame(left_sidebar, bg=self.sidebar_color, height=150)
        logo_frame.pack(fill=tk.X, pady=(10, 20))
        logo_frame.pack_propagate(False)
        
        try:
            img = Image.open("assets/picture.png")
            img = img.resize((100, 100), Image.LANCZOS)
            self.sidebar_logo_img = ImageTk.PhotoImage(img)
            logo = Label(logo_frame, image=self.sidebar_logo_img, bg=self.sidebar_color)
        except:
            logo = Label(logo_frame, text="⚕", font=("Arial", 30), 
                       bg=self.sidebar_color, fg="#d32f2f")
        logo.pack(expand=True)
        
        # Menu items in sidebar
        menu_frame = Frame(left_sidebar, bg=self.sidebar_color)
        menu_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        menu_items = [
            ("🆕 New Consultation", self.new_chat),
            ("📚 Health Resources", self.show_health_tips),
            ("💊 Medication Guide", self.show_medication_info),
            ("📅 Book Appointment", self.show_appointments)
        ]
        
        for item, command in menu_items:
            btn_frame = Frame(menu_frame, bg=self.sidebar_color, height=40)
            btn_frame.pack(fill=tk.X, pady=2)
            btn_frame.pack_propagate(False)
            
            btn = Button(btn_frame, text=item, anchor="w",
                      font=("Segoe UI", 10), bg=self.sidebar_color, fg="#333333",
                      bd=0, activebackground="#f5f5f5", activeforeground="#000000",
                      padx=15, pady=5, command=command,
                      relief=tk.FLAT, cursor="hand2")
            btn.pack(fill=tk.BOTH, expand=True)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#f5f5f5"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.sidebar_color))
        
        # Chat area
        chat_frame = Frame(main_frame, bg=self.bg_color)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Header with status
        header = Frame(chat_frame, bg=self.bg_color, height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_content = Frame(header, bg=self.bg_color)
        header_content.pack(fill=tk.BOTH, padx=20, pady=15)
        
        Label(header_content, text="CuraBot AI", font=self.title_font, 
             bg=self.bg_color, fg="#000000").pack(side=tk.LEFT)
        
        status_frame = Frame(header_content, bg=self.bg_color)
        status_frame.pack(side=tk.RIGHT)
        
        status_color = "#2ecc71" if self.model else "#e74c3c"
        status_text = "Online" if self.model else "Offline"
        
        Label(status_frame, text="●", font=("Segoe UI", 12), 
             bg=self.bg_color, fg=status_color).pack(side=tk.LEFT, padx=(0, 5))
        Label(status_frame, text=status_text, font=("Segoe UI", 10), 
             bg=self.bg_color, fg="#666666").pack(side=tk.LEFT)
        
        # Chat display area
        chat_display_frame = Frame(chat_frame, bg=self.border_color)
        chat_display_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_display_frame, wrap=tk.WORD, font=self.chat_font,
            bg=self.chat_bg, padx=20, pady=15,
            height=20, width=60, bd=0, highlightthickness=1,
            highlightbackground=self.border_color, relief=tk.FLAT, state=tk.DISABLED
        )
        self.chat_display.tag_config("user", background=self.user_bg, 
                                   foreground="#000000",
                                   lmargin1=15, lmargin2=15, rmargin=15,
                                   spacing3=5, borderwidth=1, relief=tk.FLAT)
        self.chat_display.tag_config("ai", background=self.ai_bg, 
                                   foreground="#000000",
                                   lmargin1=15, lmargin2=15, rmargin=15,
                                   spacing3=5)
        self.chat_display.tag_config("typing", foreground="#7f8c8d", 
                                   font=("Segoe UI", 10, "italic"))
        self.chat_display.tag_config("sender", font=("Segoe UI", 9, "bold"),
                                   spacing1=5, foreground="#666666")
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # Input area
        input_frame = Frame(chat_frame, bg=self.bg_color, height=100)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        input_frame.pack_propagate(False)
        
        input_container = Frame(input_frame, bg="white", highlightthickness=1,
                              highlightbackground=self.border_color)
        input_container.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        self.user_input = tk.Text(
            input_container, height=3, font=self.chat_font,
            wrap=tk.WORD, bg="white", bd=0, 
            padx=15, pady=12
        )
        self.user_input.pack(fill=tk.BOTH, expand=True, side=tk.LEFT, padx=0, pady=0)
        self.user_input.bind("<Return>", self.on_enter_pressed)
        
        # Send button
        button_container = Frame(input_container, bg="white", width=80)
        button_container.pack(side=tk.RIGHT, fill=tk.Y)
        button_container.pack_propagate(False)
        
        self.send_btn = Button(
            button_container, text="SEND", command=self.send_message,
            bg=self.accent_color, fg="white", relief=tk.FLAT,
            font=self.button_font, 
            activebackground=self.button_hover, activeforeground="white",
            bd=0, cursor="hand2"
        )
        self.send_btn.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.send_btn.bind("<Enter>", lambda e: self.send_btn.config(bg=self.button_hover))
        self.send_btn.bind("<Leave>", lambda e: self.send_btn.config(bg=self.accent_color))

    def type_message(self, sender, text):
        """Typewriter effect for messages"""
        self.stop_typing = False
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"{'You' if sender == 'user' else 'Dr. CuraBot'}: ", "sender")
        
        typing_pos = self.chat_display.index(tk.END)
        self.chat_display.mark_set("typing_pos", typing_pos)
        
        def type_next_char(i=0):
            if i < len(text) and not self.stop_typing:
                char = text[i]
                self.chat_display.insert("typing_pos", char, "ai")
                self.chat_display.see(tk.END)
                delay = 0.03 if char in ".,!?;:" else 0.02
                self.root.after(int(delay * 1000), type_next_char, i+1)
            else:
                self.chat_display.insert(tk.END, "\n\n", "ai")
                self.chat_display.config(state=tk.DISABLED)
        
        type_next_char()

    def add_message(self, sender, text, tag=None):
        """Add instant message"""
        self.chat_display.config(state=tk.NORMAL)
        if not tag:
            tag = sender
        
        self.chat_display.insert(tk.END, f"{'You' if sender == 'user' else 'Dr. CuraBot'}: ", "sender")
        self.chat_display.insert(tk.END, f"{text}\n\n", tag)
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)

    def show_typing(self):
        """Show typing indicator"""
        if not self.typing:
            self.typing = True
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.insert(tk.END, "Dr. CuraBot is typing...\n", "typing")
            self.chat_display.config(state=tk.DISABLED)
            self.chat_display.see(tk.END)

    def remove_typing(self):
        """Remove typing indicator"""
        if self.typing:
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete("end-2l linestart", "end-1c")
            self.chat_display.config(state=tk.DISABLED)
            self.typing = False

    def on_enter_pressed(self, event):
        """Handle Enter key press"""
        if not event.state & 0x1:
            self.send_message()
            return "break"
        return None

    def send_message(self):
        """Send user message"""
        text = self.user_input.get("1.0", tk.END).strip()
        if not text:
            return
        
        self.stop_typing = True
        self.add_message("user", text)
        self.user_input.delete("1.0", tk.END)
        
        self.show_typing()
        threading.Thread(target=self.process_response, args=(text,)).start()

    def process_response(self, text):
        """Process user input"""
        try:
            response = self.model.generate_content([
                "input: who are you",
                "output: I am Dr. CuraBot, your virtual medical assistant",
                "input: What all can you do?",
                "output: I can provide general health information, but for specific medical advice please consult your doctor", 
                f"input: {text}",
                "output: ",
            ])
            response_text = response.text
        except Exception as e:
            response_text = self.get_fallback_response(text)
        
        self.root.after(0, self.remove_typing)
        self.root.after(100, lambda: self.type_message("ai", response_text))

    def get_fallback_response(self, text):
        """Fallback responses"""
        text = text.lower()
        if any(word in text for word in ["hello", "hi", "hey"]):
            return "Hello! For medical emergencies, please call your local emergency number."
        elif any(word in text for word in ["medicine", "medication", "pill"]):
            return "Consult your healthcare provider for medication advice."
        elif "appointment" in text:
            return "Contact your clinic directly or use the hospital's online portal."
        elif "pain" in text or "hurt" in text:
            return "For persistent pain, consult a healthcare professional immediately."
        else:
            return "I recommend consulting your doctor for accurate medical advice."

    def new_chat(self):
        """Start new consultation"""
        self.stop_typing = True
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete("1.0", tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.type_message("ai", "Hello! I'm Dr. CuraBot. How can I assist you today?")

    def show_health_tips(self):
        """Show health tips"""
        tips = """🔬 Health Tips:
1. Stay hydrated - drink at least 8 glasses of water daily
2. Exercise regularly - aim for 30 minutes most days
3. Get 7-9 hours of quality sleep each night
4. Eat a balanced diet rich in fruits and vegetables
5. Manage stress through meditation or mindfulness"""
        self.type_message("ai", tips)

    def show_medication_info(self):
        """Show medication info"""
        info = """💊 Medication Safety:
• Always take medications as prescribed by your doctor
• Be aware of potential side effects and interactions
• Store medications properly in a cool, dry place
• Never share prescription medications with others
• Keep an updated list of all medications you're taking"""
        self.type_message("ai", info)

    def show_appointments(self):
        """Show appointment info"""
        info = """📅 Book Appointments:
1. Contact your healthcare provider's office directly
2. Use your hospital's online patient portal if available
3. Call during regular business hours for fastest response
4. Have your insurance information ready when scheduling
5. Consider telehealth options for certain consultations"""
        self.type_message("ai", info)

if __name__ == "__main__":
    root = tk.Tk()
    app = HealthcareChatbot(root)
    root.mainloop()