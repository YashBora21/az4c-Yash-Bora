"""Heading-aware handbook chunks and SQLite BM25 retrieval."""
import re
import sqlite3

STOP = set('a an the is are do does i my we our you your how what which can get for of to in on and with from many much per when it me have company'.split())


def sections(text):
    current = re.split(r'^## Appendix A\b', text, maxsplit=1, flags=re.M)[0]
    matches = list(re.finditer(r'^### (\d+\.\d+[^\n]*)$', current, re.M))
    return [{'section': match[1].strip(),
             'text': current[match.end():matches[i+1].start() if i+1<len(matches) else len(current)].strip()}
            for i,match in enumerate(matches)]


def terms(text):
    return [t for t in re.findall(r'[a-z0-9]+',text.lower()) if t not in STOP]


def retrieve(question, chunks, limit=12):
    words = terms(question)
    if not words or not chunks:
        return []
    query = ' OR '.join('"'+word+'"' for word in dict.fromkeys(words))
    db = sqlite3.connect(':memory:')
    try:
        db.execute("CREATE VIRTUAL TABLE handbook USING fts5(section, body, tokenize='porter unicode61')")
        db.executemany('INSERT INTO handbook(section,body) VALUES (?,?)',
                       [(c['section'],c['text']) for c in chunks])
        rows = db.execute('SELECT rowid FROM handbook WHERE handbook MATCH ? ORDER BY bm25(handbook, 3.0, 1.0) LIMIT ?',
                          (query,limit)).fetchall()
        return [chunks[row[0]-1] for row in rows]
    finally:
        db.close()
