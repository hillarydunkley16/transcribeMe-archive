import sqlite3 
from extensions import db
conn = sqlite3.connect(":memory:")

conn.execute("CREATE VIRTUAL TABLE letters USING fts5(filename, sender, recipient, tags, transcription)")

letters = [
    ("letter1.pdf", "Ada Lovelace", "Charles Babbage", "science family",
     "Dear Charles, the garden is lovely this spring. The roses are blooming and the garden gate needs paint."),
    ("garden_notes.pdf", "Charles Babbage", "Ada Lovelace", "family",
     "My dear Ada, I have been thinking about your engine. Garden, garden, garden: nothing clears my head like it."),
    ("war_letter.png", "Tom Hale", "Mary Hale", "war",
     "Dearest Mary, we marched all day. The rain has not stopped and I miss home. Kiss the children for me."),
    ("recipe_card.jpg", "Grandma Ruth", "Joe", "family recipes",
     "Joe, here is the soup recipe: onions, garlic and a little thyme. Simmer for an hour."),
    ("quotes.pdf", "Anne O'Brien", "Sam", "",
     'She said "never again" and left. It\'s been a year; I still can\'t forget it - or forgive.'),
    ("html.pdf", "Pat", "Lee", "test",
     "Check this: <script>alert('hi')</script> and <b>bold</b> text, plus Q&A about 50% off."),
    ("blank.pdf", "", "", "", ""),
    ("long.pdf", "Mary Hale", "Tom Hale", "war family",
     "Tom, the garden did well this year. I sold the beans at market and saved the money. "
     "The children ask about you every day. When you come home we will plant roses by the gate."),
]

conn.executemany("INSERT INTO letters VALUES (?, ?, ?, ?, ?)", letters)

# ada_letters = conn.execute("SELECT * FROM letters WHERE letters MATCH 'garden';")


# print(ada_letters)

# print("MATCH GARDEN ROSES: ", conn.execute("SELECT * FROM letters WHERE letters MATCH 'garden roses'").fetchall())

# print("MATCH FAMILY: " , conn.execute("SELECT * FROM letters WHERE letters MATCH 'family'").fetchall())

# print( "MATCH HALE: ", conn.execute("SELECT * FROM letters WHERE letters MATCH 'Hale'").fetchall())

# print(conn.execute("SELECT * FROM letters WHERE letters MATCH 'garden' ORDER BY bm25(letters)").fetchall())
# print(conn.execute("SELECT * FROM letters WHERE letters MATCH 'gar*'").fetchall())

# print(conn.execute("SELECT * FROM letters WHERE letters MATCH 'Hal*'").fetchall())
query = "SELECT filename, snippet(letters, -1, '<b>', '</b>', '...', 50) FROM letters WHERE letters MATCH 'garden AND roses'"
print(conn.execute(query).fetchall())
