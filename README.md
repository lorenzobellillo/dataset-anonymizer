# 🛡️ Dataset Anonymizer

A simple and powerful desktop tool to anonymize sensitive data in Excel and CSV files.
It automatically detects personal information (Names, Emails, IBANs) and replaces it with realistic fake data to ensure GDPR compliance.


## 📥 How to Download & Run

You don't need Python installed to use this tool.

1.  Go to the **[Releases Page](https://github.com/lorenzobellillo/dataset-anonymizer/releases/tag/1.0.0)**.
2.  Download the latest `.zip` file.
3.  Extract the folder and run **`Dataset Anonymizer.exe`**.

## ✨ Key Features

* **Smart Detection:** Automatically identifies sensitive columns (Names, Emails, Phones, etc.).
* **Realistic Fake Data:** Generates consistent dummy data using the `Faker` library.
* **Multi-Language:** Supports data generation for US, UK, Italy, France, Germany, and Spain.
* **Live Preview:** See a "Before vs After" preview of your data before saving.
* **Secure:** Runs 100% offline on your computer.

## 🛠️ Tech Stack

* **Python 3.12**
* **CustomTkinter** (GUI)
* **Pandas** (Data Processing)
* **Faker** (Data Generation)

---
*Created by [Lorenzo Bellillo]*
