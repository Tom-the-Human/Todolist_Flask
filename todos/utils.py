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

def todos_remaining(lst):
    return sum(1 for todo in lst['todos'] if not todo['completed'])

def is_todo_completed(todo):
    return todo['completed']

def is_list_completed(lst):
    return len(lst['todos']) > 0 and todos_remaining(lst) == 0

def sort_items(items, select_completed):
    sorted_items = sorted(items, key=lambda lst: lst['title'].lower())

    incomplete_items = [lst for lst in sorted_items if not select_completed(lst)]
    complete_items = [lst for lst in sorted_items if select_completed(lst)]

    return incomplete_items + complete_items