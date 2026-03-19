"""
Version history module for tracking note changes
Allows users to view and restore previous versions of notes
"""

import os
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class VersionHistory:
    """Manages version history for notes"""
    
    def __init__(self, storage_path: str = "data/versions"):
        """
        Initialize version history
        
        Args:
            storage_path: Path to store version history
        """
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
        self.max_versions_per_note = 50  # Keep last 50 versions
    
    def _get_version_file(self, note_id: str) -> str:
        """Get version file path for a note"""
        return os.path.join(self.storage_path, f"{note_id}_versions.json")
    
    def save_version(self, note_id: str, content: str, title: str = "", auto_save: bool = False) -> Dict:
        """
        Save a new version of a note
        
        Args:
            note_id: ID of the note
            content: Note content
            title: Note title
            auto_save: Whether this is an auto-save
            
        Returns:
            Version metadata dictionary
        """
        version_file = self._get_version_file(note_id)
        
        # Load existing versions
        versions = []
        if os.path.exists(version_file):
            try:
                with open(version_file, 'r', encoding='utf-8') as f:
                    versions = json.load(f)
            except Exception:
                versions = []
        
        # Create new version
        timestamp = time.time()
        version = {
            'version_id': int(timestamp * 1000),
            'timestamp': timestamp,
            'datetime': datetime.fromtimestamp(timestamp).isoformat(),
            'content': content,
            'title': title,
            'content_length': len(content),
            'auto_save': auto_save
        }
        
        # Add new version
        versions.append(version)
        
        # Keep only recent versions
        if len(versions) > self.max_versions_per_note:
            # Keep every 5th version for older history + last 10 versions
            recent = versions[-10:]
            older = versions[:-10:5]
            versions = older + recent
        
        # Save versions
        try:
            with open(version_file, 'w', encoding='utf-8') as f:
                json.dump(versions, f, indent=2)
        except Exception as e:
            print(f"Error saving version: {e}")
        
        return version
    
    def get_versions(self, note_id: str, limit: int = 20) -> List[Dict]:
        """
        Get version history for a note
        
        Args:
            note_id: ID of the note
            limit: Maximum number of versions to return
            
        Returns:
            List of version metadata (most recent first)
        """
        version_file = self._get_version_file(note_id)
        
        if not os.path.exists(version_file):
            return []
        
        try:
            with open(version_file, 'r', encoding='utf-8') as f:
                versions = json.load(f)
                # Return most recent first
                return sorted(versions, key=lambda x: x['timestamp'], reverse=True)[:limit]
        except Exception as e:
            print(f"Error loading versions: {e}")
            return []
    
    def get_version(self, note_id: str, version_id: int) -> Optional[Dict]:
        """
        Get a specific version of a note
        
        Args:
            note_id: ID of the note
            version_id: ID of the version
            
        Returns:
            Version content and metadata
        """
        version_file = self._get_version_file(note_id)
        
        if not os.path.exists(version_file):
            return None
        
        try:
            with open(version_file, 'r', encoding='utf-8') as f:
                versions = json.load(f)
                for version in versions:
                    if version['version_id'] == version_id:
                        return version
        except Exception as e:
            print(f"Error loading version: {e}")
        
        return None
    
    def restore_version(self, note_id: str, version_id: int) -> Optional[str]:
        """
        Restore a specific version
        
        Args:
            note_id: ID of the note
            version_id: ID of the version to restore
            
        Returns:
            Content of the restored version
        """
        version = self.get_version(note_id, version_id)
        if version:
            return version.get('content')
        return None
    
    def get_version_stats(self, note_id: str) -> Dict:
        """
        Get statistics about version history
        
        Args:
            note_id: ID of the note
            
        Returns:
            Statistics dictionary
        """
        versions = self.get_versions(note_id, limit=1000)
        
        if not versions:
            return {
                'total_versions': 0,
                'oldest_version': None,
                'newest_version': None,
                'total_changes': 0
            }
        
        auto_saves = sum(1 for v in versions if v.get('auto_save', False))
        manual_saves = len(versions) - auto_saves
        
        return {
            'total_versions': len(versions),
            'auto_saves': auto_saves,
            'manual_saves': manual_saves,
            'oldest_version': versions[-1]['datetime'],
            'newest_version': versions[0]['datetime'],
            'average_content_length': sum(v['content_length'] for v in versions) / len(versions) if versions else 0
        }
    
    def delete_version_history(self, note_id: str) -> bool:
        """
        Delete all version history for a note
        
        Args:
            note_id: ID of the note
            
        Returns:
            True if successful
        """
        version_file = self._get_version_file(note_id)
        try:
            if os.path.exists(version_file):
                os.remove(version_file)
            return True
        except Exception as e:
            print(f"Error deleting version history: {e}")
            return False
