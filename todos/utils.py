def error_for_list_title(title, lists):
    if any(lst['title'] == title for lst in lists):
        return "The title must be unique."
    elif not 1 <= len(title) <= 100:
        return "The title must be between 1 and 100 characters long."
    
def error_for_todo_title(title):
    if not 1 <= len(title) <= 100:
        return "Todo titles must be between 1 and 100 characters long."

def find_list_by_id(list_id, lists):
    return next((lst for lst in lists if lst['id'] == list_id), None)

def find_todo_by_id(todo_id, todos):
    return next((todo for todo in todos if todo['id'] == todo_id))

def find_todo_index_by_id(todo_id, todos):
    for todo in todos:
        if todo['id'] == todo_id:
            return todos.index(todo)