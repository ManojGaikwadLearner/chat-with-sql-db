import sqlite3

## Connect to SQLite database
connection = sqlite3.connect('student.db')

## Create cursor object to execute SQL queries
cursor = connection.cursor()

## Create table
table_info = """
    CREATE TABLE IF NOT EXISTS STUDENT (
        NAME VARCHAR(25),
        CLASS VARCHAR(25),
        SECTION VARCHAR(25),
        MARKS INT
    )
"""

cursor.execute(table_info)

## Insert values into table
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Adam', 'Data Science', 'A', 88)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Brandon', 'Data Science', 'B', 90)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Cathy', 'Data Science', 'A', 75)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Denver', 'DevOps', 'A', 80)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Emily', 'DevOps', 'A', 93)")

## Display all records
print('All records')
for row in cursor.execute("SELECT * FROM STUDENT"):
    print(row) 

## Commit the changes
connection.commit()

## Close the connection
connection.close()