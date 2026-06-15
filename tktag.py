#!/usr/bin/env python3
import sys
import os
import re
import tkinter as tk
from tkinter import ttk
from tkinter import font
from pathlib import Path
from pathlib import PurePath
import subprocess
import tkinter as tk
from tkinter import ttk


COLRST="\033[0m"
COLDRD="\033[31m"
COLDGN="\033[32m"
COLDYL="\033[33m"
COLDBL="\033[34m"
COLDMG="\033[35m"
COLDCN="\033[36m"
COLGRY="\033[37m"

COLRED="\033[91m"
COLGRN="\033[92m"
COLYEL="\033[93m"
COLBLU="\033[94m"
COLMAG="\033[95m"
COLCYN="\033[96m"
COLWTE="\033[97m"


args = sys.argv[1:]

def thisfolder():
    #get the folder this script is in
    SCRIPT_DIR = Path(__file__).resolve().parent
    return SCRIPT_DIR


def loadtags():
    thisdir=thisfolder()
    tags_file = thisdir / "tags.txt"
    if not tags_file.exists():
        return []
    with open(tags_file,"r") as fh:
        return [line.strip() for line in fh if line.strip()]
TAGS=loadtags()


def open_in_default_editor(filepath):
    """Open a file using the operating system's default text editor."""
    path = Path(filepath).resolve()
    
    if not path.exists():
        # Create the file empty if it doesn't exist yet so the editor doesn't error out
        path.touch()

    if os.name == 'nt':  # Windows platform hook
        os.startfile(str(path))
    else:  # Linux / macOS / Unix hook
        # 'xdg-open' is the standard open command for Linux desktop environments
        # 'open' is the standard command for macOS systems
        open_cmd = 'open' if sys.platform == 'darwin' else 'xdg-open'
        subprocess.run([open_cmd, str(path)], check=True)




class ScrollableChecklist(ttk.Frame):
    def __init__(self, parent, items, scwidth=380, scheight=300, checked=True, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        
        self.canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0, width=scwidth, height=scheight)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.h_scrollbar = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        
        # FIXED: Added the missing frame assignment line below
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set, xscrollcommand=self.h_scrollbar.set)
        
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        def _on_linux_scroll_up(event):
            self.canvas.yview_scroll(-1, "units")
        def _on_linux_scroll_down(event):
            self.canvas.yview_scroll(1, "units")
        def _bind_mouse(event):
            self.canvas.bind_all("<MouseWheel>", _on_mousewheel)
            self.canvas.bind_all("<Button-4>", _on_linux_scroll_up)
            self.canvas.bind_all("<Button-5>", _on_linux_scroll_down)
        def _unbind_mouse(event):
            self.canvas.unbind_all("<MouseWheel>")
            self.canvas.unbind_all("<Button-4>")
            self.canvas.unbind_all("<Button-5>")
            
        self.bind("<Enter>", _bind_mouse)
        self.bind("<Leave>", _unbind_mouse)
        
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        
        # FIXED: Added grid line so the horizontal bar draws on screen
        self.h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        
        self.checkbox_vars = {}
        for idx, item_text in enumerate(items):
            var = tk.BooleanVar(value=checked)
            self.checkbox_vars[item_text] = var
            row_frame = ttk.Frame(self.scrollable_frame)
            row_frame.grid(row=idx, column=0, sticky="ew", pady=2, padx=5)
            row_frame.columnconfigure(1, weight=1)
            cb = ttk.Checkbutton(row_frame, variable=var)
            cb.grid(row=0, column=0, sticky="w")
            lbl = ttk.Label(row_frame, text=item_text)
            lbl.grid(row=0, column=1, sticky="w", padx=5)

    def get_checked_items(self):
        """Helper method to return a list of texts that are currently checked."""
        return [text for text, var in self.checkbox_vars.items() if var.get()]




def splitFilename(filename):
    path = PurePath(filename)
    folder = str(path.parent)
    if folder == ".":
        folder = ""
    else:
        folder = folder + os.sep
    main_name = path.stem.strip()
    extension = path.suffix.strip()
    return folder, main_name, extension


def currentFilenameTags(filename, tags):
    """
    return a sorted list of current tags in the filename
    must pass all available tags
    """
    foundtags=[]
    for tag in tags:
        if f"[{tag}]" in filename:
            foundtags.append(tag)
    return sorted(foundtags)


