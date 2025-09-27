from flask import (
    Flask, render_template, url_for, redirect, session,
    request, flash,
)
from functools import wraps
from todos.utils import (
    error_for_list_title, error_for_todo_title, todos_remaining,
    find_list_by_id, find_todo_by_id, find_todo_index_by_id,
    is_list_completed, sort_items, is_todo_completed
)
from uuid import uuid4
from werkzeug.exceptions import NotFound

app = Flask(__name__)
app.secret_key="secret1"

def require_list(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        list_id = kwargs.get('list_id')
        lst = find_list_by_id(list_id, session['lists'])
        if not lst:
            raise NotFound(description="List not found")
        return f(lst=lst, *args, **kwargs)
    
    return decorated_function

def require_todo(f):
    @wraps(f)
    @require_list
    def decorated_function(lst, *args, **kwargs):
        todo_id = kwargs.get('todo_id')
        todo = find_todo_by_id(todo_id, lst['todos'])
        if not todo:
            raise NotFound(description="Todo not found")
        return f(lst=lst, todo=todo, *args, **kwargs)
    
    return decorated_function

@app.context_processor
def list_utilities_processor():
    return dict(
        is_list_completed=is_list_completed,
    )

@app.before_request
def initialize_session():
    if 'lists' not in session:
        session['lists'] = []

@app.route("/")
@app.route("/lists")
def get_lists():
    return render_template("lists.html",
            lists=sort_items(session['lists'], is_list_completed),
            todos_remaining=todos_remaining)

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
@require_list
def show_list(lst, list_id):
    lst['todos'] = sort_items(lst['todos'], is_todo_completed)
    return render_template('list.html', lst=lst)

@app.route("/lists/<list_id>/todos", methods=["POST"])
@require_list
def add_todo(lst, list_id):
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
@require_todo
def toggle_todo_completed(lst, todo, list_id, todo_id):
    if not todo['completed']:
        todo['completed'] = True
        flash("Todo completed! Nice work!", "success")
    else:
        todo['completed'] = False
        flash("Todo marked incomplete.", "success")

    session.modified = True
    return redirect(url_for('show_list', list_id=list_id))

@app.route("/lists/<list_id>/todos/<todo_id>/delete", methods=["POST"])
@require_todo
def delete_todo(lst, todo, list_id, todo_id):
    del lst['todos'][find_todo_index_by_id(todo_id, lst['todos'])]

    flash("Todo deleted.", "success")
    session.modified = True
    return redirect(url_for('show_list', list_id=list_id))

@app.route("/lists/<list_id>/complete all", methods=["POST"])
@require_list
def complete_all(lst, list_id):
    for todo in lst['todos']:
        todo['completed'] = True

    flash("All todos marked complete!", "success")
    session.modified = True
    return redirect(url_for('show_list', list_id=list_id))

@app.route("/lists/<list_id>/edit", methods=["GET"])
@require_list
def edit_list(lst, list_id):
    return render_template('edit_list.html', lst=lst)

@app.route("/lists/<list_id>", methods=["POST"])
@require_list
def post_edits(lst, list_id):
    title = request.form["list_title"].strip()
    error = error_for_list_title(title, session['lists'])
    if error:
        flash(error, 'error')
        return render_template('edit_list.html', title=title, lst=lst)

    lst['title'] = title

    flash("The list title has been updated.", "success")
    session.modified = True
    return redirect(url_for('show_list', list_id=list_id))

@app.route("/lists/<list_id>/delete", methods=["POST"])
@require_list
def delete_list(lst, list_id):
    if lst['id'] == list_id: # if statement not required, IDs should always match
        session["lists"].remove(lst)

    flash("The list has been deleted.", "success")
    session.modified = True
    return redirect(url_for('get_lists'))


@app.route('/print_session_content')
def print_session():
    return session['lists']

if __name__ == "__main__":
    app.run(debug=True, port=5003)