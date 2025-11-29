import tkinter as tk
from tkinter import ttk, messagebox
from sympy.logic.boolalg import SOPform
from sympy import symbols, simplify_logic
from sympy.parsing.sympy_parser import parse_expr

A, B, C, D = symbols('A B C D')

def simplify_kmap():
    try:
        input_text = minterm_entry.get().strip()
        num_vars = int(var_choice.get())

        if num_vars == 2:
            vars_ = [A, B]
        elif num_vars == 3:
            vars_ = [A, B, C]
        elif num_vars == 4:
            vars_ = [A, B, C, D]
        else:
            messagebox.showerror("Error", "Only 2, 3, or 4 variables supported!")
            return

        if any(ch.isalpha() for ch in input_text):
            minterms = expression_to_minterms(input_text, vars_)
            user_expr = parse_expr(
                input_text.replace("'", "~").replace("+", "|").replace(".", "&").replace(" ", ""),
                local_dict={str(v): v for v in vars_}
            )
        else:
            minterms = [int(x.strip()) for x in input_text.split(",") if x.strip() != ""]
            user_expr = SOPform(vars_, minterms)

        simplified_expr = SOPform(vars_, minterms)
        result_label.config(text=f"Simplified Expression:\n{simplified_expr}")

        draw_kmap(num_vars, minterms)
        draw_truth_table(vars_, user_expr, simplified_expr)

    except Exception as e:
        messagebox.showerror("Error", f"Invalid Input! Please try again.\n\n{e}")

def expression_to_minterms(expr_text, vars_):
    expr_text = (expr_text.replace("'", "~")
                           .replace("+", "|")
                           .replace(".", "&")
                           .replace(" ", ""))
    expr = parse_expr(expr_text, local_dict={str(v): v for v in vars_})
    simplified = simplify_logic(expr, form='dnf')

    minterms = []
    for i in range(2 ** len(vars_)):
        bits = [(i >> j) & 1 for j in reversed(range(len(vars_)))]
        val = simplified.xreplace({var: bool(b) for var, b in zip(vars_, bits)})
        if val == True:
            minterms.append(i)
    return minterms

def draw_kmap(num_vars, minterms):
    for widget in canvas_frame.winfo_children():
        widget.destroy()

    if num_vars == 2:
        rows, cols = 2, 2
        kmap_order = [[0,1],
                      [2,3]]
    elif num_vars == 3:
        rows, cols = 2, 4
        kmap_order = [[0,1,3,2],
                      [4,5,7,6]]
    elif num_vars == 4:
        rows, cols = 4, 4
        kmap_order = [
            [0,1,3,2],
            [4,5,7,6],
            [12,13,15,14],
            [8,9,11,10]
        ]

    tk.Label(canvas_frame, text="K-Map:", font=("Arial", 14, "bold"), bg="#f0f0f0").grid(row=0, column=0, columnspan=cols)
    for r in range(rows):
        for c in range(cols):
            cell_val = "1" if kmap_order[r][c] in minterms else "0"
            tk.Label(canvas_frame, text=cell_val, font=("Arial", 14, "bold"),
                     width=4, height=2, relief="solid",
                     bg="lightgreen" if cell_val == "1" else "white").grid(row=r+1, column=c, padx=2, pady=2)

def draw_truth_table(vars_, user_expr, simplified_expr):
    for widget in truth_frame.winfo_children():
        widget.destroy()

    tk.Label(truth_frame, text="Truth Table Comparison", font=("Arial", 14, "bold"), bg="#f0f0f0").pack(pady=5)

    # Create a Treeview (tabular style)
    columns = [str(v) for v in vars_] + ["User Expr", "Simplified Expr"]
    tree = ttk.Treeview(truth_frame, columns=columns, show="headings", height=8)

    style = ttk.Style()
    style.configure("Treeview.Heading", font=("Arial", 11, "bold"))
    style.configure("Treeview", font=("Arial", 11), rowheight=25)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=90, anchor="center")

    for i in range(2 ** len(vars_)):
        bits = [(i >> j) & 1 for j in reversed(range(len(vars_)))]
        subs = {var: bool(b) for var, b in zip(vars_, bits)}
        user_val = bool(user_expr.xreplace(subs))
        simp_val = bool(simplified_expr.xreplace(subs))
        tree.insert("", "end", values=bits + [int(user_val), int(simp_val)])

    tree.pack(padx=10, pady=10)

# ---------------- GUI -------------------
root = tk.Tk()
root.title("K-Map Boolean Simplifier ")
root.config(bg="#f0f0f0")

tk.Label(root, text="🧩 K-Map Based Boolean Expression Simplifier ",
         font=("Arial", 16, "bold"), bg="#f0f0f0").pack(pady=10)

frame = tk.Frame(root, bg="#f0f0f0")
frame.pack(pady=5)
tk.Label(frame, text="Select Number of Variables:", bg="#f0f0f0").pack(side=tk.LEFT)
var_choice = tk.StringVar(value="3")
tk.OptionMenu(frame, var_choice, "2", "3", "4").pack(side=tk.LEFT, padx=10)

tk.Label(root, text="Enter Minterms (comma-separated) or Boolean Expression:", bg="#f0f0f0").pack()
minterm_entry = tk.Entry(root, width=45)
minterm_entry.pack(pady=5)

tk.Button(root, text="Generate K-Map + Truth Table", bg="#4CAF50", fg="white",
          command=simplify_kmap).pack(pady=10)

result_label = tk.Label(root, text="", bg="#f0f0f0", font=("Arial", 12, "bold"), fg="blue")
result_label.pack(pady=10)

canvas_frame = tk.Frame(root, bg="#f0f0f0")
canvas_frame.pack(pady=10)

truth_frame = tk.Frame(root, bg="#f0f0f0")
truth_frame.pack(pady=10)

root.mainloop()