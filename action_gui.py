#!/usr/bin/env python3

import subprocess
import yaml
import os
from pathlib import Path
from nicegui import ui, app

# Default config file path
CONFIG_FILE = 'robot_actions_config.yaml'

# Default configuration if file doesn't exist
DEFAULT_CONFIG = {
    'robot_actions': {
        'Chin Hold Pose': {
            'action_id': '__chin_hold_pose',
            'default_duration': 1,
            'description': 'Robot holds chin pose'
        },
        'Home Position': {
            'action_id': '__home',
            'default_duration': 1,
            'description': 'Robot returns to home position'
        },
        'Clenched Fist Pose': {
            'action_id': '__clenched_fist_pose',
            'default_duration': 1,
            'description': 'Robot shows clenched fist pose'
        },
        'Confident Pose': {
            'action_id': '__confident_pose',
            'default_duration': 1,
            'description': 'Robot shows confident pose'
        },
        'Double Embrace Pose': {
            'action_id': '__double_embrace_pose',
            'default_duration': 1,
            'description': 'Robot shows double embrace pose'
        },
        'Okay Pose': {
            'action_id': '__okay_pose',
            'default_duration': 1,
            'description': 'Robot shows okay pose'
        },
        'Show Biceps Pose': {
            'action_id': '__show_biceps_pose',
            'default_duration': 1,
            'description': 'Robot shows biceps pose'
        },
        'Salute Pose': {
            'action_id': '__salute_pose',
            'default_duration': 1,
            'description': 'Robot shows salute pose'
        },
        'Left Embrace Pose': {
            'action_id': '__left_embrace_pose',
            'default_duration': 1,
            'description': 'Robot shows left embrace pose'
        },
        'Right Embrace Pose': {
            'action_id': '__right_embrace_pose',
            'default_duration': 1,
            'description': 'Robot shows right embrace pose'
        }
    },
    'settings': {
        'service_name': '/set_robot_action',
        'service_type': 'vr_common_msgs/srv/SetRobotAction',
        'command_timeout': 10,
        'grid_columns': 3
    }
}

def load_config():
    """Load configuration from YAML file"""
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as file:
                config = yaml.safe_load(file)
                ui.notify(f'Loaded configuration from {CONFIG_FILE}', type='info')
                return config
        else:
            # Create default config file
            save_config(DEFAULT_CONFIG)
            ui.notify(f'Created default configuration file: {CONFIG_FILE}', type='info')
            return DEFAULT_CONFIG
    except Exception as e:
        ui.notify(f'Error loading config: {str(e)}. Using defaults.', type='warning')
        return DEFAULT_CONFIG

def save_config(config):
    """Save configuration to YAML file"""
    try:
        with open(CONFIG_FILE, 'w') as file:
            yaml.dump(config, file, default_flow_style=False, indent=2)
    except Exception as e:
        ui.notify(f'Error saving config: {str(e)}', type='negative')

def reload_config():
    """Reload configuration and update UI"""
    global robot_config
    robot_config = load_config()
    ui.notify('Configuration reloaded!', type='positive')
    # Refresh the page to update UI
    ui.run_javascript('window.location.reload()')

