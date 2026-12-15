from paa.database.db import Database


def make_db():
    db = Database(":memory:")
    db.execute("INSERT INTO users (id,name,email,password_hash) VALUES (1,'Sara','sara@test.com','x')")
    db.execute("INSERT INTO users (id,name,email,password_hash) VALUES (2,'Omar','omar@test.com','x')")
    return db
