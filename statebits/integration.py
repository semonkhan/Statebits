# src/statebits/integrations.py
"""
Integration utilities for connecting Statebits with external systems
"""

import json
import sqlite3
from typing import Dict, Any, Optional, Callable, List, Union
from datetime import datetime

from .core import Statebit, StatebitsCollection, StateTransition

try:
    import requests
    from requests import Response
except ImportError:
    requests = None
    Response = None


class StatebitsDatabase:
    """Database integration for Statebits"""
    
    def __init__(self, db_path: str = "statebits.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self) -> None:
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS statebits (
                identity TEXT PRIMARY KEY,
                value TEXT,
                created_at REAL,
                updated_at REAL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transitions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                statebit_identity TEXT,
                transition_id TEXT,
                from_value TEXT,
                to_value TEXT,
                reason TEXT,
                confidence REAL,
                timestamp REAL,
                source TEXT,
                tags TEXT,
                metadata TEXT,
                FOREIGN KEY (statebit_identity) REFERENCES statebits (identity)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_statebit(self, statebit: Statebit) -> None:
        """Save Statebit to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Save/update statebit
        cursor.execute("""
            INSERT OR REPLACE INTO statebits (identity, value, created_at, updated_at)
            VALUES (?, ?, ?, ?)
        """, (statebit.identity, json.dumps(statebit.value), 
              statebit.created_at, datetime.now().timestamp()))
        
        # Save transitions
        for transition in statebit.history:
            cursor.execute("""
                INSERT OR IGNORE INTO transitions 
                (statebit_identity, transition_id, from_value, to_value, reason, 
                 confidence, timestamp, source, tags, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (statebit.identity, transition.transition_id,
                  json.dumps(transition.from_value), json.dumps(transition.to_value),
                  transition.reason, transition.confidence, transition.timestamp,
                  transition.source, ','.join(transition.tags), 
                  json.dumps(transition.metadata)))
        
        conn.commit()
        conn.close()
    
    def load_statebit(self, identity: str) -> Optional[Statebit]:
        """Load Statebit from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Load statebit
        cursor.execute("SELECT * FROM statebits WHERE identity = ?", (identity,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return None
        
        statebit = Statebit(identity=row[0])
        statebit.value = json.loads(row[1])
        statebit.created_at = row[2]
        
        # Load transitions
        cursor.execute("""
            SELECT transition_id, from_value, to_value, reason, confidence, 
                   timestamp, source, tags, metadata
            FROM transitions 
            WHERE statebit_identity = ? 
            ORDER BY timestamp
        """, (identity,))
        
        transitions = cursor.fetchall()
        statebit.history = []
        
        for t in transitions:
            transition = StateTransition(
                from_value=json.loads(t[1]),
                to_value=json.loads(t[2]),
                reason=t[3],
                confidence=t[4],
                timestamp=t[5],
                source=t[6],
                tags=t[7].split(',') if t[7] else [],
                metadata=json.loads(t[8]) if t[8] else {}
            )
            transition.transition_id = t[0]
            statebit.history.append(transition)
        
        conn.close()
        return statebit
    
    def list_statebits(self) -> List[str]:
        """List all Statebit identities in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT identity FROM statebits")
        identities = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        return identities


class StatebitsAPI:
    """REST API integration for Statebits"""
    
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.headers = {'Content-Type': 'application/json'}
        
        if api_key:
            self.headers['Authorization'] = f'Bearer {api_key}'
    
    def sync_statebit(self, statebit: Statebit) -> Dict[str, Any]:
        """Sync Statebit with remote API"""
        if requests is None:
            return {'error': 'requests library not installed', 'success': False}
        
        data = {
            'identity': statebit.identity,
            'value': statebit.value,
            'created_at': statebit.created_at,
            'history': [
                {
                    'transition_id': t.transition_id,
                    'from_value': t.from_value,
                    'to_value': t.to_value,
                    'reason': t.reason,
                    'confidence': t.confidence,
                    'timestamp': t.timestamp,
                    'source': t.source,
                    'tags': t.tags,
                    'metadata': t.metadata
                }
                for t in statebit.history
            ]
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/statebits/sync",
                json=data,
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {'error': str(e), 'success': False}
    
    def fetch_statebit(self, identity: str) -> Optional[Statebit]:
        """Fetch Statebit from remote API"""
        if requests is None:
            print("requests library not installed")
            return None
        
        try:
            response = requests.get(
                f"{self.base_url}/statebits/{identity}",
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            # Reconstruct Statebit
            statebit = Statebit(identity=data['identity'])
            statebit.value = data['value']
            statebit.created_at = data['created_at']
            
            for t_data in data['history']:
                transition = StateTransition(
                    from_value=t_data['from_value'],
                    to_value=t_data['to_value'],
                    reason=t_data['reason'],
                    confidence=t_data['confidence'],
                    timestamp=t_data['timestamp'],
                    source=t_data['source'],
                    tags=t_data['tags'],
                    metadata=t_data['metadata']
                )
                transition.transition_id = t_data['transition_id']
                statebit.history.append(transition)
            
            return statebit
            
        except requests.RequestException as e:
            print(f"Failed to fetch statebit {identity}: {e}")
            return None


class StatebitsWebhook:
    """Webhook integration for Statebits"""
    
    def __init__(self):
        self.webhooks: Dict[str, List[Dict[str, Any]]] = {}
    
    def register_webhook(self, statebit_identity: str, url: str, 
                        event_types: List[str] = None) -> str:
        """Register webhook for Statebit events"""
        if event_types is None:
            event_types = ['state_change', 'transition']
        
        webhook_id = f"webhook_{len(self.webhooks)}"
        
        if statebit_identity not in self.webhooks:
            self.webhooks[statebit_identity] = []
        
        self.webhooks[statebit_identity].append({
            'id': webhook_id,
            'url': url,
            'event_types': event_types,
            'active': True
        })
        
        return webhook_id
    
    def trigger_webhooks(self, statebit: Statebit, event_type: str, 
                        event_data: Dict[str, Any]) -> None:
        """Trigger webhooks for Statebit event"""
        if requests is None:
            print("requests library not installed")
            return
        
        if statebit.identity not in self.webhooks:
            return
        
        payload = {
            'statebit_identity': statebit.identity,
            'event_type': event_type,
            'timestamp': datetime.now().isoformat(),
            'data': event_data
        }
        
        for webhook in self.webhooks[statebit.identity]:
            if not webhook['active'] or event_type not in webhook['event_types']:
                continue
            
            try:
                requests.post(
                    webhook['url'],
                    json=payload,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
            except requests.RequestException as e:
                print(f"Webhook {webhook['id']} failed: {e}") 