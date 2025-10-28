"""
Standalone Command Executor
Executes JSON commands directly using PyAutoGUI
"""

import json
import time
import subprocess
import sys
import pyperclip  # For clipboard operations

try:
    import pyautogui
except ImportError:
    print("ERROR: PyAutoGUI not installed")
    print("Install it with: pip install pyautogui")
    sys.exit(1)

# Set safety features
pyautogui.FAILSAFE = True  # Move mouse to corner to stop
pyautogui.PAUSE = 0.1  # Small pause between actions


class DirectExecutor:
    
    def __init__(self):
        self.actions = {
            'launch': self.launch,
            'click': self.click,
            'type': self.type_text,
            'scroll': self.scroll,
            'key': self.key,
            'shortcut': self.shortcut,
            'wait': self.wait,
            'move': self.move,
            'drag': self.drag,
            'clipboard': self.clipboard,
        }
    
    def execute(self, command):
        """Execute a single command"""
        action = command.get('action')
        params = command.get('params', {})
        
        if action not in self.actions:
            print(f"Unknown action: {action}")
            return False
        
        try:
            self.actions[action](params)
            return True
        except Exception as e:
            print(f"Error in {action}: {e}")
            return False
    
    def launch(self, params):
        """Launch application"""
        name = params['name']
        print(f"Launching: {name}")
        
        # Common applications
        app_map = {
            'notepad': 'notepad.exe',
            'calculator': 'calc.exe',
            'chrome': 'chrome.exe',
            'firefox': 'firefox.exe',
            'edge': 'msedge.exe',
            'explorer': 'explorer.exe',
            'cmd': 'cmd.exe',
            'powershell': 'powershell.exe',
        }
        
        app_exe = app_map.get(name.lower(), name)
        subprocess.Popen(app_exe, shell=True)
    
    def click(self, params):
        """Click at location"""
        loc = params['loc']
        button = params.get('button', 'left')
        clicks = params.get('clicks', 1)
        
        print(f"Clicking at {loc} ({button}, {clicks}x)")
        
        x, y = loc
        if button == 'left':
            pyautogui.click(x, y, clicks=clicks)
        elif button == 'right':
            pyautogui.rightClick(x, y)
        elif button == 'middle':
            pyautogui.middleClick(x, y)
    
    def type_text(self, params):
        """Type text"""
        loc = params['loc']
        text = params['text']
        clear = params.get('clear', False)
        
        print(f"Typing at {loc}: '{text[:30]}...'")
        
        # Click first to focus
        pyautogui.click(loc[0], loc[1])
        time.sleep(0.1)
        
        if clear:
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.05)
        
        pyautogui.write(text, interval=0.01)
    
    def scroll(self, params):
        """Scroll"""
        direction = params.get('direction', 'down')
        wheel_times = params.get('wheel_times', 1)
        loc = params.get('loc')
        
        print(f"Scrolling {direction} {wheel_times}x")
        
        if loc:
            pyautogui.moveTo(loc[0], loc[1])
        
        amount = wheel_times * 120  # Standard scroll amount
        if direction == 'down':
            amount = -amount
        
        pyautogui.scroll(amount)
    
    def key(self, params):
        """Press single key"""
        key = params['key']
        print(f"Pressing: {key}")
        pyautogui.press(key)
    
    def shortcut(self, params):
        """Execute keyboard shortcut"""
        keys = params['keys']
        print(f"Shortcut: {'+'.join(keys)}")
        pyautogui.hotkey(*keys)
    
    def wait(self, params):
        """Wait"""
        duration = params['duration']
        print(f"Waiting {duration}s...")
        time.sleep(duration)
    
    def move(self, params):
        """Move mouse"""
        to_loc = params['to_loc']
        print(f"Moving to {to_loc}")
        pyautogui.moveTo(to_loc[0], to_loc[1])
    
    def drag(self, params):
        """Drag operation"""
        from_loc = params['from_loc']
        to_loc = params['to_loc']
        print(f"Dragging from {from_loc} to {to_loc}")
        
        pyautogui.moveTo(from_loc[0], from_loc[1])
        pyautogui.drag(
            to_loc[0] - from_loc[0],
            to_loc[1] - from_loc[1],
            duration=0.5
        )
    
    def clipboard(self, params):
        """Clipboard operations"""
        mode = params['mode']
        
        if mode == 'copy':
            text = params.get('text', '')
            print(f"Copying to clipboard: '{text[:30]}...'")
            pyperclip.copy(text)
        elif mode == 'paste':
            print(f"Pasting from clipboard")
            pyautogui.hotkey('ctrl', 'v')


def load_and_execute(json_file):
    """Load JSON file and execute all commands"""
    
    print("=" * 60)
    print("STANDALONE EXECUTOR")
    print("=" * 60)
    
    # Load commands
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"File not found: {json_file}")
        return
    except json.JSONDecodeError as e:
        print(f"Invalid JSON: {e}")
        return
    
    # Get commands
    if 'commands' in data:
        commands = data['commands']
    elif 'action' in data:
        commands = [data]
    else:
        print("Invalid format. Need 'action' or 'commands' key")
        return
    
    print(f"\nLoaded {len(commands)} commands")
    print(f"Starting execution in 2 seconds...")
    print(f"TIP: Move mouse to top-left corner to emergency stop\n")
    
    time.sleep(2)
    
    # Execute
    executor = DirectExecutor()
    success_count = 0
    
    for i, cmd in enumerate(commands, 1):
        print(f"\n[{i}/{len(commands)}]", end=" ")
        
        if executor.execute(cmd):
            success_count += 1
        
        if not cmd.get('stop_on_error', False):
            continue
        elif success_count < i:
            print("\nStopped due to error (stop_on_error=true)")
            break
    
    # Summary
    print("\n" + "=" * 60)
    print(f"Completed: {success_count}/{len(commands)} commands")
    print("=" * 60)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("""


USAGE:
  python executor.py commands.json

INSTALLATION:
  pip install pyautogui pyperclip

EXAMPLE commands.json:
{
  "commands": [
    {"action": "launch", "params": {"name": "notepad"}},
    {"action": "wait", "params": {"duration": 2}},
    {"action": "type", "params": {
      "loc": [500, 400],
      "text": "Hello World!"
    }}
  ]
}

        """)
        sys.exit(0)
    
    json_file = sys.argv[1]
    load_and_execute(json_file)