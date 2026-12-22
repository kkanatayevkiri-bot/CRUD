import os
import sqlite3
from flask import Flask, jsonify, render_template, request, redirect, url_for

PATH = os.path.join(os.path.abspath(os.path.dirname(__file__)), "tasks_db.db")

#new thing learned: try/except/finally
def createdb(path:str = PATH)->None:
    conn = sqlite3.connect(path)
    cursor = conn.cursor()
    try:
        cursor.execute(
        '''
        CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY,
        task STRING
        )
        '''
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()
createdb()

def connectdb(path:str):
    conn = sqlite3.connect(path)
    return conn

def add_task(task:str, path:str = PATH):
    task = task.strip()
    if not task:
        return

    conn = connectdb(path)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO tasks (task) VALUES (?)", (task,))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

def isInteger(num:int)->bool:
    if not num.isdigit() and not isinstance(num, int):
        return False
    return True

def isString(task:str)->bool:
    task = task.strip()
    if not task and not task.isalpha() and not isinstance(task, str):
        return False
    return True

def remove_task(task_id:int, path:str = PATH):
    if not isInteger(task_id):
        return

    int(task_id)
    conn = connectdb(path)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM tasks WHERE id=?",(task_id,))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

def update_task(id_num:str, task:str):
    if not isInteger(id_num):
        return
    if not isString(task):
        return

    int(id_num)

    conn = connectdb(PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE tasks SET task=? WHERE id=?",(task, id_num))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

def givedb(path:str = PATH)->list[tuple[int, str]]:
    conn = connectdb(path)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM tasks")
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

app = Flask(__name__)
# we have couple of methods! ['POST','GET','DELETE','PATCH']

@app.route("/")
def mainPage():
    data = givedb()
    return render_template("main.html", tasks = data)

@app.route("/addtask", methods=["POST"])
def addintodb():
    task = request.form.get("task","")
    add_task(task, PATH)
    return redirect(url_for("mainPage"))

@app.route("/removetask", methods=["POST"])
def removefromdb():
    id_num = request.form.get("remove_task")
    remove_task(id_num)
    return redirect(url_for("mainPage"))

@app.route("/changetask", methods=["POST"])
def changetaskdb():
    task = request.form.get("change_task", "")
    id_num = request.form.get("change_task_id",0)
    update_task(id_num, task)
    return redirect(url_for("mainPage"))

if __name__ == "__main__":
    app.run(debug=True, port=8000)