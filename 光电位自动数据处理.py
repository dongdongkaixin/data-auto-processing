# Import required modules
import os
import csv
import datetime
import chardet
import pandas as pd
import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from tkinter import messagebox
from tkinter import simpledialog

#  Search csv files in current folder
csv_files = []
for file in os.listdir():
    if file.endswith(".csv"):
        csv_files.append(file)

# Determine the number of .csv files
if len(csv_files) == 0:
    print("The .csv file does not exist in the current folder. Welcome next time.")
    exit()
elif len(csv_files) == 1:
    choice = input(f"Do you want to perform data analysis on {csv_files[0]} ？（y/n）：")
    if choice.lower() != 'y':
        print("Welcome next time.")
        exit()
    else:
        filename = csv_files[0]
else:
    print("The following .csv files exist in the current folder:")
    for i, file in enumerate(csv_files):
        file_size = os.path.getsize(file)
        file_time = datetime.datetime.fromtimestamp(os.path.getmtime(file)).strftime("%b %d %Y %H:%M")
        print(f"{i+1}. {file} (size:  {file_size} bytes, generation time:  {file_time})")
    filename = input("Please enter the name of the csv data file you want to process (there is no need to enter the .csv after the file name):") + ".csv"
    if filename not in csv_files:
        print("The file name you entered does not exist, please re-enter it.")
        filename = input("Please enter the name of the csv data file you want to process (there is no need to enter the .csv after the file name):") + ".csv"
        if filename not in csv_files:
            print("The file name you entered does not exist, please re-enter it.")
            filename = input("Please enter the name of the csv data file you want to process (there is no need to enter the .csv after the file name):") + ".csv"
            if filename not in csv_files:
                print("Welcome next time.")
                exit()

#  Analyze the encoding method of imported data files and delete blank lines and non-Chinese lines
with open(filename, 'r', encoding='utf-8') as file:
    lines = file.readlines()

new_lines = []
for line in lines:
    if line.strip() != '' and not any(c.isalpha() and ord(c) < 127 for c in line):
        new_lines.append(line)

# Output to prodata.csv file
with open('prodata.csv', 'w', encoding='utf-8', newline='') as file:
    writer = csv.writer(file)
    for line in new_lines:
        row = line.strip().split(',')
        writer.writerow(row[:2])

# Insert data before the first row and re-output it to the prodata.csv file
with open('prodata.csv', 'r', encoding='utf-8') as file:
    lines = file.readlines()

lines.insert(0, "n,t,E\n")
for i in range(1, len(lines)):
    lines[i] = f"{i},{lines[i]}"

with open('prodata.csv', 'w', encoding='utf-8', newline='') as file:
    file.writelines(lines)

# Check if data exists in output file
with open('prodata.csv', 'r', encoding='utf-8') as file:
    lines = file.readlines()

if len(lines) == 0:
    print("The data file preprocessing operation failed. Please check the original file and try again.")
else:
    print(f"The data file preprocessing operation was successfully performed. The file has a total of {len(lines)}lines, and each line has a total of {len(lines[0].strip().split(','))}data.")
    
# Read the data in prodata.csv and analyze the encoding method in the file
with open('prodata.csv', 'rb') as f:
    result = chardet.detect(f.read())
    
# Choose the correct encoding method to put the data into the data list
data = []
with open('prodata.csv', 'r', encoding=result['encoding']) as f:
    reader = csv.reader(f)
    next(reader)  
    for row in reader:
        n, t, E = int(row[0]), float(row[1]), float(row[2])
        data.append([n, t, E])

# Add variables to list
for i in range(1, len(data)):
    change = data[i][2] - data[i-1][2]
    abschange = abs(change)
    data[i].extend([change, abschange])

# Define a data k
k = max(row[4] for row in data[1:101])

# Create a new S list
S = []
for _ in range(3):
    type = input("Please select the type of semiconductor material you are testing: (n)/(p) type?")
    if type == 'n':
        for i in range(100, len(data)-5):
            if all([data[i][4] < 2*k,
                    data[i+1][3] > 2*k,
                    all(data[j][3] > 0 for j in range(i+1, i+6)),
                    all(data[j][4] < 2*k for j in range(i-10, i+1))]):
                S.append(data[i])
        break
    elif type == 'p':
        for i in range(100, len(data)-5):
            if all([data[i][4] < 2*k,
                    data[i+1][3] < -2*k,
                    all(data[j][3] < 0 for j in range(i+1, i+6)),
                    all(data[j][4] < 2*k for j in range(i-10, i+1))]):
                S.append(data[i])
        break
    else:
        print("Please choose the correct semiconductor material type!")
else:
    print("There have been three consecutive input errors and the program is terminated!")
    exit()

