"""
Performance metrics module for tracking app performance
Collects and analyzes performance data
"""

import time
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict


class PerformanceMetrics:
    """Tracks and manages application performance metrics"""
    
    def __init__(self, storage_path: str = "data/metrics"):
        """
        Initialize performance metrics
        
        Args:
            storage_path: Path to store metrics data
        """
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
        
        self.metrics_file = os.path.join(storage_path, "metrics.json")
        self.active_timers = {}
        self.current_session_metrics = defaultdict(list)
        self.load_metrics()
    
    def load_metrics(self) -> Dict:
        """Load existing metrics"""
        if os.path.exists(self.metrics_file):
            try:
                with open(self.metrics_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {'sessions': []}
        return {'sessions': []}
    
    def save_metrics(self):
        """Save metrics to file"""
        try:
            metrics = self.load_metrics()
            with open(self.metrics_file, 'w', encoding='utf-8') as f:
                json.dump(metrics, f, indent=2)
        except Exception as e:
            print(f"Error saving metrics: {e}")
    
    def start_timer(self, operation_name: str) -> str:
        """
        Start a timer for an operation
        
        Args:
            operation_name: Name of the operation
            
        Returns:
            Timer ID
        """
        timer_id = f"{operation_name}_{time.time()}"
        self.active_timers[timer_id] = {
            'operation': operation_name,
            'start_time': time.time()
        }
        return timer_id
    
    def stop_timer(self, timer_id: str) -> Optional[float]:
        """
        Stop a timer and record the duration
        
        Args:
            timer_id: ID of the timer to stop
            
        Returns:
            Duration in milliseconds
        """
        if timer_id not in self.active_timers:
            return None
        
        timer_data = self.active_timers[timer_id]
        duration_ms = (time.time() - timer_data['start_time']) * 1000
        
        operation = timer_data['operation']
        self.current_session_metrics[operation].append(duration_ms)
        
        del self.active_timers[timer_id]
        return duration_ms
    
    def record_operation(self, operation_name: str, duration_ms: float):
        """
        Manually record an operation
        
        Args:
            operation_name: Name of the operation
            duration_ms: Duration in milliseconds
        """
        self.current_session_metrics[operation_name].append(duration_ms)
    
    def record_memory_usage(self, memory_mb: float):
        """
        Record memory usage
        
        Args:
            memory_mb: Memory usage in MB
        """
        self.record_operation('memory_usage', memory_mb)
    
    def get_session_stats(self) -> Dict:
        """
        Get statistics for current session
        
        Returns:
            Statistics dictionary
        """
        stats = {}
        
        for operation, durations in self.current_session_metrics.items():
            if durations:
                stats[operation] = {
                    'count': len(durations),
                    'total_ms': sum(durations),
                    'avg_ms': sum(durations) / len(durations),
                    'min_ms': min(durations),
                    'max_ms': max(durations)
                }
        
        return stats
    
    def get_operation_stats(self, operation_name: str) -> Optional[Dict]:
        """
        Get statistics for a specific operation
        
        Args:
            operation_name: Name of the operation
            
        Returns:
            Statistics dictionary
        """
        durations = self.current_session_metrics.get(operation_name, [])
        
        if not durations:
            return None
        
        return {
            'operation': operation_name,
            'count': len(durations),
            'total_ms': sum(durations),
            'avg_ms': sum(durations) / len(durations),
            'min_ms': min(durations),
            'max_ms': max(durations),
            'samples': durations[-10:]  # Last 10 samples
        }
    
    def end_session(self):
        """End current session and save metrics"""
        stats = self.get_session_stats()
        
        if not stats:
            return
        
        # Load existing metrics
        metrics = self.load_metrics()
        
        # Add current session
        session = {
            'timestamp': datetime.now().isoformat(),
            'duration_seconds': sum(s['total_ms'] for s in stats.values()) / 1000,
            'operations': stats
        }
        
        metrics['sessions'].append(session)
        
        # Keep only last 100 sessions
        if len(metrics['sessions']) > 100:
            metrics['sessions'] = metrics['sessions'][-100:]
        
        # Save metrics
        try:
            with open(self.metrics_file, 'w', encoding='utf-8') as f:
                json.dump(metrics, f, indent=2)
        except Exception as e:
            print(f"Error saving session: {e}")
        
        # Clear current session
        self.current_session_metrics.clear()
    
    def get_historical_stats(self, operation_name: str = None, limit: int = 10) -> Dict:
        """
        Get historical statistics
        
        Args:
            operation_name: Specific operation to get stats for (None for all)
            limit: Number of sessions to analyze
            
        Returns:
            Historical statistics
        """
        metrics = self.load_metrics()
        sessions = metrics.get('sessions', [])[-limit:]
        
        if not sessions:
            return {}
        
        if operation_name:
            durations = []
            for session in sessions:
                if operation_name in session.get('operations', {}):
                    durations.append(session['operations'][operation_name]['avg_ms'])
            
            if durations:
                return {
                    'operation': operation_name,
                    'sessions_count': len(durations),
                    'avg_ms': sum(durations) / len(durations),
                    'min_ms': min(durations),
                    'max_ms': max(durations),
                    'trend': 'improving' if durations[-1] < durations[0] else 'degrading'
                }
            return {}
        else:
            # Get aggregated stats for all operations
            all_operations = defaultdict(list)
            
            for session in sessions:
                for op_name, op_stats in session.get('operations', {}).items():
                    all_operations[op_name].append(op_stats['avg_ms'])
            
            result = {}
            for op_name, durations in all_operations.items():
                result[op_name] = {
                    'avg_ms': sum(durations) / len(durations),
                    'trend': 'improving' if durations[-1] < durations[0] else 'degrading'
                }
            
            return result

