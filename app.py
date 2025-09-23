from flask import (
    Flask, render_template, url_for, redirect, session, request, flash
)
from todos.utils import (
    error_for_list_title, error_for_todo_title, 
    find_list_by_id, find_todo_by_id, find_todo_index_by_id
)
from uuid import uuid4
from werkzeug.exceptions import NotFound

app = Flask(__name__)
app.secret_key="secret1"

@app.before_request
def initialize_session():
    if 'lists' not in session:
        session['lists'] = []

@app.route("/")
@app.route("/lists")
def get_lists():
    return render_template("lists.html", lists=session['lists'])

@app.route("/lists/new")
def add_todo_list():
    return render_template('new_list.html')

@app.route("/lists", methods=["POST"])
def create_list():
    title = request.form["list_title"].strip()

    error = error_for_list_title(title, session['lists'])
    if error:
        flash(error, 'error')
        return render_template('new_list.html', title=title)

    session['lists'].append({
        'id': str(uuid4()),
        'title': title,
        'todos': [],
    })

    flash("The list has been created.", "success")
    session.modified = True
    return redirect(url_for('get_lists'))

@app.route('/lists/<list_id>')
def show_list(list_id):
    lst = find_list_by_id(list_id, session['lists'])
    if not lst:
        return NotFound(description="List not found")

    return render_template('list.html', lst=lst)

@app.route("/lists/<list_id>/todos", methods=["POST"])
def add_todo(list_id):
    lst = find_list_by_id(list_id, session['lists'])

    error = error_for_todo_title(str(request.form['todo']).strip())
    if error:
        flash(error, 'error')
        return render_template('list.html', lst=lst)
    
    todo = {
        'title': str(request.form['todo']).strip(),
        'id': str(uuid4()),
        'completed': False
        }

    for todo_list in session['lists']:
        if todo_list["id"] == list_id:
            todo_list["todos"].append(todo)
            lst = todo_list

    flash("Todo successfully added!", "success")
    session.modified = True
    return render_template('list.html', lst=lst)

@app.route("/lists/<list_id>/todos/<todo_id>/toggle", methods=["POST"])
def toggle_todo_completed(list_id, todo_id):
    lst = find_list_by_id(list_id, session['lists'])
    todo = find_todo_by_id(todo_id, lst['todos'])

    if not todo['completed']:
        todo['completed'] = True
        flash("Todo completed! Nice work!", "success")
    else:
        todo['completed'] = False
        flash("Todo marked incomplete.", "success")

    session.modified = True
    return redirect(url_for('show_list', list_id=list_id))

@app.route("/lists/<list_id>/todos/<todo_id>/delete", methods=["POST"])
def delete_todo(list_id, todo_id):
    lst = find_list_by_id(list_id, session['lists'])
    index = find_todo_index_by_id(todo_id, lst['todos'])

    del lst['todos'][index]

    flash("Todo deleted.", "success")
    session.modified = True
    return redirect(url_for('show_list', list_id=list_id))

@app.route("/lists/<list_id>/complete all", methods=["POST"])
def complete_all(list_id):
    lst = find_list_by_id(list_id, session['lists'])

    for todo in lst['todos']:
        todo['completed'] = True

    flash("All todos marked complete!", "success")
    session.modified = True
    return redirect(url_for('show_list', list_id=list_id))

@app.route("/lists/<list_id>/edit", methods=["POST"])
#FIXME
def edit_list(list_id):
    lst = find_list_by_id(list_id, session['lists'])
    title = request.form["list_title"].strip()

    error = error_for_list_title(title, session['lists'])
    if error:
        flash(error, 'error')
        return render_template('edit_list.html', title=title)

    lst['title'] = title

    flash("The list title has been updated.", "success")
    session.modified = True
    return redirect(url_for('show_list', list_id=list_id))


@app.route('/print_session_content')
def print_session():
    return session['lists']

if __name__ == "__main__":
    app.run(debug=True, port=5003)