"""
Crash recovery module for handling app crashes and data recovery
Implements automatic backups and recovery mechanisms
"""

import os
import json
import shutil
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path


class CrashRecoveryManager:
    """Handles application crash recovery and backup management"""
    
    def __init__(self, backup_path: str = "data/backups", recovery_path: str = "data/recovery"):
        """
        Initialize crash recovery manager
        
        Args:
            backup_path: Path for regular backups
            recovery_path: Path for crash recovery data
        """
        self.backup_path = backup_path
        self.recovery_path = recovery_path
        
        os.makedirs(backup_path, exist_ok=True)
        os.makedirs(recovery_path, exist_ok=True)
        
        self.recovery_state_file = os.path.join(recovery_path, ".recovery_state")
        self.max_backups = 20
        self.backup_interval_minutes = 15
        self.auto_recovery_enabled = True
        
        self.load_recovery_state()
    
    def load_recovery_state(self):
        """Load recovery state from file"""
        if os.path.exists(self.recovery_state_file):
            try:
                with open(self.recovery_state_file, 'r', encoding='utf-8') as f:
                    self.recovery_state = json.load(f)
            except Exception:
                self.recovery_state = self._create_empty_recovery_state()
        else:
            self.recovery_state = self._create_empty_recovery_state()
    
    def _create_empty_recovery_state(self) -> Dict:
        """Create empty recovery state"""
        return {
            'last_backup': None,
            'session_start': datetime.now().isoformat(),
            'unsaved_changes': {}
        }
    
    def save_recovery_state(self):
        """Save recovery state to file"""
        try:
            with open(self.recovery_state_file, 'w', encoding='utf-8') as f:
                json.dump(self.recovery_state, f, indent=2)
        except Exception as e:
            print(f"Error saving recovery state: {e}")
    
    def create_backup(self, data_to_backup: Dict, backup_name: str = None) -> bool:
        """
        Create a backup of application data
        
        Args:
            data_to_backup: Dictionary of data to backup
            backup_name: Optional backup name (timestamp used if None)
            
        Returns:
            True if successful
        """
        try:
            if backup_name is None:
                timestamp = int(time.time() * 1000)
                backup_name = f"backup_{timestamp}"
            
            backup_file = os.path.join(self.backup_path, f"{backup_name}.json")
            
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(data_to_backup, f, indent=2)
            
            # Update recovery state
            self.recovery_state['last_backup'] = datetime.now().isoformat()
            self.save_recovery_state()
            
            # Clean old backups
            self._cleanup_old_backups()
            
            return True
        
        except Exception as e:
            print(f"Error creating backup: {e}")
            return False
    
    def restore_backup(self, backup_name: str) -> Optional[Dict]:
        """
        Restore data from a backup
        
        Args:
            backup_name: Name of the backup to restore
            
        Returns:
            Restored data dictionary
        """
        backup_file = os.path.join(self.backup_path, f"{backup_name}.json")
        
        if not os.path.exists(backup_file):
            print(f"Backup not found: {backup_name}")
            return None
        
        try:
            with open(backup_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error restoring backup: {e}")
            return None
    
    def _cleanup_old_backups(self):
        """Remove old backups to conserve space"""
        try:
            backups = sorted([
                f for f in os.listdir(self.backup_path)
                if f.endswith('.json')
            ], reverse=True)
            
            # Keep only recent backups
            for backup in backups[self.max_backups:]:
                os.remove(os.path.join(self.backup_path, backup))
        
        except Exception as e:
            print(f"Error cleaning up backups: {e}")
    
    def save_crash_snapshot(self, note_id: str, content: str) -> bool:
        """
        Save a crash snapshot of unsaved content
        
        Args:
            note_id: ID of the note
            content: Current content
            
        Returns:
            True if successful
        """
        try:
            snapshot_file = os.path.join(self.recovery_path, f"crash_{note_id}.txt")
            
            with open(snapshot_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'note_id': note_id,
                    'content': content,
                    'timestamp': datetime.now().isoformat()
                }, f)
            
            # Track in recovery state
            self.recovery_state['unsaved_changes'][note_id] = {
                'timestamp': datetime.now().isoformat(),
                'file': snapshot_file
            }
            self.save_recovery_state()
            
            return True
        
        except Exception as e:
            print(f"Error saving crash snapshot: {e}")
            return False
    
    def recover_crashed_content(self, note_id: str) -> Optional[str]:
        """
        Recover content from crash snapshot
        
        Args:
            note_id: ID of the note
            
        Returns:
            Recovered content
        """
        snapshot_file = os.path.join(self.recovery_path, f"crash_{note_id}.txt")
        
        if not os.path.exists(snapshot_file):
            return None
        
        try:
            with open(snapshot_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('content')
        except Exception as e:
            print(f"Error recovering content: {e}")
            return None
    
    def get_crash_snapshots(self) -> List[Dict]:
        """
        Get list of available crash snapshots
        
        Returns:
            List of snapshot information
        """
        snapshots = []
        
        try:
            for filename in os.listdir(self.recovery_path):
                if filename.startswith('crash_'):
                    filepath = os.path.join(self.recovery_path, filename)
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            snapshots.append({
                                'note_id': data.get('note_id'),
                                'timestamp': data.get('timestamp'),
                                'content_length': len(data.get('content', ''))
                            })
                    except Exception:
                        pass
        except Exception as e:
            print(f"Error listing snapshots: {e}")
        
        return snapshots
    
    def clear_crash_snapshots(self):
        """Clear all crash snapshots"""
        try:
            for filename in os.listdir(self.recovery_path):
                if filename.startswith('crash_'):
                    os.remove(os.path.join(self.recovery_path, filename))
            
            self.recovery_state['unsaved_changes'] = {}
            self.save_recovery_state()
        
        except Exception as e:
            print(f"Error clearing snapshots: {e}")
    
    def list_backups(self) -> List[Dict]:
        """
        List all available backups
        
        Returns:
            List of backup information
        """
        backups = []
        
        try:
            for filename in sorted(os.listdir(self.backup_path), reverse=True):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.backup_path, filename)
                    file_size = os.path.getsize(filepath)
                    mod_time = datetime.fromtimestamp(os.path.getmtime(filepath))
                    
                    backups.append({
                        'name': filename[:-5],  # Remove .json
                        'size_kb': file_size / 1024,
                        'created': mod_time.isoformat(),
                        'filepath': filepath
                    })
        
        except Exception as e:
            print(f"Error listing backups: {e}")
        
        return backups
    
    def delete_backup(self, backup_name: str) -> bool:
        """
        Delete a specific backup
        
        Args:
            backup_name: Name of the backup to delete
            
        Returns:
            True if successful
        """
        try:
            backup_file = os.path.join(self.backup_path, f"{backup_name}.json")
            if os.path.exists(backup_file):
                os.remove(backup_file)
                return True
            return False
        except Exception as e:
            print(f"Error deleting backup: {e}")
            return False
    
    def get_recovery_status(self) -> Dict:
        """
        Get current recovery status
        
        Returns:
            Status dictionary
        """
        return {
            'last_backup': self.recovery_state.get('last_backup'),
            'session_start': self.recovery_state.get('session_start'),
            'unsaved_changes_count': len(self.recovery_state.get('unsaved_changes', {})),
            'crash_snapshots': len(self.get_crash_snapshots()),
            'available_backups': len(self.list_backups()),
            'auto_recovery_enabled': self.auto_recovery_enabled
        }

