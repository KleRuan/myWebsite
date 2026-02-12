Todos = []

while True:
    user_action = input("add or show, exit, edit or complete")
    user_action.strip()
    match user_action:
        case "add":
            Todo = input("Enter a Todo")
            Todo.strip()
            Todos.append(Todo)
        case "show":
            for index,item in enumerate(Todos):
                print(f"{index+1}. {item}")
        case "edit":
            edit_index = int(input("What would you like to edit"))
            edit_index = edit_index - 1
            replacement = input("What would you like to replace it with")
            Todos[edit_index] = replacement
        case "exit":
            break
        case "complete":
            completed_index = int(input("insert the number you have completed."))
            Todos.pop(completed_index-1)
        case _:
            print("Invalid input")

print("Bye!!")