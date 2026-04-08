import os
import glob

replacements = {
    "<i class='bx bx-check-circle'></i>": '✅',
    "<i class='bx bx-x-circle'></i>": '❌',
    "<i class='bx bx-error'></i>": '⚠️',
    "<i class='bx bx-time-five'></i>": '⏳',
    "<i class='bx bx-list-ul'></i>": '📋',
    "<i class='bx bx-folder'></i>": '🗂️',
    "<i class='bx bx-wrench'></i>": '🛠️',
    "<i class='bx bx-user'></i>": '👤',
    "<i class='bx bx-bot'></i>": '🤖',
    "<i class='bx bx-grid-alt'></i>": '📊',
    "<i class='bx bx-plus-circle'></i>": '➕',
    "<i class='bx bx-qr-scan'></i>": '📡',
    "<i class='bx bxs-school'></i>": '🏫',
    "<i class='bx bx-camera'></i>": '📷',
    "<i class='bx bx-scan'></i>": '🔲',
    "<i class='bx bx-info-circle'></i>": 'ℹ️',
    "<i class='bx bx-circle'></i>": '⭕',
    "<i class='bx bx-refresh'></i>": '🔄',
    "<i class='bx bx-play'></i>": '▶',
    "<i class='bx bx-stop'></i>": '⏹',
}

file_patterns = [
    'f:/project gatepass/frontend/**/*.html',
    'f:/project gatepass/frontend/assets/js/**/*.js',
    'f:/project gatepass/frontend/static/js/**/*.js'
]

files = []
for p in file_patterns:
    files.extend(glob.glob(p, recursive=True))

for file in files:
    try:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        new_content = content
        for k, v in replacements.items():
            new_content = new_content.replace(k, v)
            
        if new_content != content:
            with open(file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"Reverted {file}")
            
    except Exception as e:
        print(f"Failed {file}: {e}")
