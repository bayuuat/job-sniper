import sqlite3
import re
from collections import Counter
import pandas as pd

DB_PATH = "/home/bayuuat/.hermes/job_tracker.db"

# Skill inti yang sudah kamu kuasai (berdasarkan profil: Laravel, Node, React, Swift, Python)
KNOWN_SKILLS = {
    'laravel', 'node.js', 'nodejs', 'react', 'swift', 'python', 
    'javascript', 'php', 'html', 'css', 'sql', 'mysql', 'git',
    'c', 'c++'
}

# Kamus teknologi industri (Backend, Mobile, DevOps, DB)
TECH_KEYWORDS = [
    # Backend & Languages
    'golang', 'go', 'java', 'spring', 'ruby', 'c#', '.net', 'rust', 'django', 'fastapi', 'graphql', 'grpc', 'typescript',
    # Frontend (biar tahu konteks Fullstack)
    'vue', 'angular', 'next.js', 'nextjs', 'tailwind',
    # Mobile
    'kotlin', 'flutter', 'react native', 'objective-c', 'dart',
    # DevOps / Cloud
    'aws', 'docker', 'kubernetes', 'k8s', 'terraform', 'ci/cd', 'jenkins', 'gcp', 'azure', 'linux', 'bash', 'powershell',
    # Databases & Message Brokers
    'postgresql', 'mongodb', 'redis', 'elasticsearch', 'kafka', 'cassandra', 'rabbitmq', 'nosql', 'dynamodb'
]

def analyze():
    print("Menganalisa deskripsi dari job_tracker.db...")
    conn = sqlite3.connect(DB_PATH)
    # Kita hanya ambil job yang ada deskripsinya (LinkedIn)
    df = pd.read_sql_query("SELECT description FROM jobs WHERE description != '' AND description IS NOT NULL", conn)
    conn.close()

    if df.empty:
        print("Tidak ada data deskripsi yang bisa dianalisa.")
        return

    # Gabungkan semua teks jadi satu dan lowercase
    full_text = " ".join(df['description'].tolist()).lower()

    # Hitung kemunculan keyword
    counts = Counter()
    for tech in TECH_KEYWORDS:
        # Regex \b untuk exact word boundary (biar 'go' tidak match dengan 'good')
        # Handle special cases untuk karakter khusus seperti C#, .NET
        escaped_tech = re.escape(tech)
        if tech == 'go':
            pattern = r'\bgo\b(?!\-)' # menghindari go-to, dll
        elif tech in ['c#', '.net', 'c++']:
            pattern = r'(?<!\w)' + escaped_tech + r'(?!\w)'
        else:
            pattern = r'\b' + escaped_tech + r'\b'
            
        matches = len(re.findall(pattern, full_text))
        if matches > 0 and tech not in KNOWN_SKILLS:
            counts[tech] = matches

    # Merge alias/synonyms
    merged_counts = Counter()
    skip = set()
    
    synonyms = [
        ('golang/go', ['golang', 'go']),
        ('kubernetes', ['kubernetes', 'k8s']),
        ('node.js', ['node.js', 'nodejs']),
        ('next.js', ['next.js', 'nextjs'])
    ]

    for final_name, syn_list in synonyms:
        total = sum(counts[s] for s in syn_list if s in counts)
        if total > 0:
            merged_counts[final_name] = total
            skip.update(syn_list)

    for k, v in counts.items():
        if k not in skip:
            merged_counts[k] = v

    print("\n" + "="*40)
    print("🎯 TOP 15 MISSING / HIGH-DEMAND SKILLS")
    print("="*40)
    print("(Berdasarkan " + str(len(df)) + " lowongan LinkedIn di database)")
    print("-" * 40)
    
    top_skills = merged_counts.most_common(15)
    for i, (skill, count) in enumerate(top_skills, 1):
        print(f"{i:2d}. {skill.upper():<18} : {count} mentions")

    print("="*40)

if __name__ == "__main__":
    analyze()