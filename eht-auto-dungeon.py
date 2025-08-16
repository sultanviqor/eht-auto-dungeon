import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import datetime
import pyautogui
import os
import queue
from typing import Optional, Tuple

try:
    import pygetwindow as gw
    HAS_PYGETWINDOW = True
except ImportError:
    HAS_PYGETWINDOW = False


class AutoDungeonApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("EHT Auto Dungeon")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Threading and state management
        self.worker_thread: Optional[threading.Thread] = None
        self.running = threading.Event()
        self.selected_window = None
        
        # Queue for thread-safe UI updates
        self.log_queue = queue.Queue()
        self.status_queue = queue.Queue()

        # Build UI and initialize
        self._build_ui()
        self._check_required_images()
        self._start_queue_processing()

    def _build_ui(self):
        """Build the main user interface"""
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.grid(row=0, column=0, sticky="nsew")

        # Configuration controls
        self._create_config_controls(main_frame)
        
        # Window selection (if available)
        if HAS_PYGETWINDOW:
            self._create_window_selection(main_frame)
        else:
            ttk.Label(main_frame, text="pygetwindow not installed - using full screen").grid(
                row=2, column=0, columnspan=4
            )

        # Start/Stop buttons
        self._create_control_buttons(main_frame)
        
        # Status and logging
        self._create_status_and_log(main_frame)

    def _create_config_controls(self, parent):
        """Create configuration input controls"""
        # Loops configuration
        ttk.Label(parent, text="Loops:").grid(row=0, column=0, sticky="w")
        self.loop_var = tk.IntVar(value=1)
        ttk.Spinbox(parent, from_=1, to=1000, textvariable=self.loop_var, width=5).grid(
            row=0, column=1
        )

        # Hunters configuration
        ttk.Label(parent, text="Hunters:").grid(row=0, column=2, sticky="w")
        self.hunter_var = tk.IntVar(value=3)
        ttk.Spinbox(parent, from_=1, to=5, textvariable=self.hunter_var, width=5).grid(
            row=0, column=3
        )

        # Optional features
        self.enhance_var = tk.BooleanVar()
        self.discard_var = tk.BooleanVar()
        ttk.Checkbutton(parent, text="Enhance Reward", variable=self.enhance_var).grid(
            row=1, column=0, columnspan=2, sticky="w"
        )
        ttk.Checkbutton(parent, text="Discard Equipment", variable=self.discard_var).grid(
            row=1, column=2, columnspan=2, sticky="w"
        )

    def _create_window_selection(self, parent):
        """Create window selection controls"""
        self.win_listbox = tk.Listbox(parent, height=4)
        self.win_listbox.grid(row=2, column=0, columnspan=4, sticky="ew")
        
        ttk.Button(parent, text="Refresh Windows", command=self.refresh_windows).grid(
            row=3, column=0, columnspan=2, sticky="ew"
        )
        ttk.Button(parent, text="Select Window", command=self.select_window).grid(
            row=3, column=2, sticky="ew"
        )
        ttk.Button(parent, text="Clear Selection", command=self.clear_window).grid(
            row=3, column=3, sticky="ew"
        )
        
        self.current_win_label = ttk.Label(parent, text="No window selected")
        self.current_win_label.grid(row=4, column=0, columnspan=4, sticky="w")

    def _create_control_buttons(self, parent):
        """Create start/stop control buttons"""
        self.start_btn = ttk.Button(parent, text="Start", command=self.start)
        self.start_btn.grid(row=5, column=0, columnspan=2, sticky="ew")
        
        self.stop_btn = ttk.Button(parent, text="Stop", command=self.stop, state="disabled")
        self.stop_btn.grid(row=5, column=2, columnspan=2, sticky="ew")

    def _create_status_and_log(self, parent):
        """Create status display and log text area"""
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(parent, textvariable=self.status_var).grid(
            row=6, column=0, columnspan=4, sticky="w"
        )

        self.log_text = tk.Text(parent, height=15, width=60, state="disabled")
        self.log_text.grid(row=7, column=0, columnspan=4, sticky="nsew")
        
        scroll = ttk.Scrollbar(parent, command=self.log_text.yview)
        self.log_text.config(yscrollcommand=scroll.set)
        scroll.grid(row=7, column=4, sticky="ns")

    def _check_required_images(self):
        """Check if all required image files exist"""
        if not os.path.exists("images"):
            self.log("Images folder not found - please create it and add required images")
            return
            
        required_images = [
            "assemble-dungeon.png", "enhance-reward.png", "discard-lower-equipment.png",
            "enter-dungeon.png", "start-dungeon.png", "chest.png",
            "reopen-dungeon.png", "dismiss-raid.png"
        ]
        
        missing = [img for img in required_images if not os.path.exists(f"images/{img}")]
                
        if missing:
            self.log(f"Missing required images: {', '.join(missing)}")

    def _start_queue_processing(self):
        """Start processing queues for thread-safe UI updates"""
        self._process_queues()

    def _process_queues(self):
        """Process log and status queues from worker thread"""
        # Process log messages
        try:
            while True:
                msg = self.log_queue.get_nowait()
                self._update_log(msg)
        except queue.Empty:
            pass
            
        # Process status updates
        try:
            while True:
                status = self.status_queue.get_nowait()
                self.status_var.set(status)
        except queue.Empty:
            pass
            
        self.root.after(100, self._process_queues)

    def _update_log(self, msg: str):
        """Update log text area (thread-safe)"""
        timestamp = datetime.datetime.now().strftime("[%H:%M:%S]")
        formatted_line = f"{timestamp} {msg}\n"
        print(formatted_line.strip())
        
        self.log_text.config(state="normal")
        self.log_text.insert("end", formatted_line)
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def refresh_windows(self):
        """Refresh the list of available windows"""
        if not HAS_PYGETWINDOW:
            return
            
        self.win_listbox.delete(0, tk.END)
        try:
            windows = gw.getWindowsWithTitle("")
            for window in windows:
                if window.title.strip():
                    window_info = f"{window.title} ({window.left},{window.top},{window.width},{window.height})"
                    self.win_listbox.insert(tk.END, window_info)
        except Exception as e:
            self.log(f"Failed to refresh windows: {e}")

    def select_window(self):
        """Select a window from the list"""
        if not HAS_PYGETWINDOW:
            return
            
        selection = self.win_listbox.curselection()
        if not selection:
            return
            
        try:
            window_text = self.win_listbox.get(selection[0])
            window_title = window_text.split(" (")[0]
            windows = gw.getWindowsWithTitle(window_title)
            
            if windows:
                self.selected_window = windows[0]
                self.current_win_label.config(text=f"Selected: {self.selected_window.title}")
                self.log(f"Window selected: {window_title}")
        except Exception as e:
            self.log(f"Failed to select window: {e}")

    def clear_window(self):
        """Clear window selection"""
        self.selected_window = None
        if HAS_PYGETWINDOW:
            self.current_win_label.config(text="No window selected")
        self.log("Window selection cleared")

    def get_region(self) -> Optional[Tuple[int, int, int, int]]:
        """Get the region coordinates of the selected window"""
        if self.selected_window:
            try:
                return (
                    self.selected_window.left, 
                    self.selected_window.top,
                    self.selected_window.width, 
                    self.selected_window.height
                )
            except Exception:
                return None
        return None

    def get_center_coordinates(self) -> Tuple[int, int]:
        """Get center coordinates of selected window or screen"""
        if self.selected_window:
            try:
                center_x = self.selected_window.left + self.selected_window.width // 2
                center_y = self.selected_window.top + self.selected_window.height // 2
                return (center_x, center_y)
            except Exception:
                pass
        
        # Fallback to screen center
        screen_width, screen_height = pyautogui.size()
        return (screen_width // 2, screen_height // 2)

    def start(self):
        """Start the automation process"""
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showwarning("Already Running", "Automation is already running!")
            return

        if HAS_PYGETWINDOW and not self.selected_window:
            messagebox.showerror("No Window Selected", 
                                 "Please select a target window before starting.")
            return
        
        hunters = self.hunter_var.get()
        if not self._validate_hunter_images(hunters):
            return
        
        # Update UI state
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        
        # Start worker thread
        self.running.set()
        self.worker_thread = threading.Thread(target=self.worker, daemon=True)
        self.worker_thread.start()
        self.log("Automation started")

    def _validate_hunter_images(self, hunter_count: int) -> bool:
        """Validate that required hunter images exist"""
        missing_hunters = []
        
        for i in range(1, hunter_count + 1):
            has_any_image = any(
                os.path.exists(f"images/hunter-{state}-{i}.png")
                for state in ["available", "tired", "selected"]
            )
            
            if not has_any_image:
                missing_hunters.append(i)
        
        if missing_hunters:
            missing_str = ", ".join(map(str, missing_hunters))
            messagebox.showerror("Missing Hunter Images", 
                               f"Missing images for hunter(s): {missing_str}\n\n"
                               f"Each hunter needs at least one image:\n"
                               f"- hunter-available-X.png\n"
                               f"- hunter-tired-X.png\n"
                               f"- hunter-selected-X.png")
            self.log(f"Cannot start - missing images for hunters: {missing_str}")
            return False
        
        return True

    def stop(self):
        """Stop the automation process"""
        self.running.clear()
        
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        
        self.log("Stop requested - automation will finish current step")

    def on_closing(self):
        """Handle application closing"""
        self.running.clear()
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=2.0)
        self.root.destroy()

    def drag_screen(self, direction: str):
        """Drag the screen in specified direction"""
        try:
            x, y = self.get_center_coordinates()
            pyautogui.moveTo(x, y)
            pyautogui.mouseDown()
            
            if direction == "down":
                pyautogui.moveRel(0, 100, duration=0.5)
                self.log("Scrolled down")
            elif direction == "up":
                pyautogui.moveRel(0, -60, duration=0.5)
                self.log("Scrolled up")
            else:
                self.log(f"Unknown drag direction: {direction}")
            
            pyautogui.mouseUp()
        except Exception as e:
            self.log(f"Failed to scroll {direction}: {e}")

    def worker(self):
        """Main worker thread that executes automation steps"""
        try:
            loops = self.loop_var.get()
            hunters = self.hunter_var.get()
            enhance = self.enhance_var.get()
            discard = self.discard_var.get()

            # Define automation steps
            steps = [
                ("Assembling dungeon", "assemble-dungeon.png", True, False),
                ("Enhancing reward", "enhance-reward.png", False, False) if enhance else None,
                ("Discarding equipment", "discard-lower-equipment.png", False, False) if discard else None,
                ("Entering dungeon", "enter-dungeon.png", True, False),
                ("Scrolling for hunters", None, True, False) if hunters > 3 else None,
                ("Selecting hunters", None, True, False),
                ("Starting dungeon", "start-dungeon.png", True, False),
                ("Opening chest", "chest.png", True, False),
                ("Reopening dungeon", "reopen-dungeon.png", True, True),
                ("Dismissing raid", "dismiss-raid.png", True, False),
            ]
            steps = [step for step in steps if step is not None]

            # Execute loops
            for loop_num in range(1, loops + 1):
                if not self.running.is_set():
                    break
                    
                self.log(f"Starting loop {loop_num} of {loops}")

                for step_name, image, required, double_click in steps:
                    if not self.running.is_set():
                        break
                        
                    self.status_queue.put(step_name.capitalize())
                    
                    if step_name == "Selecting hunters":
                        self.select_hunters(hunters)
                    elif step_name == "Scrolling for hunters":
                        self.drag_screen("down")
                        time.sleep(1.0)
                    else:
                        self.click_image(image, required, double_click, step_name)

            self.log(f"Automation finished")

        except Exception as e:
            self.log(f"Automation error: {e}")
        finally:
            self.status_queue.put("Finished")
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")

    def click_image(self, filename: str, required: bool, double_click: bool, step_name: str = ""):
        """Find and click an image on screen"""
        confidence = 0.8
        click_delay = 1.0
        retry_delay = 1.0
        
        while self.running.is_set():
            try:
                region = self.get_region()
                location = pyautogui.locateCenterOnScreen(
                    f"images/{filename}", 
                    confidence=confidence, 
                    region=region
                )
                
                if location:
                    if double_click:
                        if step_name == "Reopening dungeon":
                            # Special handling for reopen dungeon
                            pyautogui.click(location)
                            time.sleep(0.5)
                            pyautogui.click(location)
                        else:
                            pyautogui.doubleClick(location)
                    else:
                        pyautogui.click(location)
                        
                    time.sleep(click_delay)
                    self.log(f"{step_name.capitalize()} completed")
                    return
                else:
                    if not required:
                        self.log(f"{step_name.capitalize()} skipped (optional)")
                        return
                    time.sleep(retry_delay)
                    
            except pyautogui.ImageNotFoundException:
                if not required:
                    self.log(f"{step_name.capitalize()} skipped (not found)")
                    return
                time.sleep(retry_delay)
            except FileNotFoundError:
                self.log(f"Image file missing: {filename}")
                return
            except Exception as e:
                self.log(f"Error during {step_name}: {e}")
                time.sleep(retry_delay)

    def select_hunters(self, count: int):
        """Select the specified number of hunters"""
        confidence = 0.8
        click_delay = 1.0
        retry_delay = 0.5
        max_retries = 20
        
        for hunter_num in range(1, count + 1):
            if not self.running.is_set():
                break

            self.log(f"Selecting hunter {hunter_num}")

            # Scroll up for hunter 4 and above
            if hunter_num == 4 and count > 3:
                try:
                    self.drag_screen("up")
                    time.sleep(1.0)
                except Exception as e:
                    self.log(f"Failed to scroll for hunter 4: {e}")

            retry_count = 0
            
            while self.running.is_set() and retry_count < max_retries:
                try:
                    region = self.get_region()
                    
                    # Check if hunter is already selected
                    try:
                        selected_location = pyautogui.locateCenterOnScreen(
                            f"images/hunter-selected-{hunter_num}.png", 
                            confidence=confidence, 
                            region=region
                        )
                        if selected_location:
                            self.log(f"Hunter {hunter_num} already selected")
                            break
                    except (pyautogui.ImageNotFoundException, FileNotFoundError):
                        pass
                    
                    # Try to click hunter (available or tired)
                    hunter_clicked = False
                    for state in ["available", "tired"]:
                    # for state in ["tired", "available"]:
                        if hunter_clicked:
                            break
                            
                        image_path = f"images/hunter-{state}-{hunter_num}.png"
                        if not os.path.exists(image_path):
                            continue
                            
                        try:
                            location = pyautogui.locateCenterOnScreen(
                                image_path, 
                                confidence=confidence, 
                                region=region
                            )
                            if location:
                                pyautogui.click(location)
                                self.log(f"Clicked hunter {hunter_num}")
                                hunter_clicked = True
                                time.sleep(click_delay)
                                break
                        except pyautogui.ImageNotFoundException:
                            continue
                        except Exception as e:
                            self.log(f"Error clicking hunter {hunter_num}: {e}")
                    
                    if hunter_clicked:
                        # Verify selection was successful
                        selection_confirmed = False
                        for attempt in range(5):
                            if not self.running.is_set():
                                break
                            try:
                                selected_location = pyautogui.locateCenterOnScreen(
                                    f"images/hunter-selected-{hunter_num}.png", 
                                    confidence=confidence, 
                                    region=region
                                )
                                if selected_location:
                                    self.log(f"Hunter {hunter_num} selection confirmed")
                                    selection_confirmed = True
                                    break
                            except (pyautogui.ImageNotFoundException, FileNotFoundError):
                                pass
                            time.sleep(0.2)
                        
                        if selection_confirmed:
                            break
                        else:
                            self.log(f"Hunter {hunter_num} selection not confirmed, retrying...")
                    else:
                        self.log(f"Hunter {hunter_num} not found, retrying...")
                    
                    retry_count += 1
                    time.sleep(retry_delay)
                        
                except Exception as e:
                    self.log(f"Error selecting hunter {hunter_num}: {e} (attempt {retry_count + 1})")
                    retry_count += 1
                    time.sleep(retry_delay)
            
            if retry_count >= max_retries:
                self.log(f"Failed to select hunter {hunter_num} after {max_retries} attempts")

    def log(self, message: str):
        """Add message to log queue (thread-safe)"""
        self.log_queue.put(message)


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoDungeonApp(root)
    root.mainloop()