import customtkinter as ctk
from tkinter import filedialog, messagebox
import pandas as pd
import hashlib
from faker import Faker
import os
import sys
import threading
from PIL import Image


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class GDPRAnonymizerFinal(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Dataset Anonymizer")
        self.geometry("1150x800")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("green")

        
        try:
            self.iconbitmap(resource_path("logo.ico"))
        except:
            pass 

        self.df = None
        self.file_path = ""
        self.current_locale = 'en_US'
        self.fake = Faker(self.current_locale)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        
        try:
            img_path = resource_path("logo.png")
            self.logo_img = ctk.CTkImage(light_image=Image.open(img_path),
                                         dark_image=Image.open(img_path),
                                         size=(150, 150))
            self.logo_label = ctk.CTkLabel(self.sidebar, text="", image=self.logo_img)
            self.logo_label.pack(pady=(30, 20))
        except:
            
            self.logo_label = ctk.CTkLabel(self.sidebar, text="🛡️ GDPR\nScrubber", font=ctk.CTkFont(size=24, weight="bold"))
            self.logo_label.pack(pady=30)

        self.lbl_lang = ctk.CTkLabel(self.sidebar, text="1. Select Region:", font=("Arial", 12, "bold"))
        self.lbl_lang.pack(pady=(10, 5), padx=20, anchor="w")

        self.locales_map = {
            "English (US)": "en_US",
            "English (UK)": "en_GB",
            "Italian (Italy)": "it_IT",
            "French (France)": "fr_FR",
            "German (Germany)": "de_DE",
            "Spanish (Spain)": "es_ES"
        }
        
        self.combo_locale = ctk.CTkComboBox(self.sidebar, values=list(self.locales_map.keys()), command=self.change_locale)
        self.combo_locale.set("English (US)")
        self.combo_locale.pack(pady=5, padx=20)

        self.lbl_step2 = ctk.CTkLabel(self.sidebar, text="2. Load Data:", font=("Arial", 12, "bold"))
        self.lbl_step2.pack(pady=(20, 5), padx=20, anchor="w")

        self.btn_load = ctk.CTkButton(self.sidebar, text="📂 Open CSV/Excel", command=self.load_file)
        self.btn_load.pack(pady=5, padx=20)

        self.lbl_info = ctk.CTkLabel(self.sidebar, text="No file loaded", text_color="gray", wraplength=200)
        self.lbl_info.pack(pady=10)

        self.btn_preview = ctk.CTkButton(self.sidebar, text="👁️ Preview (First 5 Rows)", command=self.show_preview, 
                                         state="disabled", fg_color="#3498db", hover_color="#2980b9")
        self.btn_preview.pack(pady=(20, 10), padx=20)

        self.btn_process = ctk.CTkButton(self.sidebar, text="🚀 Anonymize & Save", command=self.start_processing, 
                                         state="disabled", fg_color="#e67e22", hover_color="#d35400", height=40)
        self.btn_process.pack(pady=10, padx=20)

        self.main_frame = ctk.CTkScrollableFrame(self, label_text="Smart Column Mapping")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        self.column_widgets = [] 

    def change_locale(self, choice):
        code = self.locales_map[choice]
        self.current_locale = code
        self.fake = Faker(code)

    def load_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Data Files", "*.csv *.xlsx")])
        if not file_path:
            return

        self.file_path = file_path
        self.lbl_info.configure(text=f"File: {os.path.basename(file_path)}")
        
        try:
            if file_path.endswith('.csv'):
                self.df = pd.read_csv(file_path)
            else:
                self.df = pd.read_excel(file_path)
            
            self.build_column_mapping()
            self.btn_process.configure(state="normal")
            self.btn_preview.configure(state="normal")
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not read file:\n{e}")

    def get_smart_options(self, col_name):
        col = col_name.lower()
        base_options = ["Keep (No Change)", "Redact (*****)", "Hash (SHA-256)", "Drop Column"]

        if any(x in col for x in ['nome', 'first', 'prenom']) and not any(x in col for x in ['cog', 'sur', 'last', 'full']):
             return ["Generate: Fake First Name"] + base_options
        elif any(x in col for x in ['cognome', 'last', 'sur', 'family']):
             return ["Generate: Fake Last Name"] + base_options
        elif any(x in col for x in ['name', 'full', 'user', 'client', 'persona', 'soggetto']):
            return ["Generate: Fake Full Name", "Generate: Fake First Name", "Generate: Fake Last Name"] + base_options
        elif any(x in col for x in ['mail']):
            return ["Mask Email (j***@dom.com)", "Generate: Fake Email"] + base_options
        elif any(x in col for x in ['address', 'city', 'indirizzo', 'citta', 'via', 'street', 'zip']):
            return ["Generate: Fake Address"] + base_options
        elif any(x in col for x in ['phone', 'tel', 'cell', 'mobile']):
            return ["Generate: Fake Phone"] + base_options
        elif any(x in col for x in ['iban', 'bank', 'conto', 'card', 'credit']):
            return ["Generate: Fake IBAN", "Generate: Fake Credit Card"] + base_options
        elif any(x in col for x in ['company', 'azienda', 'ditta', 'school', 'university', 'scuola', 'istituto', 'org', 'ruolo', 'role', 'job']):
            return ["Generate: Fake Company/Institution", "Generate: Fake Job"] + base_options
        else:
            return [
                "Generate: Fake Word",
                "Generate: Fake Sentence",
                "Generate: Fake Full Name",
                "Generate: Random Number"
            ] + base_options

    def build_column_mapping(self):
        for widget in self.column_widgets:
            widget.destroy()
        self.column_widgets.clear()

        columns = self.df.columns.tolist()
        
        ctk.CTkLabel(self.main_frame, text="Column Name", font=("Arial", 14, "bold")).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        ctk.CTkLabel(self.main_frame, text="Smart Action Selector", font=("Arial", 14, "bold")).grid(row=0, column=1, padx=10, pady=10, sticky="w")
        ctk.CTkLabel(self.main_frame, text="Sample Data", font=("Arial", 12, "bold"), text_color="gray").grid(row=0, column=2, padx=10, pady=10, sticky="w")

        for i, col in enumerate(columns):
            lbl = ctk.CTkLabel(self.main_frame, text=col, font=("Arial", 13))
            lbl.grid(row=i+1, column=0, padx=10, pady=5, sticky="w")

            allowed_options = self.get_smart_options(col)
            default_act = "Keep (No Change)"
            for opt in allowed_options:
                if "Generate" in opt or "Mask" in opt:
                    default_act = opt
                    break

            action_var = ctk.StringVar(value=default_act)
            combo = ctk.CTkComboBox(self.main_frame, variable=action_var, values=allowed_options, width=250)
            combo.grid(row=i+1, column=1, padx=10, pady=5)
            
            sample_val = str(self.df.iloc[0][col])
            if len(sample_val) > 25: sample_val = sample_val[:25] + "..."
            lbl_sample = ctk.CTkLabel(self.main_frame, text=sample_val, text_color="gray")
            lbl_sample.grid(row=i+1, column=2, padx=10, pady=5, sticky="w")

            self.column_widgets.append((col, combo))

    def apply_anonymization(self, df_target):
        total_rows = len(df_target)
        for col_name, combo_box in self.column_widgets:
            action = combo_box.get()
            
            if action == "Keep (No Change)":
                continue
            elif action == "Drop Column":
                if col_name in df_target.columns:
                    df_target.drop(columns=[col_name], inplace=True)
                continue

            if action == "Redact (*****)":
                df_target[col_name] = "*****"
            
            elif action == "Hash (SHA-256)":
                df_target[col_name] = df_target[col_name].astype(str).apply(
                    lambda x: hashlib.sha256(x.encode()).hexdigest()
                )

            elif action == "Mask Email (j***@dom.com)":
                def mask_email(email):
                    if not isinstance(email, str) or "@" not in email: return str(email)
                    try:
                        user, domain = email.split('@')
                        if len(user) > 1: return f"{user[0]}***@{domain}"
                        return f"***@{domain}"
                    except: return email
                df_target[col_name] = df_target[col_name].apply(mask_email)

            elif action == "Generate: Fake Full Name":
                df_target[col_name] = [self.fake.name() for _ in range(total_rows)]
            elif action == "Generate: Fake First Name":
                df_target[col_name] = [self.fake.first_name() for _ in range(total_rows)]
            elif action == "Generate: Fake Last Name":
                df_target[col_name] = [self.fake.last_name() for _ in range(total_rows)]
            elif action == "Generate: Fake Email":
                df_target[col_name] = [self.fake.email() for _ in range(total_rows)]
            elif action == "Generate: Fake Address":
                df_target[col_name] = [self.fake.address().replace('\n', ', ') for _ in range(total_rows)]
            elif action == "Generate: Fake Phone":
                df_target[col_name] = [self.fake.phone_number() for _ in range(total_rows)]
            elif action == "Generate: Fake IBAN":
                df_target[col_name] = [self.fake.iban() for _ in range(total_rows)]
            elif action == "Generate: Fake Credit Card":
                df_target[col_name] = [self.fake.credit_card_number() for _ in range(total_rows)]
            elif action == "Generate: Fake Company/Institution":
                df_target[col_name] = [self.fake.company() for _ in range(total_rows)]
            elif action == "Generate: Fake Job":
                df_target[col_name] = [self.fake.job() for _ in range(total_rows)]
            elif action == "Generate: Fake Word":
                df_target[col_name] = [self.fake.word() for _ in range(total_rows)]
            elif action == "Generate: Fake Sentence":
                df_target[col_name] = [self.fake.sentence() for _ in range(total_rows)]
            elif action == "Generate: Random Number":
                def randomize_keep_len(val):
                    s_val = str(val)
                    if not s_val.isdigit(): return s_val
                    length = len(s_val)
                    return self.fake.random_number(digits=length, fix_len=True)
                df_target[col_name] = df_target[col_name].apply(randomize_keep_len)
        return df_target

    def show_preview(self):
        if self.df is None: return
        
        preview_df = self.df.head(5).copy()
        try:
            preview_df = self.apply_anonymization(preview_df)
            
            top = ctk.CTkToplevel(self)
            top.title("Data Preview (First 5 Rows)")
            top.geometry("1000x400")
            top.attributes("-topmost", True)

            frame = ctk.CTkScrollableFrame(top)
            frame.pack(fill="both", expand=True, padx=10, pady=10)

            cols = preview_df.columns.tolist()
            for c_idx, col in enumerate(cols):
                ctk.CTkLabel(frame, text=col, font=("Arial", 12, "bold"), text_color="#3498db").grid(row=0, column=c_idx, padx=10, pady=5)

            for r_idx, row in preview_df.iterrows():
                for c_idx, col in enumerate(cols):
                    val = str(row[col])
                    if len(val) > 30: val = val[:30] + "..."
                    ctk.CTkLabel(frame, text=val, font=("Arial", 11)).grid(row=r_idx+1, column=c_idx, padx=10, pady=5)
        
        except Exception as e:
            messagebox.showerror("Preview Error", str(e))

    def start_processing(self):
        self.btn_process.configure(state="disabled", text="Processing...")
        threading.Thread(target=self.process_data).start()

    def process_data(self):
        try:
            df_clean = self.df.copy()
            df_clean = self.apply_anonymization(df_clean)

            save_path = filedialog.asksaveasfilename(defaultextension=".csv", 
                                                     filetypes=[("CSV", "*.csv"), ("Excel", "*.xlsx")])
            if save_path:
                if save_path.endswith('.csv'):
                    df_clean.to_csv(save_path, index=False)
                else:
                    df_clean.to_excel(save_path, index=False)
                
                messagebox.showinfo("Success", f"Dataset anonymized!\nSaved to: {save_path}")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
        
        finally:
            self.btn_process.configure(state="normal", text="🚀 Anonymize & Save")

if __name__ == "__main__":
    app = GDPRAnonymizerFinal()
    app.mainloop()