#!/usr/bin/env python
"""
Fix all DateTime fields to use timezone=True for PostgreSQL compatibility
"""

import os
import re

# Models directory
models_dir = "app/models"

# Files to process
files = [
    "subscription.py",
    "report.py", 
    "task.py"
]

for filename in files:
    filepath = os.path.join(models_dir, filename)
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Replace DateTime with DateTime(timezone=True)
    # But only for Column definitions, not imports
    pattern = r'Column\(DateTime,'
    replacement = r'Column(DateTime(timezone=True),'
    
    new_content = re.sub(pattern, replacement, content)
    
    with open(filepath, 'w') as f:
        f.write(new_content)
    
    print(f"Fixed {filename}")

print("All DateTime fields have been updated to use timezone=True")