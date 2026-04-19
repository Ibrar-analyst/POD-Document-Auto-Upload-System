# 🤖 POD Document Auto-Upload System
### Python Automation | OCR | Selenium | Real-World Project

> ⭐ If this helped you, please star this repo!

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Selenium](https://img.shields.io/badge/Selenium-4.0+-43B02A?logo=selenium&logoColor=white)](https://selenium.dev)
[![EasyOCR](https://img.shields.io/badge/EasyOCR-1.7+-FF6B6B)](https://github.com/JaidedAI/EasyOCR)
[![SQLite](https://img.shields.io/badge/SQLite-3.0+-003B57?logo=sqlite&logoColor=white)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 What This Does

```
📷 Scan Receipt Images
         ↓
🔍 Extract Tracking Numbers (OCR)
         ↓  
🗄️ Store in Database
         ↓
🤖 Auto Upload to Web Portal
         ↓
📊 Track Every Status
         ↓
✅ 4 Hours → 10 Minutes
```

---

## 🔥 Real Impact

| Before | After |
|--------|-------|
| ❌ 4 hours daily | ✅ 10 minutes |
| ❌ Manual clicking | ✅ Fully automated |
| ❌ Human errors | ✅ Zero errors |
| ❌ No tracking | ✅ Full database log |
| 838 documents | 838 documents |

---

## ✨ Features

```
🔍 Multi-Pass OCR    → 4 image versions, maximum accuracy
🤖 Selenium Bot      → Full browser automation
🗄️ SQLite Database   → Every CN tracked with status
🔄 Auto Retry        → Failed uploads retried automatically  
✏️ Manual Override   → Add missed entries by hand
📊 Live Progress     → Real-time terminal dashboard
⚡ Batch Processing  → Multiple images at once
🛡️ Error Recovery    → Never loses progress
```

---

## 🛠️ Tech Stack

```python
tech_stack = {
    "Language"   : "Python 3.10+",
    "OCR Engine" : "EasyOCR",
    "Browser Bot": "Selenium WebDriver",
    "Database"   : "SQLite3",
    "Image Proc" : "Pillow (PIL)",
    "Pattern"    : "Regex (re)"
}
```

---

## 🚀 Quick Start

### 1. Clone
```bash
git clone https://github.com/yourusername/pod-auto-upload
cd pod-auto-upload
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Settings
```python
# In nccs_upload.py
IMAGE_FOLDER = r"path/to/your/images"
USERNAME = "your_username"
PASSWORD = "your_password"
```

### 4. Run
```bash
python nccs_upload.py
```

---

## 📊 Live Output Demo

```
============================================================
🚀 NCCS POD AUTO - ACCURATE OCR VERSION
============================================================

📷 STEP 1: SCANNING IMAGES (MULTI-PASS OCR)
------------------------------------------------------------
[1/48] 🔍 1 (14).jpeg
   ✅ Found: 20 CN numbers
      ✓ 101017854
      ✓ 101032785
      ✓ 101024347
      ... 17 more

🚀 STEP 2: UPLOADING TO WEBSITE
------------------------------------------------------------
📊 Pending: 48 Images | 838 CNs

📷 1 (14).jpeg (20 CNs)
   [1/838] 101017854 ✅
   [2/838] 101032785 ✅
   [3/838] 101024347 ✅
   └─ ✅19 ⚠️1 ❌0

🎉 ALL UPLOADS SUCCESSFUL!
```

---

## 🧠 How OCR Works

```python
# Multi-pass = Maximum Accuracy
passes = [
    "Original Image",        # Base scan
    "High Contrast (+50%)",  # Faded text
    "Sharpened",             # Blurry images  
    "Grayscale + Contrast"   # Color interference
]

# All results combined → Zero missed CNs
```

---

## 📂 Project Structure

```
📁 pod-auto-upload/
│
├── 📄 nccs_upload.py      # Main automation script
├── 📄 requirements.txt    # Dependencies
├── 📄 README.md          # This file
├── 📄 .gitignore         # Ignore sensitive files
│
├── 📁 pod/               # Your receipt images
│   ├── 🖼️ receipt1.jpeg
│   ├── 🖼️ receipt2.jpeg
│   └── 🗄️ cn_database.db
│
└── 📁 screenshots/       # Demo screenshots
    └── 🖼️ demo.png
```

---

## 📋 Requirements

```txt
selenium>=4.0.0
easyocr>=1.7.0
Pillow>=9.0.0
```

---

## 🗄️ Database Schema

```sql
CREATE TABLE cn_data (
    id          INTEGER PRIMARY KEY,
    image_path  TEXT NOT NULL,
    image_name  TEXT NOT NULL,
    cn_number   TEXT NOT NULL,
    status      TEXT DEFAULT 'pending',
    created_at  TIMESTAMP,
    uploaded_at TIMESTAMP,
    UNIQUE(image_path, cn_number)
)

-- Status values:
-- ⏳ pending  → Not yet uploaded
-- ✅ uploaded → Successfully done
-- ⚠️ exists  → Already on server
-- ❌ failed  → Upload failed
```

---

## 💡 Key Learnings

```
1. Production code needs error recovery
2. OCR accuracy needs multiple passes
3. Database > in-memory for tracking
4. Stability > Speed in automation
5. Real projects > Tutorial projects
```

---

## 🤝 Contributing

```bash
# Found a bug? Have a feature idea?
1. Fork this repo
2. Create feature branch
3. Submit a pull request
```

---

## 📜 License
MIT License - Free to use and modify

---

## 👨‍💻 About the Developer

Built by **[ibrar]**
- 🔗 LinkedIn: [ www.linkedin.com/in/ibrar-akram-10bb3735b]
- 🐙 GitHub: [[your link](https://github.com/Ibrar-analyst)]
- 📧 Email: [ibrarakramworks3@gmail.com]

<div align="center">

### ⭐ Star this repo if it helped you!
### 🔗 Share with developers who love automation!

**Real Problems → Real Solutions → Real Impact**

</div>