def removeTextCI(fulltext, text):
    newtext=re.sub(text, "", fulltext, flags=re.IGNORECASE)
    return newtext


def renameFile(oldname, newname, test=False):
    """
    Safely renames a file on disk in an OS-agnostic manner.
    Returns True if successful, False otherwise.
    """
    newnamelist=[]
    # 1. Convert to absolute Path objects to auto-resolve OS slash differences
    old_path = Path(oldname).resolve()
    new_path = Path(newname).resolve()

    # 2. Safety checks before executing the filesystem mutation
    if not old_path.exists():
        print(f"{COLRED}Error: Source file does not exist:{COLYEL} {oldname}{COLRST} ({COLYEL}{old_path.parent}{COLRST})")
        return str(old_path)
    if old_path == new_path:
        print(f"{COLYEL}Skipping:{COLRST} New name is identical to old name. - {COLWTE}{old_path}{COLRST} ({COLYEL}{old_path.parent}{COLRST})")
        return str(new_path)
    if new_path.exists():
        print(f"{COLRED}Error: Destination file already exists:{COLYEL} {newname}{COLRST} ({COLYEL}{new_path.parent}{COLRST})")
        return str(old_path)

    # 3. Rename...
    if not test:
        try:
            old_path.rename(new_path)
            print(f"{COLGRN}Renamed: {COLBLU} {old_path.name} -> {COLMAG}{new_path.name}{COLRST} ({COLYEL}{new_path.parent}{COLRST})")
            return str(new_path)
        except PermissionError:
            print(f"{COLRED}Error: Permission Denied.{COLYEL} Check if the {old_path.name} is open elsewhere.{COLRST} ({COLYEL}{old_path.parent}{COLRST})")
            return str(old_path)
        except Exception as e:
            print(f"{COLRED}System Error renaming {old_path.name}({COLYEL}{new_path.parent}{COLRST}):{COLYEL} {e}{COLRST}")
            return str(old_path)
    else:
        print(f"{COLGRN}Plan: {COLBLU} {old_path.name} -> {COLMAG}{new_path.name}{COLRST} ({COLYEL}{new_path.parent}{COLRST})")
        return str(old_path)



def newnameGivenTags(filename, newtags, alltags, keep=True):
    """
    for a given filename
    if a tag exists in alltags, but not in new tags, and it in the filename
    newfilename should remove it.
    ig the tag is in both newtags and alltags, then it must be added to the filename
    """
    workingname=filename
    #remove all known tags
    if not keep:
        for chktag in alltags:
            tag_pattern = f"[{chktag}]"
            escaped_pattern = re.escape(tag_pattern)
            workingname = removeTextCI(workingname, escaped_pattern)
    #create list of wanted tags
    reqtags=sorted(newtags)
    bracktags=[]
    for tag in reqtags:
        if tag in alltags: #safe check!
            btag="[" + tag + "]"
            if btag not in workingname: #if tags kept, don't duplicate
                bracktags.append(btag)
    tagstring="".join(bracktags)
    folder, fnameMain, fnameExt = splitFilename(workingname)
    newname=folder+fnameMain+tagstring+fnameExt
    return newname


def applyNewnameFilelist(filelist, newtags, alltags, keep=True, test=False):
    newflist=[]
    for filename in filelist:
        newfilename=newnameGivenTags(filename,newtags,alltags,keep=keep)
        newflist.append(renameFile(filename, newfilename, test=test))
    return newflist


class BasicApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Filename Tagger")
        
        # Set a default window size (Width x Height)
        self.root.geometry("430x560")
        
        # Add padding around the main window grid
        self.main_frame = ttk.Frame(self.root, padding="20")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        
        # Configure weights so elements resize nicely
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        if len(args) > 0:
            my_items = sorted(args)
            self.file_checklist = ScrollableChecklist(self.main_frame, items=my_items, scheight=250)
            self.file_checklist.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=10)

        if len(TAGS) > 0:
            tagitems = TAGS
            # FIXED: Removed columnspan=2 here so it stays inside column 0
            self.tag_checklist = ScrollableChecklist(self.main_frame, items=tagitems, scheight=150, scwidth=180, checked=False)
            self.tag_checklist.grid(row=2, column=0, sticky="nsw", pady=10)
            
            # --- NEW CHECKBOX (Placed in row 2, column 1) ---
            # 1. Create a boolean tracking variable (Default to True/On)
            self.keep_tags_var = tk.BooleanVar(value=True)
            
            # 2. Instantiate and grid the checkbutton widget
            self.keep_tags_cb = ttk.Checkbutton(
                self.main_frame, 
                text="keep tags", 
                variable=self.keep_tags_var
            )
            # Placed directly to the right of the tag list frame with a left padding offset
            self.keep_tags_cb.grid(row=2, column=1, sticky="w", padx=(15, 0), pady=10)
        

        #buttons - cancel, apply, editTags
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(15, 0))
        # Configure button layout weight distributions inside the button frame
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)
        btn_frame.columnconfigure(2, weight=1)
        btn_frame.columnconfigure(3, weight=1)
        # Cancel Button
        self.cancel_btn = ttk.Button(btn_frame, text="Cancel", command=self.on_cancel)
        self.cancel_btn.grid(row=0, column=0, padx=5, sticky="ew")
        # Edit Tags Button
        self.edit_tags_btn = ttk.Button(btn_frame, text="Edit Tags", command=self.on_edit_tags)
        self.edit_tags_btn.grid(row=0, column=1, padx=5, sticky="ew")
        # Apply Button
        self.apply_btn = ttk.Button(btn_frame, text="Apply", command=self.on_apply)
        self.apply_btn.grid(row=0, column=2, padx=5, sticky="ew")
        # Dry run Button
        self.apply_btn = ttk.Button(btn_frame, text="Test", command=self.on_test)
        self.apply_btn.grid(row=0, column=3, padx=5, sticky="ew")

    # --- Button Action Event Handlers ---

    def on_cancel(self):
        """Close the app without saving anything."""
        self.root.destroy()


    def on_edit_tags(self):
        """Open the tags text file in the system default text editor."""
        # Calculate the location path of your tag file
        tags_file = thisfolder() / "tags.txt"
        print(f"{COLWTE}Opening {COLYEL}{tags_file} {COLWTE}in default editor...{COLRST}")
        try:
            open_in_default_editor(tags_file)
        except Exception as e:
            print(f"{COLRED}Failed to open text editor automatically:{COLRST} {COLYEL}{e}{COLRST}")


    def on_apply(self):
        """Collect selected files and selected tags to process them."""
        # Use the get_checked_items() helper from your ScrollableChecklist class
        chosen_files = self.file_checklist.get_checked_items() if hasattr(self, 'file_checklist') else []
        chosen_tags = self.tag_checklist.get_checked_items() if hasattr(self, 'tag_checklist') else []
        keep_existing = self.keep_tags_var.get()
        print(f"{COLWTE}Applying changes...{COLRST}\nFiles: {COLBLU}{chosen_files}{COLRST}\nTags: {COLGRN}{chosen_tags}{COLRST}")
        newflist=applyNewnameFilelist(chosen_files,chosen_tags,TAGS, keep=keep_existing)
        if hasattr(self, 'file_checklist'):
            self.file_checklist.grid_forget()  # Un-draw it from the screen grid
            self.file_checklist.destroy()      # Wipe it
        # Note: Using sorted(newflist) so the UI stays alphabetically organized
        self.file_checklist = ScrollableChecklist(self.main_frame, items=sorted(newflist), scheight=250)
        self.file_checklist.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=10)


    def on_test(self):
        """Collect selected files and selected tags to process them."""
        # Use the get_checked_items() helper from your ScrollableChecklist class
        chosen_files = self.file_checklist.get_checked_items() if hasattr(self, 'file_checklist') else []
        chosen_tags = self.tag_checklist.get_checked_items() if hasattr(self, 'tag_checklist') else []
        keep_existing = self.keep_tags_var.get()
        print(f"{COLWTE}Applying changes...{COLRST}\nFiles: {COLBLU}{chosen_files}{COLRST}\nTags: {COLGRN}{chosen_tags}{COLRST}")
        applyNewnameFilelist(chosen_files,chosen_tags,TAGS, keep=keep_existing, test=True)


if __name__ == "__main__":
    # Initialize the Tkinter engine
    root = tk.Tk()
    fixed_font = font.nametofont("TkFixedFont")
    fixed_font.configure(size=11)
    style = ttk.Style()
    style.configure(".", font=fixed_font) # "." applies to all TTK widgets
    root.option_add("*Font", fixed_font)

    # Instantiate the application class
    app = BasicApp(root)
    
    # Start the continuous operating system event loop
    root.mainloop()