# Create a new select.csv file
with open('select.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['n', 't', 'E'])
    for row in S:
        writer.writerow(row[:3])

# Check whether the select.csv file has three columns of data and the number of rows containing data is not 0
df = pd.read_csv('select.csv')
if df.shape[1] == 3 and df.shape[0] != 0:
    print("Automatically select data points successfully.")
else:
    print("Automatic data point selection failed.")

# Define global variables
WIDTH = 1280 # window width
HEIGHT = 720 # window height
AREA = 200 # Data interaction area width
SIZE = 1080 # Scatterplot area width
TITLE = "Time-Potential" # Scatter plot title
XLABEL = "Time/s" # Scatter plot horizontal axis labels
YLABEL = "Potential/V" # Scatterplot vertical axis labels
PROCOLOR = "blue" # Prodata scatter color
PROSIZE = 2 # Prodata scatter size
SELCOLOR = "red" # Select scatter color
SELSIZE = 10 # Select scatter size
FONT = "Loma" # Font
ANNOTATION = None # Mouseover annotation

# Read csv file, skip first line, use utf-8 encoding
prodata_df = pd.read_csv("prodata.csv", skiprows=1, encoding="utf-8")
select_df = pd.read_csv("select.csv", skiprows=1, encoding="utf-8")

# Define the first column of data in each file to be an integer n, the second column to be a decimal t, and the third column to be a decimal E.
prodata_df.columns = ["n", "t", "E"]
select_df.columns = ["n", "t", "E"]

# Put the data in prodata.csv into the list prodata, and put the data in select.csv into the list select
prodata = prodata_df.values.tolist()
select = select_df.values.tolist()

# Create tkinter window
root = tk.Tk()
root.title("Data Visualization")
root.geometry(f"{WIDTH}x{HEIGHT}")

# Create a Figure object and set the size and dpi
fig = Figure(figsize=(SIZE/100, HEIGHT/100), dpi=100)

# Add a subfigure to the Figure object and set the title, font, and font size
ax = fig.add_subplot(111)
ax.set_title(TITLE, fontname=FONT, fontsize=30)

# With t as the abscissa and E as the ordinate, draw the scatter plot of prodata and select in the same coordinate system.
ax.scatter([row[1] for row in prodata], [row[2] for row in prodata], color=PROCOLOR, s=PROSIZE)
ax.scatter([row[1] for row in select], [row[2] for row in select], color=SELCOLOR, s=SELSIZE)

# Set the scatter plot, the left axis thickness is 3, the scale number is 10, the label is Potential/V, and the font size is 15
ax.spines["left"].set_linewidth(3)
ax.spines["right"].set_linewidth(0)
ax.tick_params(axis="y", labelsize=10)
ax.set_ylabel(YLABEL, fontname=FONT, fontsize=25)

# Set the scatter plot, the lower axis thickness is 3, the scale number is 10, the label is Time/s, and the font size is 15
ax.spines["bottom"].set_linewidth(3)
ax.spines["top"].set_linewidth(0)
ax.tick_params(axis="x", labelsize=10)
ax.set_xlabel(XLABEL, fontname=FONT, fontsize=25)

# Set the axis range according to the data in prodata
ax.set_xlim(min([row[1] for row in prodata]), max([row[1] for row in prodata]))
ax.set_ylim(min([row[2] for row in prodata]), max([row[2] for row in prodata]))

# Create a FigureCanvasTkAgg object and display the Figure object on the tkinter window
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.draw()
canvas.get_tk_widget().place(x=AREA, y=0, width=SIZE, height=HEIGHT)

# Define mouseover functionality
def on_hover(event):
    global ANNOTATION 
    if event.inaxes == ax:
        x = event.xdata
        y = event.ydata
        for row in prodata:
            if abs(x - row[1]) < 0.01 and abs(y - row[2]) < 0.01:
                if ANNOTATION:
                    ANNOTATION.remove()
                ANNOTATION = ax.annotate(f"n = {row[0]}", xy=(x, y), xytext=(0, -0.05), textcoords="axes fraction", color=PROCOLOR, fontname=FONT, fontsize=10, fontweight="bold", bbox=dict (facecolor='white', edgecolor='black', alpha=0.8))
                if row in select:
                    ANNOTATION = ax.annotate(f"Selected", xy=(x, y), xytext=(0.15, -0.05), textcoords="axes fraction", color=SELCOLOR, fontname=FONT, fontsize=10, fontweight="bold")
                canvas.draw_idle()
                break
        else:
            if ANNOTATION:
                ANNOTATION.remove()
                ANNOTATION = None
                canvas.draw_idle()

# Bind mouse movement events
canvas.mpl_connect("motion_notify_event", on_hover)

# Create data interaction area
frame = tk.Frame(root, width=AREA, height=HEIGHT)
frame.place(x=0, y=0)

# Define a function to calculate the output data based on the light excitation time input by the user and the data in the select list
def output():
  light_time = simpledialog.askfloat("Light Time", "Please input your light excitation time (s)")
  if 0.01 <= light_time <= 2:
    with open("final.csv", "w") as f:
      f.write("dark_time,dark_potential,light_time,light_potential,potential_change\n")
    for row in select:
      t = row[1]
      E = row[2]
      for r in prodata:
        if abs(r[1] - (t + light_time)) < 0.01:
          E_light = r[2]
          break
      delta_E = E_light - E
      with open("final.csv", "a") as f:
        f.write(f"{t},{E},{t+light_time},{E_light},{delta_E}\n")
    messagebox.showinfo("Success", "Data processed successfully and saved to final.csv")
  else:
    messagebox.showerror("Error", "Data process failed")

# Create an output button, bind the function, and place it at the top of the data interaction area
output_button = tk.Button(frame, text="Output", command=output)
output_button.place(x=0, y=0, width=AREA, height=50)

# Define the functionality of the add button
def add():
    n = simpledialog.askinteger("Add", "Please enter the n value you want to add")
    if n is not None:
        for row in prodata:
            if row[0] == n:
                if row in select:
                    messagebox.showwarning("Add", "The data point already exists in select")
                else:
                    select.append(row)
                    messagebox.showinfo("Add", "Add success!")
                    update()
                break
        else:
            messagebox.showerror("Add", "Add failed!")

# Create an add button, bind the function, and place it below the output button
add_button = tk.Button(frame, text="Add", command=add)
add_button.place(x=0, y=50, width=AREA, height=50)

# Create a list box, display the n values ​​in the select list, and place it below the add button
listbox = tk.Listbox(frame)
listbox.place(x=0, y=100, width=AREA, height=620)

# Define the functionality of the update window
def update():
    global ANNOTATION 
    global select 
    index = listbox.curselection()[0] if listbox.curselection() else -1
    select = sorted(select, key=lambda row: row[0])
    listbox.delete(0, tk.END)
    for row in select:
        listbox.insert(tk.END, row[0])
    ax.cla()
    ax.set_title(TITLE, fontname=FONT, fontsize=25)
    ax.scatter([row[1] for row in prodata], [row[2] for row in prodata], color=PROCOLOR, s=PROSIZE)
    ax.scatter([row[1] for row in select], [row[2] for row in select], color=SELCOLOR, s=SELSIZE)
    ax.spines["left"].set_linewidth(3)
    ax.tick_params(axis="y", labelsize=10)
    ax.set_ylabel(YLABEL, fontname=FONT, fontsize=15)
    ax.spines["bottom"].set_linewidth(3)
    ax.tick_params(axis="x", labelsize=10)
    ax.set_xlabel(XLABEL, fontname=FONT, fontsize=15)
    ax.set_xlim(min([row[1] for row in prodata]), max([row[1] for row in prodata]))
    ax.set_ylim(min([row[2] for row in prodata]), max([row[2] for row in prodata]))
    if ANNOTATION:
        ANNOTATION.remove()
        ANNOTATION = None
    canvas.draw_idle()
    if index != -1:
        listbox.selection_set(index)
        listbox.event_generate("<<ListboxSelect>>")

# Call the function to update the window and initialize the window
update()

# Define the selection event of the list box
def on_select(event):
    global ANNOTATION 
    if listbox.curselection(): 
        index = listbox.curselection()[0]
        n = select[index][0]
        for row in prodata:
            if row[0] == n:
                t = row[1]
                E = row[2]
                if ANNOTATION:
                    ANNOTATION.remove()
                ANNOTATION = ax.annotate(f"n = {n}", xy=(t, E), xytext=(0.01, 0.02), textcoords="axes fraction", color=SELCOLOR, fontname=FONT, fontsize=10, fontweight="bold", bbox=dict (facecolor='white', edgecolor='black', alpha=0.8))
                canvas.draw_idle()
                break

# Bind the selection event of the list box
listbox.bind("<<ListboxSelect>>", on_select)

# Define the key event of the list box
def on_key(event):
    if listbox.curselection(): 
        index = listbox.curselection()[0]
        n = select[index][0]
        if event.keysym == "Delete":
            for row in prodata:
                if row[0] == n:
                    select.remove(row)
                    update()
                    break
        elif event.keysym == "Left":
            for i, row in enumerate(prodata):
                if row[0] == n:
                    if i > 0:
                        select.remove(row)
                        select.append(prodata[i-1])
                        update()
                    break
        elif event.keysym == "Right":
            for i, row in enumerate(prodata):
                if row[0] == n:
                    if i < len(prodata) - 1:
                        select.remove(row)
                        select.append(prodata[i+1])
                        update()
                    break

# Bind the key event of the list box
listbox.bind("<Key>", on_key)

# Define the close window event handler function
def on_closing():
  os.remove("prodata.csv") 
  os.remove("select.csv")
  root.destroy()

# Bind close event
root.protocol("WM_DELETE_WINDOW", on_closing)

# Enter the tkinter main loop
root.mainloop()