def send_robot_command(action_id: str, duration: float = 1):
    """Send ROS2 service call command"""
    settings = robot_config.get('settings', {})
    service_name = settings.get('service_name', '/set_robot_action')
    service_type = settings.get('service_type', 'vr_common_msgs/srv/SetRobotAction')
    timeout = settings.get('command_timeout', 10)
    
    command = [
        'ros2', 'service', 'call',
        service_name,
        service_type,
        f"{{action_id: {action_id}, duration: {duration}}}"
    ]
    
    try:
        # Log the command
        if 'log_area' in globals():
            log_area.push(f"Executing: {' '.join(command)}")
        
        # Execute the command
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        
        if result.returncode == 0:
            ui.notify(f'✅ Command sent: {action_id}', type='positive')
            if 'log_area' in globals():
                log_area.push(f"✅ Success: {result.stdout.strip()}")
        else:
            ui.notify(f'❌ Command failed: {result.stderr}', type='negative')
            if 'log_area' in globals():
                log_area.push(f"❌ Error: {result.stderr.strip()}")
            
    except subprocess.TimeoutExpired:
        ui.notify('⏰ Command timed out', type='warning')
        if 'log_area' in globals():
            log_area.push(f"⏰ Timeout after {timeout}s")
    except FileNotFoundError:
        ui.notify('❌ ROS2 not found. Make sure ROS2 is installed and sourced.', type='negative')
    except Exception as e:
        ui.notify(f'❌ Error: {str(e)}', type='negative')
        if 'log_area' in globals():
            log_area.push(f"❌ Exception: {str(e)}")

# Load initial configuration
robot_config = load_config()

# Create the main UI
@ui.page('/')
def main_page():
    global log_area
    
    # Header
    with ui.row().classes('w-full justify-between items-center mb-6'):
        ui.html('<h1>🤖 Robot Action Control Panel</h1>').classes('text-3xl font-bold')
        ui.button('🔄 Reload Config', on_click=reload_config, color='secondary').classes('px-4 py-2')
    
    # Configuration info
    with ui.card().classes('w-full mb-4 p-4'):
        ui.label(f'📁 Configuration: {CONFIG_FILE}').classes('text-sm text-gray-600')
        settings = robot_config.get('settings', {})
        ui.label(f'🔗 Service: {settings.get("service_name", "/set_robot_action")}').classes('text-sm text-gray-600')
    
    # (global duration control removed — each button uses its configured default_duration)
    
    # Create action buttons from config
    actions = robot_config.get('robot_actions', {})
    settings = robot_config.get('settings', {})
    grid_columns = settings.get('grid_columns', 3)
    
    with ui.grid(columns=grid_columns).classes('w-full max-w-6xl mx-auto gap-4 mb-8'):
        for action_name, action_config in actions.items():
            action_id = action_config.get('action_id', '')
            default_duration = action_config.get('default_duration', 1)
            
            with ui.card().classes('p-4 hover:shadow-lg transition-shadow'):
                # Single large action button (no extra info or description)
                ui.button(
                    action_name,
                    on_click=lambda aid=action_id, dur=default_duration: send_robot_command(aid, dur),
                    color='primary'
                ).classes('w-full h-24 text-2xl font-bold')
    
    # Command log
    with ui.expansion('📋 Command Log', icon='history').classes('w-full max-w-6xl mx-auto'):
        log_area = ui.log().classes('h-60 font-mono text-sm')
        with ui.row().classes('mt-2'):
            ui.button('Clear Log', on_click=lambda: log_area.clear(), color='secondary').classes('mr-2')
    
    # Configuration preview
    with ui.expansion('⚙️ Configuration Preview', icon='settings').classes('w-full max-w-6xl mx-auto mt-4'):
        ui.code(yaml.dump(robot_config, default_flow_style=False, indent=2), language='yaml').classes('max-h-96 overflow-y-auto')

# Add custom CSS
ui.add_head_html('''
    <style>
        .nicegui-content {
            padding: 2rem;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
        }
        .q-card {
            border-radius: 12px;
        }
        .q-btn {
            border-radius: 8px;
        }
    </style>
''')

if __name__ in {'__main__', '__mp_main__'}:
    # Configure the app
    app.title = 'Robot Action Control'
    
    print(f"🤖 Robot Control GUI starting...")
    print(f"📁 Config file: {Path(CONFIG_FILE).absolute()}")
    print(f"🌐 Access the GUI at: http://localhost:8080")
    
    # Run the app
    ui.run(
        title='Robot Action Control Panel',
        port=8080,
        host='0.0.0.0',
        show=True,
        reload=False
    )